// main.ts — the entrypoint for this make.fun video-on-X bounty.
// It does one thing: copy POST.json from the repository into the output
// directory, where the gate reads it. The entry itself is the X post: a
// ten-second vertical video about the final nine seconds before a contest
// locks, posted natively from a public account with the bounty line and
// our play code in its text. Nothing this program writes is scored — the
// house reads the post's views and interactions from X itself.
//
// The POST.json shipped here still holds the placeholder address, so as it
// stands the gate refuses it (valid 0). It gets the real post address
// once the video is posted on X.
//
// Outside the grader's container, MAKEFUN_BOT_DIR and MAKEFUN_OUTPUT_DIR
// stand in for /bot and /output:
//   mkdir -p out
//   MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync as copy, mkdirSync as mkdir } from 'node:fs';
import { join as joinPath } from 'node:path';

const botDir = process.env['MAKEFUN_BOT_DIR'] ?? '/bot';
const outDir = process.env['MAKEFUN_OUTPUT_DIR'] ?? '/output';

mkdir(outDir, { recursive: true });
try {
  copy(joinPath(botDir, 'POST.json'), joinPath(outDir, 'POST.json'));
} catch (caught) {
  const err = caught as Error;
  console.error(`could not copy POST.json out of ${botDir}: ${err.message}`);
  process.exitCode = 1;
}
