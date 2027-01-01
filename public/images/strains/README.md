# Grower photos

Only images with a recorded permission belong in this directory. The strain page
renders a photo grid from `photos[]` in `src/content/strains/<slug>.json`; an
empty array is the correct, honest default and renders the "no permissioned
photos yet" state instead of stock imagery.

## Naming

```
<strain-slug>--<grower-handle>--<yyyymmdd>.webp      full frame, 1600x1200, quality 82
<strain-slug>--<grower-handle>--<yyyymmdd>-sm.webp   grid card, 800x600, quality 78
```

Example: `og-kush--nightsweat--20261004.webp`

## JSON entry

```json
{
  "src": "/images/strains/og-kush--nightsweat--20261004.webp",
  "alt": "OG Kush flower, day 56, grown by @nightsweat",
  "creditHandle": "nightsweat",
  "creditUrl": "https://overgrow.com/u/nightsweat",
  "creditRole": "grower",
  "sourcePlatform": "Overgrow",
  "sourceUrl": "https://overgrow.com/t/og-kush-run/123456",
  "license": "Permission granted 2026-10-04, credited editorial use",
  "permissionOnFile": true
}
```

`permissionOnFile: true` renders "Signature on file" on the PhotoCredit badge.
Setting it to false while publishing the image is a policy violation, not a
convenience.

## Converting

```bash
npx sharp-cli --input raw.jpg --output public/images/strains/og-kush--nightsweat--20261004.webp   resize 1600 1200 --format webp --quality 82
```

Strip EXIF (sharp does this by default on re-encode). Never publish location
metadata a grower did not intend to share.
