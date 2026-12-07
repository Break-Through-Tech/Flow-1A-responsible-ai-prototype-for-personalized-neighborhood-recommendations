"""Demo web app for the Flow 1A neighborhood agent.

Serves demo/static/ and three JSON endpoints:
- POST /api/chat: the same Gemini agent and MCP tools as scripts/agent.py.
- POST /api/plain: the same Gemini model with no tools and no rules, for the side-by-side.
  Its reply goes through the same grounding check (agent.grounding_issues) with no tool
  results, so every ZIP, rent or link it states is flagged as unsupported.
- GET /api/areas: per-ZIP name, rent range and transit/social/quiet scores, loaded with the
  recommender's own loader, for the map's hover cards and color lenses.
Nothing here ranks or rewrites answers: the page only shows replies and tool results.

Run from the repo root:
    python demo/server.py              # http://localhost:8000
    python demo/server.py --port 8080

Needs GEMINI_API_KEY in .env, like the agent. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
import uuid
from collections import OrderedDict, deque
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from scripts import agent, recommender  # noqa: E402

STATIC = Path(__file__).resolve().parent / "static"
MAX_BODY = 20_000  # bytes; a chat message is short
MAX_MESSAGE = 2_000  # characters

# One Gemini chat per browser session. agent.ask() keeps per-turn state in module
# globals, so turns run one at a time. Only the most recent MAX_CHATS are kept.
MAX_CHATS = 200
_CHATS: OrderedDict[str, object] = OrderedDict()
_LOCK = threading.Lock()

# When the demo is public, a few visitors sending many messages could use up the
# Gemini budget and take the demo down. A full demo run is 6 requests.
RATE_LIMIT = 30  # messages per visitor (IP address) ...
RATE_WINDOW = 600  # ... per 10 minutes
_HITS: dict[str, deque] = {}
_HITS_LOCK = threading.Lock()


def allow(client: str) -> bool:
    """Record one message from this client; False if it is over RATE_LIMIT."""
    now = time.monotonic()
    with _HITS_LOCK:
        hits = _HITS.setdefault(client, deque())
        while hits and now - hits[0] > RATE_WINDOW:
            hits.popleft()
        if len(hits) >= RATE_LIMIT:
            return False
        hits.append(now)
        if len(_HITS) > 5_000:  # forget idle visitors
            for key in [k for k, v in _HITS.items() if not v]:
                del _HITS[key]
        return True


PLAIN_PROMPT = "You are a helpful assistant."  # what a person gets from a general chatbot


def plain_turn(message: str) -> dict:
    """Ask the same Gemini model with no tools and no grounding rules."""
    from google.genai import types

    client = agent._client()
    response = client.models.generate_content(
        model=os.environ.get("GEMINI_MODEL", agent.DEFAULT_MODEL),
        contents=message,
        config=types.GenerateContentConfig(
            system_instruction=PLAIN_PROMPT, temperature=0,
            http_options=types.HttpOptions(timeout=agent.REQUEST_TIMEOUT_MS),
        ),
    )
    reply = agent._reply_text(response) or "[empty reply from Gemini]"
    return {"reply": reply, "grounding_issues": agent.grounding_issues(reply, [], message)}


def _num(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return None if v != v else round(v, 3)  # NaN -> None


def area_table() -> dict:
    """What the map shows on hover and in its color lenses, from the recommender's own loader."""
    df = recommender.load_area_features()
    out = {}
    for row in df.to_dict("records"):
        name = str(row.get("area_name") or "")
        out[str(row["zip"]).zfill(5)] = {
            "name": None if not name or name.startswith("ZCTA5") else name,
            "rent_lower": _num(row.get("rent_lower_usd")),
            "rent_upper": _num(row.get("rent_upper_usd")),
            "transit": _num(row.get("transit")),
            "social": _num(row.get("social")),
            "quiet": _num(row.get("quiet")),
        }
    return out


def in_budget(budget) -> list[str]:
    """ZIPs that pass the recommender's budget filter (the same function recommend uses)."""
    try:
        budget = float(budget)
    except (TypeError, ValueError):
        return []
    df = recommender.filter_by_budget(recommender.load_area_features(), budget)
    return sorted(str(z).zfill(5) for z in df["zip"])


# ---------- compact views of tool results for the page ----------

def _recommend_view(result: dict) -> dict:
    keep = ("rank", "zip", "area_name", "rent_lower_usd", "rent_upper_usd", "rent_basis",
            "budget_position", "similarity", "matched_features", "feature_scores")
    recs = result.get("recommendations") or []
    return {
        "budget_max": result.get("budget_max"),
        "household": result.get("household"),
        "housing_preference": result.get("housing_preference"),
        "tags": result.get("tags"),
        "unscored_tags": result.get("unscored_tags"),
        "active_features": result.get("active_features"),
        "candidate_count": result.get("candidate_count"),
        "recommendations": [{k: r.get(k) for k in keep} for r in recs],
        "in_budget": in_budget(result.get("budget_max")),
        "rent_disclaimer": recs[0].get("rent_disclaimer") if recs else None,
    }


def _crowd_view(result: dict) -> dict:
    extracted = result.get("extracted") or {}
    quotes = []
    for theme, items in (extracted.get("themes") or {}).items():
        for item in items[:3]:
            quotes.append({"theme": theme, "stance": item.get("stance"),
                           "evidence": item.get("evidence") or item.get("text")})
    return {"zip_code": result.get("zip_code"), "theme": result.get("theme"),
            "summary": extracted.get("summary"), "quotes": quotes[:4]}


def _area_view(result: dict) -> dict:
    areas = result.get("areas") or []
    if len(areas) != 1:
        return {"area_count": len(areas)}
    a = areas[0]
    stats = a.get("stats") or {}
    return {"zip": a.get("zip"), "area_name": a.get("area_name"),
            "median_rent_usd": stats.get("median_rent_usd"),
            "zillow_rent_index": stats.get("zillow_rent_index"),
            "population": stats.get("population"),
            "unavailable": a.get("unavailable"), "top_coded": a.get("top_coded")}


def tool_view(call: dict) -> dict:
    """What the page shows for one tool call: name, arguments, status and a short result."""
    result = call.get("result") or {}
    status = result.get("status", "ok")
    view = {"tool": call.get("tool"), "args": call.get("args") or {}, "status": status}
    if status != "ok":
        view["message"] = result.get("error") or result.get("message") or result.get("reason")
        if call.get("tool") == "recommend" and "recommendations" in result:
            view["detail"] = _recommend_view(result)
        return view
    tool = call.get("tool")
    if tool == "recommend":
        view["detail"] = _recommend_view(result)
    elif tool == "crowd_themes":
        view["detail"] = _crowd_view(result)
    elif tool == "area_stats":
        view["detail"] = _area_view(result)
    elif tool == "ethics":
        view["detail"] = {"rules": [r.get("title") for r in result.get("rules") or []]}
    elif tool == "schema":
        view["detail"] = {"datasets": sorted((result.get("datasets") or {}).keys())
                          if isinstance(result.get("datasets"), dict) else None}
    return view


def run_turn(session: str | None, message: str) -> dict:
    with _LOCK:
        if not session or session not in _CHATS:
            session = uuid.uuid4().hex
            _CHATS[session] = agent.new_chat()
            while len(_CHATS) > MAX_CHATS:
                _CHATS.popitem(last=False)
        _CHATS.move_to_end(session)
        turn = agent.ask(_CHATS[session], message)
    return {
        "session": session,
        "reply": turn["reply"],
        "tools": [tool_view(c) for c in turn["tool_calls"]],
        "grounding_issues": turn["grounding_issues"],
    }


# ---------- HTTP ----------

class Handler(BaseHTTPRequestHandler):
    server_version = "Flow1ADemo/1.0"

    def log_message(self, fmt, *args):  # quieter console: one line per chat turn instead
        pass

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _client(self) -> str:
        """The visitor's IP. Behind a host's proxy it is the first X-Forwarded-For entry."""
        forwarded = self.headers.get("X-Forwarded-For", "")
        return forwarded.split(",")[0].strip() or self.client_address[0]

    def _json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload, default=str).encode(), "application/json")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(HTTPStatus.OK, (STATIC / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/miami_zips.json":
            self._send(HTTPStatus.OK, (STATIC / "miami_zips.json").read_bytes(), "application/json")
        elif self.path == "/api/areas":
            self._json(HTTPStatus.OK, area_table())
        elif self.path == "/healthz":  # for the host's health check; no Gemini call
            self._send(HTTPStatus.OK, b"ok", "text/plain")
        else:
            self._send(HTTPStatus.NOT_FOUND, b"Not found", "text/plain")

    def do_POST(self):
        if self.path not in ("/api/chat", "/api/plain"):
            return self._json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_BODY:
            return self._json(HTTPStatus.BAD_REQUEST, {"error": "Send a short JSON message."})
        try:
            data = json.loads(self.rfile.read(length))
            message = str(data.get("message", "")).strip()
            session = data.get("session")
        except (json.JSONDecodeError, AttributeError):
            return self._json(HTTPStatus.BAD_REQUEST, {"error": "The request was not valid JSON."})
        if not message:
            return self._json(HTTPStatus.BAD_REQUEST, {"error": "Type a message first."})
        if len(message) > MAX_MESSAGE:
            return self._json(HTTPStatus.BAD_REQUEST, {"error": f"Keep messages under {MAX_MESSAGE} characters."})
        if not allow(self._client()):
            return self._json(HTTPStatus.TOO_MANY_REQUESTS, {
                "error": f"That's {RATE_LIMIT} messages in {RATE_WINDOW // 60} minutes. Try again in a few minutes."})
        try:
            if self.path == "/api/plain":
                out = plain_turn(message)
                print(f"  plain gemini: {len(out['grounding_issues'])} unsupported claim(s)")
                return self._json(HTTPStatus.OK, out)
            out = run_turn(session if isinstance(session, str) else None, message)
        except SystemExit as exc:  # agent exits when GEMINI_API_KEY is missing
            return self._json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(exc)})
        except Exception as exc:  # Gemini down, quota used up, network error
            print(f"  [error] {type(exc).__name__}: {exc}")
            return self._json(HTTPStatus.BAD_GATEWAY,
                              {"error": f"The agent could not answer ({type(exc).__name__}). Try again in a minute."})
        tools = ", ".join(t["tool"] for t in out["tools"]) or "none"
        print(f"  turn: tools={tools} grounding_issues={len(out['grounding_issues'])}")
        return self._json(HTTPStatus.OK, out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    # A host such as Render sets PORT; then listen on all interfaces so it can reach us.
    hosted = "PORT" in os.environ
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8000)))
    parser.add_argument("--host", default="0.0.0.0" if hosted else "127.0.0.1")
    args = parser.parse_args(argv)
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Flow 1A demo running at http://{args.host}:{args.port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
