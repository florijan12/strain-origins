// Renders public/og.png (1200x630) from inline SVG. Run: node scripts/make-og.mjs
import sharp from 'sharp';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');

const svg = `
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <defs>
    <radialGradient id="glow" cx="50%" cy="0%" r="80%">
      <stop offset="0%" stop-color="#34d399" stop-opacity="0.22"/>
      <stop offset="70%" stop-color="#34d399" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="1200" height="630" fill="#070a0f"/>
  <rect width="1200" height="630" fill="url(#glow)"/>

  <g stroke="#24312b" stroke-width="1">
    <line x1="72" y1="96" x2="1128" y2="96"/>
    <line x1="72" y1="534" x2="1128" y2="534"/>
  </g>

  <g transform="translate(72, 56)" fill="none" stroke="#34d399" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
    <path d="M22 38V22"/>
    <path d="M22 22c-6.5-.7-10.8-4.7-11.9-11.2 6.5.6 10.6 4.4 11.9 11.2Z"/>
    <path d="M22 22c6.5-.7 10.8-4.7 11.9-11.2-6.5.6-10.6 4.4-11.9 11.2Z"/>
    <path d="M22 17c-1.2-4.7.2-9 4-12.4"/>
  </g>
  <text x="104" y="78" font-family="Georgia, 'Times New Roman', serif" font-size="30" fill="#ecf3ef">Strain<tspan fill="#34d399">Origins</tspan></text>

  <text x="72" y="248" font-family="Georgia, 'Times New Roman', serif" font-size="72" fill="#ecf3ef">Every strain is a</text>
  <text x="72" y="332" font-family="Georgia, 'Times New Roman', serif" font-size="72" font-style="italic" fill="#34d399">claim</text>
  <text x="330" y="332" font-family="Georgia, 'Times New Roman', serif" font-size="72" fill="#ecf3ef">about the past.</text>

  <text x="72" y="404" font-family="ui-monospace, 'Cascadia Mono', Consolas, monospace" font-size="21" fill="#98aba1">Genetic graphs · origin maps · cited provenance</text>

  <g font-family="ui-monospace, 'Cascadia Mono', Consolas, monospace" font-size="16" fill="#677a70">
    <text x="72" y="492">DOCUMENTED / REPORTED / DISPUTED — DRAWN DIFFERENTLY</text>
    <text x="1128" y="492" text-anchor="end">LINEAGE RESEARCH</text>
  </g>
</svg>`;

await sharp(Buffer.from(svg)).png({ compressionLevel: 9 }).toFile(join(root, 'public/og.png'));
console.log('wrote public/og.png');
