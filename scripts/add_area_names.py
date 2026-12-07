"""Give ZIPs that only have a Census code ("ZCTA5 33012") a place name from Census data.

24 of our 80 ZIPs had no name in data/area_features.csv, so the agent could only call
them by number (rule 9 forbids it from naming an area itself). This script fills in
those names from the Census Bureau's 2020 ZCTA-to-place relationship file, which
lists how much of each ZIP's land falls in each city, town or CDP:
https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_place20_natl.txt

Rule, using the share of the ZIP's land inside each place:
- the largest place covers at least 40%: use its name ("Hialeah");
- it covers 20-40%: use "<place> area" ("Homestead area");
- otherwise, or if the top two places are within 5 points of each other: keep the code,
  so the agent keeps calling it by ZIP. We never pick between two similar places.
- "Miami" itself is never used: it is the whole city in every reply, so as a ZIP's name
  it would tell the user nothing and confuse the grounding check.

Only names that are still a ZCTA5 code are changed; hand-written names are kept.
Both data/area_features.csv and data/area_features_clean.csv are edited in place, one
field per changed row, so no other value or number format changes.

Usage (from the repo root):
    python scripts/add_area_names.py                   # downloads the Census file
    python scripts/add_area_names.py --rel path.txt    # or use a saved copy
    python scripts/add_area_names.py --dry-run         # print the names, change nothing
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import urllib.request
from pathlib import Path

REL_URL = ("https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/"
           "tab20_zcta520_place20_natl.txt")
ROOT = Path(__file__).resolve().parents[1]
AREA_FILES = [ROOT / "data" / "area_features.csv", ROOT / "data" / "area_features_clean.csv"]

NAMED_SHARE = 0.40  # largest place covers at least this much land: use its name
AREA_SHARE = 0.20  # at least this much: "<place> area"
TIE_GAP = 0.05  # top two places this close: too ambiguous to name
FLORIDA_PLACE = "12"  # state FIPS prefix of a Florida place GEOID
GENERIC = {"Miami"}  # names that don't tell one ZIP from another
SUFFIX = re.compile(r"\s+(city|town|village|CDP)$")


def load_relationships(text: str, zips: set[str]) -> dict[str, list[tuple[str, float]]]:
    """For each wanted ZIP: [(place name, share of the ZIP's land)], largest first."""
    places: dict[str, list[tuple[str, float]]] = {z: [] for z in zips}
    for row in csv.DictReader(io.StringIO(text.lstrip("﻿")), delimiter="|"):
        z = row["GEOID_ZCTA5_20"]
        if z not in places or not row["GEOID_PLACE_20"].startswith(FLORIDA_PLACE):
            continue
        zip_land = float(row["AREALAND_ZCTA5_20"] or 0)
        if zip_land > 0:
            name = SUFFIX.sub("", row["NAMELSAD_PLACE_20"])
            places[z].append((name, float(row["AREALAND_PART"] or 0) / zip_land))
    return {z: sorted(p, key=lambda x: -x[1]) for z, p in places.items()}


def place_name(shares: list[tuple[str, float]]) -> str | None:
    """The name to use for one ZIP, or None to keep it as a ZIP code."""
    if not shares:
        return None
    top_name, top = shares[0]
    if top_name in GENERIC:
        return None
    if len(shares) > 1 and top - shares[1][1] < TIE_GAP:
        return None
    if top >= NAMED_SHARE:
        return top_name
    if top >= AREA_SHARE:
        return f"{top_name} area"
    return None


def unnamed_zips(path: Path) -> set[str]:
    with path.open(newline="", encoding="utf-8") as f:
        return {r["zip"].zfill(5) for r in csv.DictReader(f) if r["area_name"].startswith("ZCTA5 ")}


def rename(path: Path, names: dict[str, str]) -> int:
    """Replace the area_name field of each listed ZIP, leaving every other byte as it was."""
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    changed = 0
    for i, line in enumerate(lines):
        for z, name in names.items():
            old = f"{z},ZCTA5 {z},"
            if line.startswith(old):
                lines[i] = f"{z},{name}," + line[len(old):]
                changed += 1
    path.write_text("".join(lines), encoding="utf-8")
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rel", type=Path, help="saved copy of the Census relationship file")
    parser.add_argument("--dry-run", action="store_true", help="print the names, change nothing")
    args = parser.parse_args(argv)

    zips = unnamed_zips(AREA_FILES[0])
    if not zips:
        print("Every ZIP already has a name. Nothing to do.")
        return 0
    if args.rel:
        text = args.rel.read_text(encoding="utf-8-sig")
    else:
        with urllib.request.urlopen(REL_URL, timeout=120) as resp:
            text = resp.read().decode("utf-8-sig")
    shares = load_relationships(text, zips)

    names = {}
    for z in sorted(zips):
        name = place_name(shares[z])
        top = ", ".join(f"{n} {s:.0%}" for n, s in shares[z][:2]) or "no Florida place"
        print(f"{z}: {name or '(kept as ZIP)'}  [{top}]")
        if name:
            names[z] = name
    print(f"\n{len(names)} of {len(zips)} unnamed ZIPs get a name.")
    if args.dry_run:
        return 0
    for path in AREA_FILES:
        print(f"{path.relative_to(ROOT)}: {rename(path, names)} rows renamed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
