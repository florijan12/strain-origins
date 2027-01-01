# The mark

**Chosen: L1 — "Datum lens".** A traced cannabis leaf held under a magnifier with a
walnut handle and a brass ferrule at the joint, inside a survey ring.

## What ships where

| surface | file | how the mark is dressed |
|---|---|---|
| header (every page) | `src/components/BrandMark.astro` | lens on transparent: jade leaf, jade rings, walnut handle, brass ferrule |
| tab icon | `public/favicon.svg` | same lens on a jade plate, mark knocked out in `#08110c`, walnut handle and ferrule kept |
| legacy browsers | `public/favicon.ico` | the plate rasterised at 16/32/48 px, assembled as PNG entries |
| social card | `public/og.png` | `scripts/make-og.mjs` inlines `design/marks/lens/lens-header.svg` |
| origin files | `design/marks/A.svg` | the section framing (leaf outline over strata) — illustration, not the identity |

`public/favicon.svg`, `public/favicon.ico` and `src/components/BrandMark.astro` are
**generated** by `scripts/mark.py`; `scripts/make-og.mjs` reads the generated SVG
rather than redrawing the glyph. Edit the generator, never the assets.

## The leaf is a trace, not a drawing

The silhouette comes from `design/reference/potleaf.jpg` (Wikimedia Commons, public
domain) via `scripts/trace_leaf.py`: threshold, largest connected component,
Moore-neighbour contour walk, Douglas-Peucker simplification, fit to the 128 box.

- `fine` — 365 points, IoU 0.959 against the source mask, used for large renders
- `mark` — 180 points, IoU 0.945, the one inlined in every page (3.1 KB)

An earlier hand-drawn version (seven leaflets from a single attachment point, teeth
pointing outward) read as a maple leaf. Do not go back to hand-tuned leaflet
coordinates: if the silhouette needs to change, change the reference or the
simplify tolerance and re-trace.

## Exploration

`design/lens-variants.html` holds the twelve lens framings that were compared
(handle woods, ferrule, graduated rim ticks, app-plate knockouts); `design/marks/`
holds one SVG per framing, `design/preview/` the rasters used to judge them.
L2 (rim ticks), L8 (quiet ring) and L11 (one-colour) are kept as alternatives for
print or a future refresh.
