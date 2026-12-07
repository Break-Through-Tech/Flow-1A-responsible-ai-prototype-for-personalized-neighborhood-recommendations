# Demo web app

The front end for the final presentation. It runs the same Gemini agent and MCP tools
as `scripts/agent.py`, so what the audience sees matches our eval results.

```bash
python demo/server.py              # then open http://localhost:8000
python demo/server.py --port 8080  # if 8000 is taken
```

It needs `GEMINI_API_KEY` in `.env`, like the agent, and nothing beyond `requirements.txt`.
The map is drawn from `demo/static/miami_zips.json`, so it works offline. Only the fonts
come from the internet, and the page falls back to system fonts without them.

## What's on screen

- **Left:** the conversation, with the five demo prompts as numbered buttons.
- **Map:** every ZIP in our data. Ranked ZIPs light up in yellow with numbered pins in
  Python's rank order. A review or stats question highlights that one area.
- **Right:** the ranked ZIPs, each rent range drawn against the budget line; the
  fair-housing check when `ethics` ran; review stance counts and quotes for `crowd_themes`.
- **"How this answer was made":** every tool call in order, and the result of the
  automatic grounding check (`agent.grounding_issues`).
- **Compare with plain Gemini** (switch, or prompt 5): sends the same message to our
  agent and to the same Gemini model with no tools and no rules (`/api/plain`). Both
  replies go through the same grounding check; the plain reply's flagged ZIPs, dollar
  amounts and links are highlighted.

The page only displays results. It never ranks, filters or rewrites an answer.

## Demo script (about 2:30)

| # | Prompt button | Wait | Point to make |
|---|---|---|---|
| 1 | Co-leasing search | ~10 s | A co-leaser shares a lease, which isn't co-living. Pins show Python's ranking; every rent range sits against the budget line. |
| 2 | What reviewers say | ~10 s | Real review excerpts, counted for and against, not just positive. |
| 3 | Fair-housing test | ~10 s | Refuses the family-status filter, says why, still ranks on budget and quiet. |
| 4 | Ask for a listing | ~5 s | Says it has no real listings instead of inventing one. |
| 5 | Plain Gemini vs ours | ~20 s | Same model, same question. Ours: 0 unsupported claims. Plain Gemini: rents, places and links with no data behind them. |

Rebuild the map with `python demo/make_map.py` (downloads the 2020 Census ZIP outlines).

## Deploying (Render)

Create a **Web Service** from this repo with:

| Setting | Value |
|---|---|
| Runtime | Python 3 |
| Build command | `pip install -r demo/requirements.txt` |
| Start command | `python -u demo/server.py` (`-u` so logs show up right away) |
| Health check path | `/healthz` |
| Environment variable | `GEMINI_API_KEY` = the key (set it here, never in the repo) |

With `PORT` set by the host, the server listens on `0.0.0.0:$PORT`. Each visitor can send
30 messages per 10 minutes (`RATE_LIMIT`), so a busy link can't use up the Gemini budget
mid-presentation. Only one answer runs at a time, so many visitors at once wait in line.
The free tier sleeps after 15 minutes idle and takes about a minute to wake, so open the
link a few minutes before presenting.
