"""Task #15 ablation: cosine baseline vs active-dimension scoring.

Run from the repo root:  python eval/run_ablation.py
Prints Precision@3/@5 for all 20 profiles and split into P1-P5 (hand-labeled
anchors) and P6-P20 (labels picked from the top feature scores, which favors
active scoring), plus where Downtown (33128) lands for the quiet profiles.
"""
from __future__ import annotations

import statistics
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from eval import run_eval as h  # noqa: E402
from scripts import recommender as rec  # noqa: E402

VARIANTS = [
    ("A. cosine (baseline)", "cosine", None),
    ("B. active, all weights 1.0", "active", {"transit": 1.0, "social": 1.0, "quiet": 1.0, "co_living_friendly": 1.0}),
    ("C. active, co_living 0.5 (tuned)", "active", None),
]
ANCHORS = {f"P{i}" for i in range(1, 6)}


def _p(rows, k, ids=None):
    vals = [r["precision"][k] for r in rows if r["status"] == "ok" and (ids is None or r["profile_id"].split("_")[0] in ids)]
    return statistics.fmean(vals) if vals else float("nan")


def main() -> int:
    profiles = h.load_profiles(h.PROFILES_PATH)
    ref = h.load_reference(h.AREA_PATH, h.PUBLIC_PATH)
    later = {p["profile_id"].split("_")[0] for p in profiles} - ANCHORS
    print(f"{'variant':34}{'P@3':>7}{'P@5':>7}{'P1-5 P@3':>10}{'P6-20 P@3':>11}{'P1-5 P@5':>10}{'P6-20 P@5':>11}")
    original = dict(rec.FEATURE_WEIGHTS)
    for name, scoring, weights in VARIANTS:
        rec.FEATURE_WEIGHTS.clear(); rec.FEATURE_WEIGHTS.update(weights or original)
        rows = [h.evaluate_profile(p, ref, 5, None, scoring) for p in profiles]
        print(f"{name:34}{_p(rows,3):>7.3f}{_p(rows,5):>7.3f}{_p(rows,3,ANCHORS):>10.3f}"
              f"{_p(rows,3,later):>11.3f}{_p(rows,5,ANCHORS):>10.3f}{_p(rows,5,later):>11.3f}")
    rec.FEATURE_WEIGHTS.clear(); rec.FEATURE_WEIGHTS.update(original)

    print("\nDowntown (33128) rank for quiet-only profiles (cosine -> active):")
    for p in profiles:
        if p["tags"] == ["quiet"] or set(p["tags"]) == {"quiet"}:
            req = {k: p[k] for k in ("household", "housing_preference", "budget_max", "tags")}
            ranks = []
            for scoring in ("cosine", "active"):
                zips = [r["zip"] for r in rec.recommend(req, top_k=200, scoring=scoring)["recommendations"]]
                ranks.append(zips.index("33128") + 1 if "33128" in zips else "-")
            print(f"  {p['profile_id']:28} {ranks[0]} -> {ranks[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
