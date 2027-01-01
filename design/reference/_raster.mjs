import sharp from 'sharp';
import { writeFileSync } from 'node:fs';
const [input, out, metaOut, width] = process.argv.slice(2);
const img = sharp(input).resize({ width: Number(width), fit: 'inside' });
const { data, info } = await img.greyscale().raw().toBuffer({ resolveWithObject: true });
writeFileSync(out, data);
writeFileSync(metaOut, JSON.stringify({ width: info.width, height: info.height }));
console.log(`${info.width}x${info.height}`);
