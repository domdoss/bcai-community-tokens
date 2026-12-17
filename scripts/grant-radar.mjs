#!/usr/bin/env node
// Grant Radar generator — task wtask-1797504222836-h5lidlif
// Crawls funding windows from the repo's sourced scan (submissions/CT-06/rows.json),
// matches them against the BC org roster (submissions/DATA-03/rows.json), scores fit,
// and writes data/grant-radar.csv with columns:
//   org,grant,window_close,fit_notes,priority  — sorted by window close date.

import { readFile, writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

async function readJson(rel) {
  return JSON.parse(await readFile(path.join(root, rel), 'utf8'));
}

function csvField(v) {
  const s = String(v ?? '');
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

// Sort key: real ISO dates first (ascending), then "rolling", then unknown last.
function closeKey(deadline) {
  if (/^\d{4}-\d{2}-\d{2}$/.test(deadline)) return [0, deadline];
  if (deadline === 'rolling') return [1, ''];
  return [2, ''];
}

// Heuristic fit score between a grant and an org roster entry.
function scoreFit(grant, org) {
  const text = `${grant.program} ${grant.fit} ${grant.funder}`.toLowerCase();
  let score = 0;
  if (/charity status is not required|not-for-profit|nonprofit|not a registered charity/i.test(text)) score += 2;
  if (org.type === 'nonprofit' || org.type === 'community') score += 1;
  if (/arts|culture|multicultural/.test(text) && /arts|culture|community/.test(org.sector + ' ' + org.name)) score += 1;
  if (/ai|artificial intelligence|technology/.test(text) && /software|tech|ai/.test(org.sector)) score += 2;
  return score;
}

function priorityLabel(score) {
  if (score >= 4) return 'high';
  if (score >= 2) return 'medium';
  return 'low';
}

const grants = await readJson('submissions/CT-06/rows.json');
const roster = await readJson('submissions/DATA-03/rows.json');

// Match each grant to its best-fit org from the roster.
const rows = [];
for (const grant of grants) {
  let best = null;
  let bestScore = -1;
  for (const org of roster) {
    const s = scoreFit(grant, org);
    if (s > bestScore) { bestScore = s; best = org; }
  }
  rows.push({
    org: best ? best.name : 'BC + AI (unassigned)',
    grant: `${grant.program} (${grant.funder})`,
    window_close: grant.deadline || 'unknown',
    fit_notes: grant.fit,
    priority: priorityLabel(bestScore),
    _key: closeKey(grant.deadline || 'unknown'),
  });
}

rows.sort((a, b) => (a._key[0] - b._key[0]) || a._key[1].localeCompare(b._key[1]));
for (const r of rows) delete r._key;

const header = ['org', 'grant', 'window_close', 'fit_notes', 'priority'];
const lines = [header.join(',')];
for (const r of rows) lines.push(header.map((h) => csvField(r[h])).join(','));

await mkdir(path.join(root, 'data'), { recursive: true });
const out = path.join(root, 'data', 'grant-radar.csv');
await writeFile(out, lines.join('\n') + '\n', 'utf8');
console.log(`Wrote ${rows.length} radar rows to data/grant-radar.csv`);