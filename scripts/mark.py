#!/usr/bin/env python3
"""Strain Origins — mark system.

Single source of truth for the leaf geometry, the concept framings, the raster
previews, the browsable sheet and the shipped assets.

    python scripts/mark.py            # previews + sheet + assets
    python scripts/mark.py --preview   # previews + sheet only

Leaf: seven leaflets, each a Beta-shaped blade (narrow base, widest just under
mid-length, acuminate tip) with fine serration, attached at staggered points
along the petiole — the stagger is what opens the sinuses and stops the mark
reading as a maple leaf.
"""
import json
import math
import os
import subprocess
import sys

ROOT = "C:/Users/User/strain-origins"
PREVIEW = os.path.join(ROOT, "design", "preview")
MARKS = os.path.join(ROOT, "design", "marks")
SHEET = os.path.join(ROOT, "design", "logo-concepts.html")

# ---------------------------------------------------------------- geometry
LEAF = {
    "length": 58.0,        # longest leaflet, in viewBox units
    "base": 76.0,          # petiole origin (viewBox y)
    "ratio": 0.240,        # width / length of the widest leaflet
    "beta": (1.1, 1.0),    # profile shape: peak just under half the length
    "teeth": 18,
    "serration": 0.05,
    "stem": 11.0,
}
LAYOUT = {                 # (angle°, length factor, attach offset along petiole)
    7: [(0, 1.00, 0), (34, 0.95, 9), (64, 0.82, 19), (88, 0.62, 27)],
    5: [(0, 1.00, 0), (40, 0.88, 13), (80, 0.66, 25)],
}

BG = "#0b100e"
INK = "#ecf3ef"
JADE = "#34d399"
PLATE_DARK = "#08110c"
LINE = "#24312b"
LINE_STRONG = "#34473e"
SURFACE = "#121815"


def triangle(v):
    return 2 * abs(2 * ((v % 1 + 1) % 1) - 1) - 1


def _profile(t, a, b):
    return (t ** a) * ((1 - t) ** b)


def leaflet_d(length, width, teeth, serration, beta, samples=180):
    a, b = beta
    norm = _profile(a / (a + b), a, b)
    side = []
    for i in range(samples + 1):
        t = max(1e-6, i / samples)
        shape = _profile(t, a, b) / norm
        factor = 1 + serration * triangle(t * teeth)
        side.append((shape * factor * width / 2, -length * t))
    d = "M0 0"
    for x, y in side:
        d += f"L{x:.2f} {y:.2f}"
    for x, y in reversed(side):
        d += f"L{-x:.2f} {y:.2f}"
    return d + "Z"


def leaf_body(density=7, fill=None, stroke=None, stroke_width=2.6, rib=None, stem=True):
    """Leaflet paths plus an optional petiole, in viewBox coordinates."""
    out = []
    for angle, factor, offset in LAYOUT[density]:
        length = LEAF["length"] * factor
        width = LEAF["length"] * LEAF["ratio"] * (0.98 if angle else 1.0)
        teeth = max(6, round(LEAF["teeth"] * factor))
        d = leaflet_d(length, width, teeth, LEAF["serration"], LEAF["beta"])
        style = ""
        if fill:
            style = f' fill="{fill}"'
        elif stroke:
            style = f' fill="none" stroke="{stroke}" stroke-width="{stroke_width}" stroke-linejoin="round"'
        for a in ({angle, -angle} if angle else {angle}):
            out.append(
                f'<g transform="translate(64 {LEAF["base"] + offset}) rotate({a})">'
                f'<path d="{d}"{style}/></g>'
            )
    if stem:
        top = LEAF["base"] + LAYOUT[density][-1][2] - 4
        colour = fill or stroke
        out.append(
            f'<rect x="61.4" y="{top:.1f}" width="5.2" height="{LEAF["stem"]:.1f}" '
            f'rx="2.6" fill="{colour}"/>'
        )
    if rib:
        out.append(
            f'<path d="M64 {LEAF["base"] - 4:.1f} V{LEAF["base"] - LEAF["length"] * 0.62:.1f}" '
            f'stroke="{rib}" stroke-width="2.6" stroke-linecap="round" fill="none"/>'
        )
    return "".join(out)


def svg(body, width=128, size=None, box=128):
    attrs = f'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {box} {box}"'
    if size:
        attrs += f' width="{size}" height="{size}"'
    return f"<svg {attrs}>{body}</svg>"


# ---------------------------------------------------------------- concepts
def concept_section():
    bands = "".join(
        f'<path d="M16 {y}h96" stroke="{JADE}" stroke-width="1.7" opacity=".38" stroke-linecap="round"/>'
        for y in (92, 104, 116)
    )
    pegs = (
        f'<path d="M6 26h12" stroke="{JADE}" stroke-width="2.5" stroke-linecap="round"/>'
        f'<path d="M6 40h7" stroke="{JADE}" stroke-width="2.5" stroke-linecap="round"/>'
    )
    return (
        f'<rect x="4" y="4" width="120" height="120" rx="16" fill="none" '
        f'stroke="{LINE_STRONG}" stroke-width="1.6"/>'
        f'{bands}'
        f'<g transform="scale(.8) translate(16 22)">{leaf_body(fill=SURFACE)}</g>'
        f'<g transform="scale(.8) translate(16 22)">'
        f'{leaf_body(stroke=JADE, stroke_width=2.8)}</g>'
        f'{pegs}'
    )


def concept_datum():
    ticks = "".join(
        f'<path d="M{x} 119v{7 if x in (28, 64, 100) else 5}"/>' for x in (28, 46, 64, 82, 100)
    )
    return (
        leaf_body(fill=JADE)
        + f'<path d="M28 119h72" stroke="{JADE}" stroke-width="2.4" stroke-linecap="round"/>'
        + f'<g stroke="{JADE}" stroke-width="2.4" stroke-linecap="round">{ticks}</g>'
    )


def concept_grid():
    grid = "".join(
        f'<path d="M22 {y}h84"/>' for y in (22, 48, 74, 100)
    ) + "".join(f'<path d="M{x} 22v92"/>' for x in (22, 48, 74, 100))
    return (
        f'<g stroke="{SURFACE}" stroke-width="1.4" fill="none" opacity=".5">{grid}</g>'
        f'<rect x="24" y="50" width="24" height="24" fill="{JADE}" opacity=".14"/>'
        f'<g transform="scale(.62) translate(39 51)">{leaf_body(fill=JADE, stem=False)}</g>'
        f'<rect x="24" y="50" width="24" height="24" fill="none" stroke="{JADE}" stroke-width="2.4"/>'
        f'<g stroke="{JADE}" stroke-width="2" stroke-linecap="round">'
        f'<path d="M10 74h6"/><path d="M10 100h4"/><path d="M74 10v6"/><path d="M100 10v4"/></g>'
    )


def concept_profile():
    return (
        f'<g transform="scale(.86) translate(10 2)">{leaf_body(fill=JADE, stem=False)}</g>'
        f'<path d="M64 78v14" stroke="{JADE}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<g fill="none" stroke="{JADE}">'
        f'<rect x="16" y="92" width="96" height="14" stroke-width="1.7" opacity=".55"/>'
        f'<rect x="16" y="106" width="96" height="14" stroke-width="1.7" opacity=".32"/>'
        f'<path d="M16 99h96" stroke-width="1.4" opacity=".45"/>'
        f'</g>'
    )


def concept_sherd():
    shard = "M20 30L64 16L108 34L112 78L86 112L44 110L16 76Z"
    cracks = "M20 30L44 52M108 34L78 46M112 78L84 70M86 112L80 84M16 76L40 66"
    return (
        f'<path d="{shard}" fill="none" stroke="{LINE_STRONG}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<path d="{cracks}" fill="none" stroke="{LINE_STRONG}" stroke-width="1.4" opacity=".7"/>'
        f'<g transform="scale(.62) translate(39 46)">{leaf_body(fill=JADE, stem=False)}</g>'
    )


CONCEPTS = {
    "A": ("Section Leaf", concept_section),
    "B": ("Datum Leaf", concept_datum),
    "C": ("Excavation Grid", concept_grid),
    "D": ("Stratified Leaf", concept_profile),
    "E": ("Sherd Leaf", concept_sherd),
}


def plate(size=128, radius=28, leaf_fill=PLATE_DARK, plate_fill=JADE, bar=True, pad=0.94):
    body = f'<rect x="0" y="0" width="128" height="128" rx="{radius}" fill="{plate_fill}"/>'
    body += f'<g transform="translate(64 64) scale({pad}) translate(-64 -62)">'
    body += leaf_body(fill=leaf_fill, stem=False)
    if bar:
        ticks = "".join(
            f'<path d="M{x} 119v{7 if x in (28, 64, 100) else 5}"/>' for x in (28, 46, 64, 82, 100)
        )
        body += (
            f'<path d="M28 119h72" stroke="{leaf_fill}" stroke-width="6" stroke-linecap="round"/>'
            f'<g stroke="{leaf_fill}" stroke-width="6" stroke-linecap="round">{ticks}</g>'
        )
    body += "</g>"
    return body


# ---------------------------------------------------------------- output
def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    return path


def raster(files, out_dir):
    cfg = os.path.join(out_dir, "_raster.json")
    with open(cfg, "w", encoding="utf-8") as fh:
        json.dump({"files": files, "out": out_dir.replace(os.sep, "/")}, fh)
    script = os.path.join(out_dir, "_raster.mjs")
    with open(script, "w", encoding="utf-8") as fh:
        fh.write(
            "import sharp from 'sharp';\n"
            "import { readFileSync } from 'node:fs';\n"
            "const cfg = JSON.parse(readFileSync(process.argv[2], 'utf8'));\n"
            "const jobs = [];\n"
            "for (const [key, file] of cfg.files) {\n"
            "  for (const size of [512, 256, 64, 32, 16]) {\n"
            "    jobs.push([key, size, `${cfg.out}/${key}-${size}.png`, file]);\n"
            "  }\n"
            "}\n"
            "for (const [key, size, out, file] of jobs) {\n"
            "  await sharp(file, { density: 420 }).resize(size, size).png().toFile(out);\n"
            "}\n"
            "console.log(`rasterised ${jobs.length} files`);\n"
        )
    result = subprocess.run(["node", script, cfg], cwd=ROOT, capture_output=True, text=True)
    os.remove(script)
    if result.returncode != 0:
        print(result.stdout, result.stderr, file=sys.stderr)
        sys.exit(result.returncode)
    return result.stdout.strip()


def contact(keys, out_name, size=256, cols=3):
    cfg = os.path.join(PREVIEW, "_contact.json")
    with open(cfg, "w", encoding="utf-8") as fh:
        json.dump({"keys": keys, "out": PREVIEW.replace(os.sep, "/"), "name": out_name,
                   "size": size, "cols": cols}, fh)
    script = os.path.join(PREVIEW, "_contact.mjs")
    with open(script, "w", encoding="utf-8") as fh:
        fh.write(
            "import sharp from 'sharp';\n"
            "import { readFileSync } from 'node:fs';\n"
            "const cfg = JSON.parse(readFileSync(process.argv[2], 'utf8'));\n"
            "const gap = 16;\n"
            "const rows = Math.ceil(cfg.keys.length / cfg.cols);\n"
            "const tiles = [];\n"
            "let i = 0;\n"
            "for (const key of cfg.keys) {\n"
            "  const buf = await sharp(`${cfg.out}/${key}-${cfg.size}.png`).png().toBuffer();\n"
            "  tiles.push({ input: buf, left: gap + (i % cfg.cols) * (cfg.size + gap),\n"
            "               top: gap + Math.floor(i / cfg.cols) * (cfg.size + gap) });\n"
            "  i++;\n"
            "}\n"
            "await sharp({ create: { width: cfg.cols * cfg.size + (cfg.cols + 1) * gap,\n"
            "                        height: rows * cfg.size + (rows + 1) * gap,\n"
            "                        channels: 4, background: '#0b100e' } })\n"
            "  .composite(tiles).png().toFile(`${cfg.out}/${cfg.name}`);\n"
            "console.log(`${cfg.name} written`);\n"
        )
    result = subprocess.run(["node", script, cfg], cwd=ROOT, capture_output=True, text=True)
    os.remove(script)
    if result.returncode != 0:
        print(result.stdout, result.stderr, file=sys.stderr)
        sys.exit(result.returncode)
    return result.stdout.strip()


def main():
    assets_only = "--assets-only" in sys.argv
    for d in (PREVIEW, MARKS):
        os.makedirs(d, exist_ok=True)

    files = []
    bodies = {}
    for key, (name, fn) in CONCEPTS.items():
        body = fn()
        bodies[key] = (name, body)
        write(os.path.join(MARKS, f"{key}.svg"), svg(body, size=512))
        files.append([key, os.path.join(MARKS, f"{key}.svg").replace(os.sep, "/")])

    plate_body = plate()
    write(os.path.join(MARKS, "F.svg"), svg(plate_body, size=512))
    files.append(["F", os.path.join(MARKS, "F.svg").replace(os.sep, "/")])

    # shipped: the tab icon is the plate; the header mark is the leaf + datum bar
    write(
        os.path.join(ROOT, "public", "favicon.svg"),
        svg(plate(radius="12"))
        .replace('viewBox="0 0 128 128"', 'viewBox="0 0 128 128"', 1)
        + "\n",
    )
    header = (
        f'---\n'
        f'// BrandMark — the leaf specimen and its drawn datum bar.\n'
        f'// Geometry is generated by scripts/mark.py; regenerate rather than hand-edit.\n'
        f'interface Props {{\n'
        f'  size?: number;\n'
        f'  class?: string;\n'
        f'}}\n\n'
        f'const {{ size = 26, class: className = \'\' }} = Astro.props;\n'
        f'const body = `{concept_datum()}`;\n'
        f'---\n\n'
        f'<svg\n'
        f'  xmlns="http://www.w3.org/2000/svg"\n'
        f'  viewBox="0 0 128 128"\n'
        f'  width={{size}}\n'
        f'  height={{size}}\n'
        f'  class={{className}}\n'
        f'  role="img"\n'
        f'  aria-label="Strain Origins"\n'
        f'  set:html={{body}}\n'
        f'  style="color: var(--accent-hybrid, #34d399)"\n'
        f'/>\n'
    )
    write(os.path.join(ROOT, "src", "components", "BrandMark.astro"), header)

    if assets_only:
        print("wrote assets")
        return
    print(raster(files, PREVIEW))
    print(contact(list(bodies) + ["F"], "contact-marks.png", 256, 3))
    print(contact(["F", "B"], "contact-favicon.png", 64, 2))


if __name__ == "__main__":
    main()
