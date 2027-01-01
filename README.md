# Strain Origins

Sourced cannabis lineage research. One static page per strain and per origin
file, built with Astro 7 and the Content Layer, shipped as plain HTML with a
handful of no-framework islands.

The editorial position is the product: parentage is graded, not asserted.
`documented` means a breeder published the cross; `reported` means databases
repeat it; `disputed` means two published accounts contradict each other. In the
graphs, reported and disputed edges are drawn dashed.

## Stack

- Astro 7 (`output: 'static'`), MDX for articles, JSON for structured strains
- No UI framework: the graph, map, terpene chart and filter run on ~40–80 lines
  of bundled DOM code each, and every one of them is fully rendered in the HTML
  before JS loads
- No CSS framework: one `src/styles/global.css` with tokens, scoped styles per
  component
- `@astrojs/sitemap`, a hand-written RSS route, JSON-LD (Article, FAQPage,
  BreadcrumbList, WebSite)

## Commands

```bash
npm install
npm run dev        # http://localhost:4321
npm run build      # -> dist/
npm run preview    # serve dist/ (check base-path behaviour here, not in dev)
python scripts/build-world-dots.py   # regenerate the map geometry (already committed)
node scripts/make-og.mjs             # regenerate public/og.png
```

## Structure

```
src/
  content.config.ts          # three collections: origins, strains, breeders
  content/
    origins/*.mdx            # long-form articles, frontmatter drives the page
    strains/*.json           # structured genetics, terpenes, seeds, sources
    breeders/*.json          # breeder profiles (optional reference from a strain)
  components/
    LineageTree.astro        # interactive SVG origin graph
    TerpeneChart.astro       # terpene profile bars, one profile per node
    RelatedSeeds.astro       # seed cards + affiliate-aware links
    PhotoCredit.astro        # "Photo by @handle · platform" badge
    OriginMap.astro          # dot-matrix world map with origin markers
    StrainAtlas.astro        # composes graph + map + chart into one island
    StrainExplorer.astro     # filterable strain grid (home + /strains/)
    StrainLink.astro         # base-aware internal link for MDX prose
  pages/
    index.astro              # featured origin files + strain explorer
    origins/[slug].astro     # one route per MDX file, embeds ancestry graphs
    origins/index.astro
    strains/[slug].astro     # one route per JSON file (the core template)
    strains/index.astro
    breeders/[slug].astro
    policy.astro             # photo, lineage-source and affiliate policy
    submit-photo.astro       # builds a submission email in the browser
    rss.xml.ts, 404.astro
  lib/                       # paths, lineage traversal, card mapping, types
  data/world-dots.ts         # generated map geometry
public/images/strains/       # permissioned WebP grower photos (see README there)
```

## How `strains/[slug].astro` works

`getStaticPaths()` reads every JSON entry, then for each strain walks its
`parents` references and packs **only that ancestor subgraph** into the page
props. A strain deep in a pedigree gets a bigger graph; a landrace gets a single
node. Nothing global is shipped to the browser.

Each page emits:

1. **Crawlable parent links** — real `<a href="/strains/…/">` elements, not JS.
2. **FAQPage + Article + BreadcrumbList JSON-LD** built from the entry's own
   data, so the answers cannot drift from the page.
3. **The atlas** — `StrainAtlas` receives `initialStrainId` and `subgraph`,
   renders the graph/map/chart server-side, and then only toggles classes.
4. **A provenance table** — `parentEvidence[]` records which source claims which
   parent, including claims that are not modelled as nodes (e.g. the Emerald
   Triangle account for OG Kush).

## Adding a strain

Create `src/content/strains/<slug>.json`. The slug *is* the URL and the entry
id, so the filename is the route.

```json
{
  "name": "Example",
  "aliases": [],
  "type": "hybrid",
  "era": "2010s",
  "breederName": "Breeder",
  "breeder": "breeder-slug",
  "originArticle": "article-slug",
  "originRegion": { "label": "Where", "country": "Country", "lat": 0, "lon": 0 },
  "summary": "Two or three sentences, hedged where the record is.",
  "lineageStatus": "documented",
  "parents": ["parent-slug-a", "parent-slug-b"],
  "parentEvidence": [{ "parent": "parent-slug-a", "claim": "…", "source": "…" }],
  "terpenes": [{ "name": "Myrcene", "pct": 0.6, "aromaNote": "earthy", "role": "dominant" }],
  "terpeneNote": "Representative profile…",
  "effects": [],
  "flavors": [],
  "thc": { "min": 18, "max": 24 },
  "floweringDays": { "min": 56, "max": 63 },
  "difficulty": "moderate",
  "photos": [],
  "relatedSeeds": [{ "name": "…", "breederName": "…", "cross": "…", "seedType": "Regular", "note": "…", "listingUrl": "https://…" }],
  "faq": [],
  "sources": [{ "title": "…", "url": "https://…", "publisher": "…" }]
}
```

References are plain ids (`"parents": ["og-kush"]`); `reference()` resolves them
and the build fails loudly on a typo. Parents that do not exist are dropped from
the graph rather than drawn as orphans.

## Adding an origin file

`src/content/origins/<slug>.mdx`. Frontmatter: `title`, `description`, `dek`,
`publishedAt`, `readingTimeMinutes`, `strains[]` (the graphs to embed), `sources[]`.
Use `<StrainLink id="og-kush" label="OG Kush" />` for internal strain links — it
applies the base path, which raw Markdown links do not.

## Photos

`photos[]` is empty by default, and the page renders an honest empty state. To
publish a photo, see `public/images/strains/README.md`: WebP, credit handle,
platform, permission record, `permissionOnFile: true`. There are no stock images
and no borrowed images anywhere in this repo.

## Seed links and affiliates

`relatedSeeds[]` takes `listingUrl` (always required) and an optional
`affiliateUrl`. Only the latter renders `rel="sponsored nofollow noopener"` plus
an "Affiliate" tag; the rest render as `rel="nofollow"` reference listings. The
disclosure line under the grid changes with the data — it is not a static claim.

## Deploy

Locally the site runs at `/`. For a GitHub Pages project site, set both values:

```bash
SITE_URL=https://florijan12.github.io BASE_PATH=/strain-origins npm run build
```

`.github/workflows/deploy.yml` already does this. Enable Pages first:

```bash
gh api --method POST repos/florijan12/strain-origins/pages -f build_type=workflow
```

Every internal link goes through `url()` in `src/lib/paths.ts`, so a move to a
custom domain is a one-line config change. Do not hand-write `href="/…"`.

## Before publishing

- `src/pages/submit-photo.astro` contains `CONTACT_EMAIL =
  'photos@strainorigins.example'`. Replace it; the page is `noindex` until it no
  longer ends in `.example`.
- `astro.config.mjs` defaults `site` to `http://localhost:4321`. Set `SITE_URL`
  for canonicals, OG URLs, the sitemap and the RSS feed.
- `scripts/make-og.mjs` writes `public/og.png`; regenerate it if the tagline
  changes.
