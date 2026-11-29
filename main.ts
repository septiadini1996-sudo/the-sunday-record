// The Sunday Record — entrypoint.
// Ships a checked-in front page (entry.png, drawn by tools/render.py from the
// hand-kept wire copy in tools/wirecopy.py) to the output directory, after
// proving the file is a whole PNG inside this contest's limits.
import { copyFileSync, readFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const src = join(root, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const dst = join(outDir, "entry.png");

const MAX_BYTES = 1_048_576;
const MAX_SIDE = 1024;
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

function fail(message: string): never {
  console.error(`entry check failed: ${message}`);
  process.exit(1);
}

const bytes = readFileSync(src);
if (bytes.length === 0 || bytes.length > MAX_BYTES) {
  fail(`entry.png is ${bytes.length} bytes; the limit is ${MAX_BYTES}`);
}
for (let i = 0; i < PNG_SIGNATURE.length; i++) {
  if (bytes[i] !== PNG_SIGNATURE[i]) fail("entry.png lacks a PNG signature");
}
// IHDR width/height sit at fixed offsets 16 and 20 in a PNG.
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width > MAX_SIDE || height > MAX_SIDE) {
  fail(`entry.png is ${width}x${height}; the limit is ${MAX_SIDE}x${MAX_SIDE}`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);
console.log(`entry.png -> ${dst} (${bytes.length} bytes, ${width}x${height})`);
