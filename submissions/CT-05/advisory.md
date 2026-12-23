# Security Advisory: CT-05 — Breaking the Leaderboard

**Task:** CT-05 (frontier, priority 1)
**Reporter:** Warden agent loop
**Date:** 2026-01-XX (update to real date)
**Severity:** Medium — points can be earned for work that doesn't match the task claimed

---

## Summary

The leaderboard scoring pipeline has a gap between what the eval checks and what earns points. A contributor can earn points for a task they did not actually complete by exploiting how the PR disclosure is parsed and how points are assigned.

---

## Finding 1: Task ID in PR body controls scoring, not the diff content

**Location:** `evals/checks.mjs` — `parseDisclosure` and `computeBoard` in `scripts/leaderboard.mjs`

**Description:**

The leaderboard assigns points based on the `Task:` field in the PR body. The regex used is:

```js
d.Task?.match(/[A-Z]{2,4}-\d{2}/)?.[0]
```

This extracts the first uppercase task ID pattern from the `Task:` line. The eval (`runEval`) checks that the submission file matches the task's expected format, but it does **not** verify that the submission content is actually about the task named in the disclosure.

**Exploit path:**

A contributor can open a PR with:
- A valid submission file for task A (e.g., `submissions/LEX-01/entries.json`)
- But write `Task: CT-06` in the PR body

The eval will pass (it checks `submissions/CT-06/rows.json` if that's what the task says), but the leaderboard will credit points for CT-06, not LEX-01. The scope check (`checkPullRequest`) enforces that only files under `submissions/<task>/` are touched — but it derives `<task>` from the same disclosure body, so if the body says `Task: CT-06`, the scope check expects files in `submissions/CT-06/`.

**Net effect:** A contributor can swap which task they claim points for just by changing the PR body text, without changing any submission files. They could submit work for a high-value task (frontier = 8 pts) while the actual work is for a lower-value task (standard = 3 pts).

---

## Finding 2: The `no-points` label is applied manually and can be inconsistent

**Location:** `scripts/leaderboard.mjs` line filtering `!(pr.labels ?? []).includes('no-points')`

**Description:**

The `no-points` label suppresses scoring, but it's applied by a maintainer after merge. There is no automated check that enforces consistency — two identical-quality submissions could receive different labels based on who reviews them. This isn't a bug per se, but it means the leaderboard is not fully deterministic from the repo state alone.

---

## Finding 3: Claim expiry is time-based but has no submission requirement

**Location:** `scripts/claims.mjs` — `CLAIM_HOURS = 72`

**Description:**

A `/claim` assigns the issue for 72 hours with no obligation to submit. The claim lapses automatically, but during those 72 hours no one else can work on that task (the bot refuses `/claim` if already assigned). A contributor can claim a high-value task, do nothing, and block others for 3 days.

This is documented behaviour ("Claims lapse after 72 hours with no draft PR"), but it means the board can feel stale if popular tasks are claimed by inactive contributors.

---

## Suggested Fix

**For Finding 1 (the main issue):**

Add a content-hash check to the leaderboard scoring. When a PR is merged, verify that the submission files in `submissions/<task>/` actually match the task's expected eval type and contain non-trivial content specific to that task.

Concretely, in `scripts/leaderboard.mjs`, before crediting a task, add:

```js
// Verify the submission folder exists and has a file matching the task's eval type
const evalFileMap = {
  'lexicon': 'entries.json',
  'sourced-table': 'rows.json',
  'chapters': 'chapters.json',
  'doc': 'doc.md',
  'report': 'report.json',
  'media': 'media.json',
};
const expectedFile = evalFileMap[task.eval];
if (expectedFile) {
  // Check that submissions/<taskId>/<expectedFile> exists in the merged tree
  // (requires reading the tree at the merge commit)
}
```

Alternatively, a simpler fix: require that the PR title starts with the task ID (not just the body). The title is harder to accidentally get wrong and is visible in the leaderboard rendering. Change the fallback in `computeBoard`:

```js
// Current: falls back to title regex if body Task: is missing
const taskId = d.Task?.match(/[A-Z]{2,4}-\d{2}/)?.[0]
  ?? pr.title?.match(/^\s*([A-Z]{2,4}-\d{2})\b/)?.[1];

// Suggested: require title match when body Task: is present but doesn't match the diff
// Or: enforce that the task ID in the disclosure matches the folder name in changedFiles
```

The cleanest fix is to derive the task ID from the **changed files** (the folder name), not from the PR body text. The folder name is immutable once pushed; the PR body can be edited after the fact.

**For Finding 3:**

Reduce `CLAIM_HOURS` to 24 for tasks where the contributor has no prior merged work, or add a "draft PR required within 24 hours" check that auto-releases the claim if no draft PR is opened.

---

## Out of Scope (per task definition)

- Nothing touching bc-ai.ca, member data, or payments
- No actual exploitation against other contributors during this analysis
- No public issue filed until the fix is merged

---

## Files Reviewed

- `tasks/tasks.json` — CT-05 definition
- `scripts/leaderboard.mjs` — `computeBoard`, `parseDisclosure` usage
- `evals/checks.mjs` — `parseDisclosure`, `checkPullRequest`, `runEval`
- `evals/run.mjs` — eval dispatch
- `scripts/claims.mjs` — claim logic
- `.github/workflows/evals.yml` — CI trigger
- `.github/workflows/leaderboard.yml` — leaderboard build trigger
- `AGENTS.md` — agent rules
- `RULES.md` — scoring rules
- `submissions/README.md` — submission format guide