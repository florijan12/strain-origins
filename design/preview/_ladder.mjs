import sharp from 'sharp';
const P = process.argv[2];
const keys = ['L1','L2','L8','L9','L10','L11'];
const sizes = [64, 32, 16];
const box = 192, gap = 12;
const tiles = [];
let col = 0;
for (const key of keys) {
  for (const size of sizes) {
    const buf = await sharp(`${P}/${key}-${size}.png`).resize(box, box, { kernel: 'nearest' }).png().toBuffer();
    tiles.push({ input: buf, left: gap + col * (box + gap), top: gap + sizes.indexOf(size) * (box + gap) });
    col++;
  }
}
await sharp({ create: { width: col * (box + gap) + gap, height: 3 * (box + gap) + gap, channels: 4, background: '#0b100e' } })
  .composite(tiles).png().toFile(`${P}/lens-ladder.png`);
console.log('lens-ladder.png written (rows: 64px, 32px, 16px — pairs L1,L2,L8,L9,L10,L11)');
