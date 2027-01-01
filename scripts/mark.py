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
import re
import struct
import subprocess
import sys

ROOT = "C:/Users/User/strain-origins"
PREVIEW = os.path.join(ROOT, "design", "preview")
MARKS = os.path.join(ROOT, "design", "marks")
SHEET = os.path.join(ROOT, "design", "logo-concepts.html")

# ---------------------------------------------------------------- geometry
BG = "#0b100e"
INK = "#ecf3ef"
JADE = "#34d399"
JADE_SOFT = "#6ee7b7"
PLATE_DARK = "#08110c"
DARK_INK = "#08110c"
LINE = "#24312b"
LINE_STRONG = "#34473e"
SURFACE = "#121815"

# ---------------------------------------------------------------- leaf source
# The leaf is a trace of a real specimen, not a drawing: scripts/trace_leaf.py
# thresholds design/reference/potleaf.jpg (Wikimedia Commons, public domain),
# walks the outer contour and simplifies it. Two resolutions are kept — "fine"
# for large renders, "mark" for the inline header mark, where every point costs
# bytes on all 25 pages.
TRACE_FILE = os.path.join(ROOT, "design", "reference", "leaf-trace.json")
with open(TRACE_FILE, encoding="utf-8") as fh:
    TRACE = json.load(fh)


def leaf_path(kind="mark"):
    return TRACE["paths"][kind]


def leaf_points(kind="mark"):
    nums = [float(v) for v in re.findall(r"-?\d+\.?\d*", leaf_path(kind))]
    return list(zip(nums[0::2], nums[1::2]))


LEAF_EXTENT = {}


def leaf_extent(kind="mark"):
    """Measured bounding box of the traced leaf (used to centre it in a lens)."""
    if kind not in LEAF_EXTENT:
        pts = leaf_points(kind)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        LEAF_EXTENT[kind] = (min(xs), min(ys), max(xs), max(ys))
    return LEAF_EXTENT[kind]


def leaf_body(fill=None, stroke=None, stroke_width=2.6, kind="mark", **kwargs):
    """The whole leaf — leaflets, sinuses, serrations and petiole — as one path.

    `fill` renders the specimen as a solid mass, `stroke` as a line drawing.
    Extra keyword arguments are accepted and ignored so the framings below can
    keep their original call signatures.
    """
    style = ""
    if fill:
        style = f' fill="{fill}"'
    elif stroke:
        style = f' fill="none" stroke="{stroke}" stroke-width="{stroke_width}" stroke-linejoin="round"'
    return f'<path d="{leaf_path(kind)}"{style}/>'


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
        f'<g transform="scale(.74) translate(22 28)">{leaf_body(fill=SURFACE)}</g>'
        f'<g transform="scale(.74) translate(22 28)">'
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
        f'<g stroke="{LINE_STRONG}" stroke-width="1.3" fill="none" opacity=".8">{grid}</g>'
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
        body += (
            f'<path d="M28 120h72" stroke="{leaf_fill}" stroke-width="5" stroke-linecap="round"/>'
        )
    body += "</g>"
    return body



# ---------------------------------------------------------------- lens framing
WOOD = {
    "walnut": ("#7b4a24", "#4a2a11", "#5c3316"),
    "oak": ("#a1743d", "#6d4519", "#7d5628"),
    "ash": ("#c19a63", "#8a6636", "#9c7440"),
}
BRASS = "#c8a02e"
LENS_C = (56.0, 56.0)
LENS_R = 38.0


def _lens_ticks(count, r0, r1, colour=JADE_SOFT, width=1.6):
    out = []
    for i in range(count):
        a = math.radians(i * 360 / count - 90)
        out.append(
            f'<path d="M{LENS_C[0] + r0 * math.cos(a):.1f} {LENS_C[1] + r0 * math.sin(a):.1f}'
            f'L{LENS_C[0] + r1 * math.cos(a):.1f} {LENS_C[1] + r1 * math.sin(a):.1f}" '
            f'stroke="{colour}" stroke-width="{width}"/>'
        )
    return "".join(out)


def lens_body(*, angle=42, hlen=30, hw=14, wood="walnut", ferrule=True, grain=True, butt=False,
              ring=3.4, inner="dashed", rim_ticks=0, leaf="mass", leaf_scale=0.40,
              plate=None, ring_colour=JADE_SOFT, leaf_colour=JADE, handle_colour=None,
              knockout=True, r=LENS_R, grain_lines=None):
    """A magnifier holding the leaf. plate=... produces the app-icon knockout."""
    body_col, grain_col, butt_col = WOOD[wood]
    cx, cy = LENS_C
    parts = []
    plate_close = ""
    if plate:
        parts.append(f'<rect x="0" y="0" width="128" height="128" rx="28" fill="{plate}"/>')
        parts.append('<g transform="translate(64 64) scale(0.86) translate(-64 -64)">')
        plate_close = "</g>"
        ring_colour = leaf_colour = DARK_INK
        if knockout:
            handle_colour = DARK_INK
            grain = ferrule = butt = False
            inner = None

    colour = handle_colour or body_col
    x0 = r - 5
    handle = []
    if ferrule:
        handle.append(
            f'<rect x="{x0 - 2}" y="{-hw/2 - 1:.1f}" width="8" height="{hw + 2:.1f}" rx="3" fill="{BRASS}"/>'
        )
    handle.append(
        f'<rect x="{x0 + (2 if ferrule else 0)}" y="{-hw/2:.1f}" width="{hlen:.1f}" '
        f'height="{hw:.1f}" rx="{hw/2:.1f}" fill="{colour}"/>'
    )
    if butt:
        handle.append(
            f'<rect x="{x0 + hlen - 7:.1f}" y="{-hw/2:.1f}" width="9" height="{hw:.1f}" '
            f'rx="{hw/2:.1f}" fill="{butt_col}"/>'
        )
    if grain:
        for dy in grain_lines or (-3.2, 0.4, 3.6):
            handle.append(
                f'<path d="M{x0 + 6:.1f} {dy:.1f}h{hlen - 11:.1f}" stroke="{grain_col}" '
                f'stroke-width="1" stroke-linecap="round" opacity=".55"/>'
            )
    parts.append(f'<g transform="translate({cx} {cy}) rotate({angle})">{"".join(handle)}</g>')

    if inner == "dashed":
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r - 6:.1f}" fill="none" stroke="{ring_colour}" '
            f'stroke-width="1.3" stroke-dasharray="2.6 3.2" opacity=".55"/>'
        )
    elif inner == "solid":
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r - 6:.1f}" fill="none" stroke="{ring_colour}" '
            f'stroke-width="1.2" opacity=".45"/>'
        )
    if rim_ticks:
        parts.append(_lens_ticks(rim_ticks, r + 2.8, r + 5.0))
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ring_colour}" stroke-width="{ring}"/>')

    ex = leaf_extent()
    scale = leaf_scale
    tx = cx - ((ex[0] + ex[2]) / 2) * scale
    ty = cy - ((ex[1] + ex[3]) / 2) * scale
    leaf_svg = mark_leaf(scale, tx, ty, leaf, leaf_colour)
    parts.append(leaf_svg)
    return "".join(parts) + plate_close


def mark_leaf(scale, tx, ty, mode, colour):
    if mode == "outline":
        body = leaf_body(stroke=colour, stroke_width=2.4)
    else:
        body = leaf_body(fill=colour)
    return f'<g transform="translate({tx:.2f} {ty:.2f}) scale({scale})">{body}</g>'



def _png_sizes(svg_path, sizes, out_dir):
    """Render one SVG to PNGs at the given sizes and return {size: bytes}."""
    os.makedirs(out_dir, exist_ok=True)
    script = os.path.join(out_dir, "_sizes.mjs")
    with open(script, "w", encoding="utf-8") as fh:
        fh.write(
            "import sharp from 'sharp';\n"
            "import { writeFileSync } from 'node:fs';\n"
            "const [file, dir, sizes] = process.argv.slice(2);\n"
            "for (const size of sizes.split(',')) {\n"
            "  const buf = await sharp(file, { density: 512 }).resize(Number(size), Number(size)).png().toBuffer();\n"
            "  writeFileSync(`${dir}/${size}.png`, buf);\n"
            "}\n"
        )
    subprocess.run(
        ["node", script, svg_path.replace(os.sep, "/"), out_dir.replace(os.sep, "/"),
         ",".join(str(s) for s in sizes)],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    os.remove(script)
    return {size: open(os.path.join(out_dir, f"{size}.png"), "rb").read() for size in sizes}


def write_ico(svg_path, out_path, sizes=(16, 32, 48), work=None):
    """Assemble a multi-size .ico whose entries are PNG payloads (fine for every
    browser since IE11). Browsers request /favicon.ico whether or not the page
    links it, so leaving the framework default there ships someone else's logo."""
    work = work or os.path.join(ROOT, "design", "preview", "_ico")
    pngs = _png_sizes(svg_path, sizes, work)
    count = len(sizes)
    header = struct.pack("<HHH", 0, 1, count)
    offset = 6 + 16 * count
    entries, blobs = b"", b""
    for size in sizes:
        data = pngs[size]
        entries += struct.pack("<BBBBHHII", size if size < 256 else 0, size if size < 256 else 0,
                               0, 0, 1, 32, len(data), offset)
        blobs += data
        offset += len(data)
    with open(out_path, "wb") as fh:
        fh.write(header + entries + blobs)
    for size in sizes:
        os.remove(os.path.join(work, f"{size}.png"))
    os.rmdir(work)
    return len(header + entries + blobs)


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

    # shipped: a lens holding the leaf, wooden handle.
    #   tab icon  — jade plate, mark knocked out, walnut handle kept (reads at 16px)
    #   header    — the same lens on transparent, walnut handle + brass ferrule
    favicon = lens_body(angle=42, plate=JADE, knockout=False, grain=True, ferrule=True, leaf_scale=0.52)
    favicon_path = write(os.path.join(ROOT, "public", "favicon.svg"), svg(favicon) + "\n")
    ico_bytes = write_ico(favicon_path, os.path.join(ROOT, "public", "favicon.ico"), (16, 32, 48))
    print(f"favicon.svg + favicon.ico ({ico_bytes} bytes, 16/32/48)")
    for name, kwargs in (
        ("lens-plate", dict(angle=42, plate=JADE, knockout=False, grain=True, ferrule=True, leaf_scale=0.52)),
        ("lens-header", dict(angle=42, leaf_scale=0.52)),
        ("lens-quiet", dict(angle=45, ring=2.6, inner=None)),
        ("lens-ticks", dict(angle=42, rim_ticks=12, inner=None)),
        ("lens-knockout", dict(angle=42, plate=JADE)),
        ("lens-mono", dict(angle=42, ring_colour=JADE, leaf_colour=JADE, handle_colour=JADE,
                           grain=False, ferrule=False, inner=None)),
    ):
        write(os.path.join(MARKS, "lens", f"{name}.svg"), svg(lens_body(**kwargs), size=512))
    header = (
        f'---\n'
        f'// BrandMark — the leaf under a lens with a walnut handle and a brass ferrule.\n'
        f'// Geometry is generated by scripts/mark.py; regenerate rather than hand-edit.\n'
        f'interface Props {{\n'
        f'  size?: number;\n'
        f'  class?: string;\n'
        f'}}\n\n'
        f'const {{ size = 26, class: className = \'\' }} = Astro.props;\n'
        f'const body = `{lens_body(angle=42, leaf_scale=0.52)}`;\n'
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
