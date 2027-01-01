#!/usr/bin/env python3
"""Regenerate src/data/world-dots.ts from Natural Earth country geometry.

    python scripts/build-world-dots.py [--step 2.0]

The map is an equirectangular dot matrix: every cell whose centre falls inside a
country polygon becomes a dot, and dots are merged into horizontal runs so the
whole landmass is a single SVG <path>. Source data is public domain.
"""
import argparse
import json
import os
import urllib.request

SRC = "https://raw.githubusercontent.com/johan/world.geo.json/master/countries.geo.json"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "src", "data", "world-dots.ts")
W, H = 720, 360


def rings(geo):
    out = []
    for feature in geo["features"]:
        geom = feature.get("geometry")
        if not geom:
            continue
        if geom["type"] == "Polygon":
            out.append(geom["coordinates"])
        elif geom["type"] == "MultiPolygon":
            out.extend(geom["coordinates"])
    return out


def inside(lon, lat, ring):
    hit = False
    for i in range(len(ring)):
        x1, y1 = ring[i][0], ring[i][1]
        x2, y2 = ring[(i + 1) % len(ring)][0], ring[(i + 1) % len(ring)][1]
        if (y1 > lat) != (y2 > lat):
            if lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
                hit = not hit
    return hit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", type=float, default=2.0)
    step = ap.parse_args().step

    raw = urllib.request.urlopen(urllib.request.Request(SRC, headers={"User-Agent": "strain-origins"}), timeout=90).read()
    polys = rings(json.loads(raw))

    boxes = []
    for poly in polys:
        ring = poly[0]
        lons = [p[0] for p in ring]
        lats = [p[1] for p in ring]
        boxes.append((min(lons), min(lats), max(lons), max(lats), ring))

    cols, rows = int(360 // step), int(180 // step)
    dots = []
    for r in range(rows):
        lat = 90 - step * (r + 0.5)
        for c in range(cols):
            lon = -180 + step * (c + 0.5)
            for x0, y0, x1, y1, ring in boxes:
                if x0 - 0.01 <= lon <= x1 + 0.01 and y0 - 0.01 <= lat <= y1 + 0.01 and inside(lon, lat, ring):
                    dots.append((c, r))
                    break

    px = W / cols
    segs = []
    for r in range(rows):
        row = sorted(c for (c, rr) in dots if rr == r)
        if not row:
            continue
        y = round((r + 0.5) * (H / rows), 2)
        start = prev = row[0]
        for c in row[1:] + [None]:
            if c is not None and c == prev + 1:
                prev = c
                continue
            x0 = round((start + 0.5) * px, 1)
            x1 = round((prev + 0.5) * px, 1)
            segs.append(f"M{x0} {y}h{round(x1 - x0, 1)}")
            if c is not None:
                start = prev = c

    path = "".join(segs)
    ts = f"""// Generated from Natural Earth country geometry (johan/world.geo.json, public domain).
// Equirectangular dot matrix, {cols} x {rows} cells at {step} degrees, merged into one path.
// Regenerate with scripts/build-world-dots.py; do not hand-edit.
export const MAP_WIDTH = {W};
export const MAP_HEIGHT = {H};
export const MAP_STEP = {step};
export const WORLD_DOT_PATH = "{path}";
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(ts)
    print(f"{len(dots)} land dots, {len(segs)} path segments -> {OUT}")


if __name__ == "__main__":
    main()
