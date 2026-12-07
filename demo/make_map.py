"""Build demo/static/miami_zips.json: SVG outlines of our 80 Miami-Dade ZIPs for the demo map.

Source: 2020 Census ZIP Code Tabulation Area outlines from the Census Bureau's TIGERweb
service (public domain), simplified to about 90 m. The page draws them as inline SVG,
so the demo map needs no map tiles and works offline.

Run from the repo root:
    python demo/make_map.py                    # downloads the outlines
    python demo/make_map.py --geojson z.json   # or use a saved TIGERweb GeoJSON
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "static" / "miami_zips.json"
URL = ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/"
       "PUMA_TAD_TAZ_UGA_ZCTA/MapServer/1/query")

# Map window (degrees): urban Miami-Dade from Homestead to Aventura, coast included.
WEST, EAST, SOUTH, NORTH = -80.70, -80.08, 25.36, 25.985
WIDTH = 1000  # SVG units; height follows from the window and latitude


def fetch(zips: list[str]) -> dict:
    where = "ZCTA5 IN (" + ",".join(f"'{z}'" for z in zips) + ")"
    query = urllib.parse.urlencode({
        "where": where, "outFields": "ZCTA5", "f": "geojson", "outSR": "4326",
        "geometryPrecision": "4", "maxAllowableOffset": "0.0008",
    })
    with urllib.request.urlopen(f"{URL}?{query}", timeout=120) as resp:
        return json.load(resp)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--geojson", type=Path, help="saved TIGERweb GeoJSON instead of downloading")
    args = parser.parse_args(argv)
    with (ROOT / "data" / "area_features_clean.csv").open(newline="", encoding="utf-8") as f:
        zips = [r["zip"].zfill(5) for r in csv.DictReader(f)]
    geo = json.loads(args.geojson.read_text(encoding="utf-8")) if args.geojson else fetch(zips)

    kx = math.cos(math.radians((SOUTH + NORTH) / 2))  # shrink longitude to keep shapes true
    scale = WIDTH / ((EAST - WEST) * kx)
    height = round((NORTH - SOUTH) * scale)

    def xy(lon, lat):
        return round((lon - WEST) * kx * scale, 1), round((NORTH - lat) * scale, 1)

    out = {}
    for feat in geo["features"]:
        z = feat["properties"]["ZCTA5"]
        g = feat["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        d, best = [], (0.0, None)
        for poly in polys:
            for ring in poly:
                pts = [xy(*p) for p in ring]
                d.append("M" + "L".join(f"{x},{y}" for x, y in pts) + "Z")
            # label point: area-weighted centroid of the largest outer ring
            ring = [xy(*p) for p in poly[0]]
            a = cx = cy = 0.0
            for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
                c = x1 * y2 - x2 * y1
                a += c; cx += (x1 + x2) * c; cy += (y1 + y2) * c
            if a and abs(a) > best[0]:
                best = (abs(a), (round(cx / (3 * a), 1), round(cy / (3 * a), 1)))
        x, y = best[1]
        out[z] = {"d": "".join(d), "x": min(max(x, 20), WIDTH - 20), "y": min(max(y, 20), height - 20)}

    # water labels, in map coordinates
    labels = {"bay": xy(-80.215, 25.60), "ocean": xy(-80.112, 25.56)}

    missing = sorted(set(zips) - set(out))
    OUT.write_text(json.dumps({
        "source": "2020 Census ZCTA outlines, U.S. Census Bureau TIGERweb (public domain)",
        "width": WIDTH, "height": height, "labels": labels, "zips": out,
    }, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(out)} ZIPs, {OUT.stat().st_size // 1024} KB"
          + (f"; missing {missing}" if missing else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
