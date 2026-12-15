// Blocks commits that mention confidential names. This repo is public (MIT): the word list
// is NOT stored here. Each maintainer keeps it in config/terlarang.local.txt (gitignored),
// one word or phrase per line; set TERLARANG_FILE to use another private path.
// Without a list the hook still passes, but prints a warning so a missing guard is visible.
import fs from 'node:fs';
import { stagedTextFiles } from './staged.mjs';

const sources = [process.env.TERLARANG_FILE, 'config/terlarang.local.txt'].filter(Boolean);
let words = [];
for (const src of sources) {
  try {
    words = fs.readFileSync(src, 'utf8').split('\n').map((s) => s.trim().toLowerCase()).filter((s) => s && !s.startsWith('#'));
    if (words.length) break;
  } catch {}
}
if (!words.length) {
  console.error('PERINGATAN: daftar kata terlarang kosong (config/terlarang.local.txt). Pagar nama rahasia TIDAK aktif.');
  process.exit(0);
}

const escape = (s) => s.replace(/[.*+?^${}()|[\]\\-]/g, '\\$&');
const patterns = words.map((word) => new RegExp('(^|[^a-z0-9])' + escape(word) + '($|[^a-z0-9])'));
let bad = 0;
for (const { path: f, text: t } of stagedTextFiles()) {
  t.toLowerCase().split('\n').forEach((line, i) => {
    if (patterns.some((re) => re.test(line))) { console.error('BOCOR? ' + f + ':' + (i + 1)); bad++; }
  });
}
if (bad) {
  console.error(bad + ' baris menyebut nama rahasia. Pindahkan ke workspace proyeknya, lalu commit lagi.');
  process.exit(1);
}
