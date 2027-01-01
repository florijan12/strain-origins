#!/usr/bin/env python3
"""Trace a real cannabis leaf (Wikimedia Commons, public domain) into an SVG path.

Pipeline: sharp rasterises the reference to a 1-byte-per-pixel grayscale buffer,
this script thresholds it, keeps the largest connected component, walks its outer
boundary (Moore neighbourhood tracing), simplifies it (Douglas-Peucker) and fits
the result into the mark's 128-unit box. Accuracy is checked by intersecting the
traced polygon with the source mask and reporting IoU.

    python scripts/trace_leaf.py            # trace + verify
"""
import json
import math
import os
import subprocess
import sys

ROOT = "C:/Users/User/strain-origins"
REF = os.path.join(ROOT, "design", "reference", "potleaf.jpg")
OUT = os.path.join(ROOT, "design", "preview")
WORK = os.path.join(ROOT, "design", "reference")

RASTER_WIDTH = 512          # tracing resolution
BACKGROUND = 232            # >= this in grayscale is paper, not leaf
SIMPLIFY = {"fine": 1.1, "mark": 2.6}   # Douglas-Peucker tolerance, in raster px
BOX = 128.0                 # mark viewBox
PAD = 6.0                   # padding inside the box
BASELINE = 118.0            # y of the petiole end inside the box


# ---------------------------------------------------------------- rasterise
def rasterise(path, width):
    raw = os.path.join(WORK, "_ref.raw")
    meta = os.path.join(WORK, "_ref.json")
    script = os.path.join(WORK, "_raster.mjs")
    with open(script, "w", encoding="utf-8") as fh:
        fh.write(
            "import sharp from 'sharp';\n"
            "import { writeFileSync } from 'node:fs';\n"
            "const [input, out, metaOut, width] = process.argv.slice(2);\n"
            "const img = sharp(input).resize({ width: Number(width), fit: 'inside' });\n"
            "const { data, info } = await img.greyscale().raw().toBuffer({ resolveWithObject: true });\n"
            "writeFileSync(out, data);\n"
            "writeFileSync(metaOut, JSON.stringify({ width: info.width, height: info.height }));\n"
            "console.log(`${info.width}x${info.height}`);\n"
        )
    r = subprocess.run(["node", script, path.replace(os.sep, "/"), raw.replace(os.sep, "/"),
                        meta.replace(os.sep, "/"), str(width)], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr)
        sys.exit(1)
    info = json.loads(open(meta, encoding="utf-8").read())
    data = open(raw, "rb").read()
    return data, info["width"], info["height"]


# ---------------------------------------------------------------- threshold
def mask_from(data, w, h, cutoff=BACKGROUND):
    return [1 if data[i] < cutoff else 0 for i in range(w * h)]


def largest_component(mask, w, h):
    seen = bytearray(w * h)
    best = []
    for start in range(w * h):
        if mask[start] == 0 or seen[start]:
            continue
        stack = [start]
        seen[start] = 1
        comp = []
        while stack:
            idx = stack.pop()
            comp.append(idx)
            x, y = idx % w, idx // w
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h:
                        n = ny * w + nx
                        if mask[n] and not seen[n]:
                            seen[n] = 1
                            stack.append(n)
        if len(comp) > len(best):
            best = comp
    keep = bytearray(w * h)
    for idx in best:
        keep[idx] = 1
    return keep, best


# ---------------------------------------------------------------- trace
NEIGHBOURS = [(1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1)]


def trace_outline(keep, w, h):
    """Moore-neighbour boundary tracing, clockwise, from the topmost-left pixel."""
    start = next(i for i in range(w * h) if keep[i])
    sx, sy = start % w, start // w
    contour = [(sx, sy)]
    # previous direction index: came from the left
    direction = 6
    x, y = sx, sy
    for _ in range(8 * w * h):
        for k in range(8):
            d = (direction + 6 + k) % 8      # start searching from the back-neighbour
            dx, dy = NEIGHBOURS[d]
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and keep[ny * w + nx]:
                contour.append((nx, ny))
                direction = d
                x, y = nx, ny
                break
        else:
            break
        if (x, y) == (sx, sy) and len(contour) > 8:
            break
    return contour


# ---------------------------------------------------------------- simplify
def rdp(points, tol):
    if len(points) < 3:
        return points
    (x1, y1), (x2, y2) = points[0], points[-1]
    dx, dy = x2 - x1, y2 - y1
    norm = math.hypot(dx, dy) or 1e-9
    worst, index = 0.0, 0
    for i in range(1, len(points) - 1):
        px, py = points[i]
        dist = abs(dy * px - dx * py + x2 * y1 - y2 * x1) / norm
        if dist > worst:
            worst, index = dist, i
    if worst > tol:
        left = rdp(points[: index + 1], tol)
        right = rdp(points[index:], tol)
        return left[:-1] + right
    return [points[0], points[-1]]


def smooth_closed(points, window=3):
    """Light smoothing so pixel stair-steps do not survive into the mark."""
    n = len(points)
    out = []
    for i in range(n):
        xs = [points[(i + k) % n][0] for k in range(-window, window + 1)]
        ys = [points[(i + k) % n][1] for k in range(-window, window + 1)]
        out.append((sum(xs) / len(xs), sum(ys) / len(ys)))
    return out


# ---------------------------------------------------------------- fit + emit
def fit_to_box(points, w, h):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    spanx, spany = maxx - minx, maxy - miny
    scale = min((BOX - 2 * PAD) / spanx, (BOX - 2 * PAD) / spany)
    # centre horizontally, drop the petiole end on the baseline
    tx = BOX / 2 - (minx + maxx) / 2 * scale
    ty = BASELINE - maxy * scale
    return [(x * scale + tx, y * scale + ty) for x, y in points], scale


def path_from(points, precision=1):
    fmt = lambda v: f"{round(v, precision):g}"  # noqa: E731
    d = "M" + " ".join(fmt(v) for v in points[0])
    for x, y in points[1:]:
        d += f"L{fmt(x)} {fmt(y)}"
    return d + "Z"


def polygon_area(points):
    a = 0.0
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2


def fill_polygon(points, w, h):
    """Scanline-fill the traced polygon into a raster mask (same coords as keep)."""
    grid = bytearray(w * h)
    n = len(points)
    for y in range(h):
        crossings = []
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 > y) != (y2 > y):
                crossings.append((x2 - x1) * (y - y1) / (y2 - y1) + x1)
        crossings.sort()
        for k in range(0, len(crossings) - 1, 2):
            a, b = crossings[k], crossings[k + 1]
            for x in range(max(0, int(math.floor(a))), min(w, int(math.ceil(b)) + 1)):
                if a <= x + 0.5 <= b:
                    grid[y * w + x] = 1
    return grid


def iou(points, keep, w, h):
    """Intersection over union between the traced polygon and the source mask."""
    filled = fill_polygon(points, w, h)
    inter = sum(1 for i in range(w * h) if filled[i] and keep[i])
    union = sum(1 for i in range(w * h) if filled[i] or keep[i])
    return inter / max(1, union)


def main():
    data, w, h = rasterise(REF, RASTER_WIDTH)
    mask = mask_from(data, w, h)
    keep, comp = largest_component(mask, w, h)
    print(f"raster {w}x{h}, foreground {sum(mask)}, largest component {len(comp)}")
    contour = trace_outline(keep, w, h)
    print(f"raw contour points {len(contour)}")

    results = {}
    for name, tol in SIMPLIFY.items():
        simplified = rdp(smooth_closed(contour, 2), tol)
        if simplified[0] != simplified[-1]:
            simplified.append(simplified[0])
        score = iou(simplified, keep, w, h)
        fitted, scale = fit_to_box(simplified, w, h)
        results[name] = {"points": len(fitted), "iou": score, "scale": scale, "path": path_from(fitted)}
        print(f"{name:<5} tol={tol:<4} points={len(fitted):<4} IoU={score:.3f}")

    spec = {
        "source": "design/reference/potleaf.jpg (Wikimedia Commons, public domain)",
        "raster": [w, h],
        "leaf": {k: {"points": v["points"], "iou": round(v["iou"], 3)} for k, v in results.items()},
        "paths": {k: v["path"] for k, v in results.items()},
    }
    with open(os.path.join(WORK, "leaf-trace.json"), "w", encoding="utf-8") as fh:
        json.dump(spec, fh)

    # render the traced paths for review, plus the source silhouette
    svgs = []
    for name, v in results.items():
        svgs.append((f"trace-{name}", v["path"]))
    for name, path in svgs:
        body = f'<rect width="128" height="128" fill="#0b0e12"/><path d="{path}" fill="#34d399"/>'
        body += f'<path d="{path}" fill="none" stroke="#6ee7b7" stroke-width="0.6"/>'
        with open(os.path.join(OUT, f"{name}.svg"), "w", encoding="utf-8") as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="512" height="512">{body}</svg>')
    # the reference silhouette itself, same box, for a side-by-side
    sil = []
    for y in range(h):
        for x in range(w):
            if keep[y * w + x]:
                sil.append((x, y))
    silf, _ = fit_to_box(sil, w, h)
    d = "M" + " ".join(f"{round(x,1):g} {round(y,1):g}" for x, y in silf[:1])
    for x, y in silf[1:]:
        d += f"L{round(x,1):g} {round(y,1):g}"
    with open(os.path.join(OUT, "trace-source.svg"), "w", encoding="utf-8") as fh:
        fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="512" height="512">'
                 f'<rect width="128" height="128" fill="#0b0e12"/><path d="{d}Z" fill="#34d399"/></svg>')
    print("wrote trace-fine.svg, trace-mark.svg, trace-source.svg")


if __name__ == "__main__":
    main()
