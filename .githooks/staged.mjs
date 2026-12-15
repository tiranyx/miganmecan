// Reads the STAGED content of each added/changed/renamed file (the blob that will be committed),
// not the working copy, so a file edited after `git add` cannot slip past the checks.
// A blob that cannot be read stops the commit instead of being skipped.
import { execFileSync } from 'node:child_process';

export function stagedTextFiles() {
  const names = execFileSync('git', ['diff', '--cached', '--name-only', '--diff-filter=ACMRT', '-z'], { encoding: 'utf8' })
    .split('\0').filter(Boolean);
  const out = [];
  for (const path of names) {
    let buf;
    try {
      buf = execFileSync('git', ['show', ':' + path], { maxBuffer: 64 * 1024 * 1024 });
    } catch (e) {
      throw new Error(`cannot read staged blob for ${path}: ${e.message}`);
    }
    // Binary files (PDF/PNG streams) give random hits; secrets and names live in text.
    if (buf.includes(0)) continue;
    out.push({ path, text: buf.toString('utf8') });
  }
  return out;
}
