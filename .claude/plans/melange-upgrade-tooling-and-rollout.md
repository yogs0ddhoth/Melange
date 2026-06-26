# Plan — `/upgrade` automation + rollout of the absorption release to 5 projects

**Goal:** Complete the framework release for the merged plugin-absorption epic, build a
Melange `/upgrade` automation (the planned versioning tooling), and use it to roll the
universal-layer changes into 5 initialized projects (cobalt, diverge-converge, quickshift,
Radium, weirding).

---

## Context

The epic is merged to Melange `main`, but the release was never finalized: `TEMPLATE_VERSION`
is still `0.3.0`, `TEMPLATE.md`'s universal manifest omits every new universal file, the
CHANGELOG is `[Unreleased]`, and no release tag exists past `v0.1.0`. Seven downstream
projects exist; the user scoped the rollout to the 5 current-baseline ones. The versioning
memory ([[project-template-versioning]]) planned a `/upgrade` command "once 2–3 real projects
exist" — that threshold is now met, so the tool is built here rather than doing 5× manual toil.

**Pre-flight reality (verified) — the 5 targets are NOT uniformly ready:**

| Project | Remote | Branch | Uncommitted | Flag |
|---------|--------|--------|-------------|------|
| quickshift | yogs0ddhoth/quickshift | main | 0 | clean |
| cobalt | yogs0ddhoth/cobalt | main | 1 | dirty tree |
| weirding | yogs0ddhoth/weirding | docs/readme-api-refresh | 3 | feature branch + dirty |
| Radium | **yogs0ddhoth/Melange.git** | main | 0 | **remote misconfigured** |
| diverge-converge | **Devan-A/diverge-converge** | demo/one-off | 53 | **different owner + very dirty** |

These are handled by a per-project pre-flight gate (Phase 4), not assumed away.

---

## Design decision — how `/upgrade` compares files

The tool syncs by **direct content comparison (framework-current → project-current) using the
`TEMPLATE.md` manifest**, NOT git-tag diffing. Rationale: old version tags don't exist
(`0.2.0`/`0.3.0` were never tagged), and the universal layer is by definition "identical to
the framework after init," so the correct end-state for every universal file is simply "equal
to framework-current." This makes the tool **version-agnostic**: it brings a project's
universal files up to framework-current regardless of which baseline (0.2.0, 0.3.0, …) it
started from; the version number is recorded, not used as the sync key. (ADR candidate #1.)

---

## Protected / high-care files

CLAUDE.md Protected Files list is still `{{PLACEHOLDER}}` in the framework (no formal
Tier-1/2). High-care because injected every session / framework-critical: `TEMPLATE.md`,
`TEMPLATE_VERSION`, `AGENTS.md`, `README.md`, `ETHOS.md`. In **target projects**, every file
the tool overwrites is high-care by definition — the per-project git branch + diff review +
explicit confirmation (Phase 4) is the guard. ETHOS one-door-at-a-time governs every external
overwrite.

---

## Phases

### Phase 0 — Complete the framework release  *(prerequisite; framework repo)*
Branch `melange/release-0.4.0` off `main`.

- **Step 0.1 — Fix the `TEMPLATE.md` universal manifest.** Add, in the existing alphabetical
  block: `.claude/agents/skill-grader.md`; `.claude/commands/receiving-code-review.md`;
  `.claude/commands/skill-eval.md`; `.claude/skills/receiving-code-review/SKILL.md`;
  `.claude/skills/review/specialists/simplification.md`; `.claude/skills/skill-eval/SKILL.md`;
  `.claude/skills/skill-eval/references/ATTRIBUTION.md`;
  `.claude/skills/skill-eval/references/schemas.md`;
  `.claude/skills/skill-eval/scripts/aggregate_benchmark.py`;
  `.claude/skills/skill-eval/scripts/generate_review.py`;
  `.claude/skills/skill-eval/scripts/viewer.html`. (The Phase-1 `/upgrade` files are added to
  this list in Phase 1, not here.) Verify each path exists on disk before listing it.
  Consumes: none. Produces: the authoritative universal-file list the tool reads.
- **Step 0.2 — Bump `TEMPLATE_VERSION`** `0.3.0` → `0.4.0` (minor: new user-visible skills =
  feat). Single-line file.
- **Step 0.3 — CHANGELOG**: rename the `[Unreleased]` heading to `[0.4.0] — 2026-06-26`, add a
  fresh empty `[Unreleased]` above it.
- **Step 0.4 — Tag** `v0.4.0` on the release commit (annotated). Do NOT backfill `v0.2.0`/
  `v0.3.0` — the tool doesn't need them and inventing tags for untagged history is guesswork
  (note this explicitly in ADR #1).
- **Completion signal:** `TEMPLATE.md` lists every file under `.claude/skills/skill-eval/`,
  `receiving-code-review`, the specialist, the agent, and both commands; `TEMPLATE_VERSION`=
  `0.4.0`; CHANGELOG has a dated `[0.4.0]`; `git tag` shows `v0.4.0`. Cross-reference
  consistency check clean.
- **Estimate:** 1–1.5 h. Own PR.

### Phase 1 — Build the `/upgrade` tool  *(framework repo, same release branch or stacked)*

- **Step 1.1 — `.claude/skills/upgrade/scripts/upgrade_sync.py`** (Windows-clean, stdlib
  only — co-located under the skill, matching the skill-eval convention).
  Consumes: CLI args `--framework <root> --project <root> [--apply]`.
  Produces: a sync report (JSON + human summary). Behavior:
  1. Read `<framework>/TEMPLATE.md`. Select each fenced block **by its preceding heading**
     (`## Universal files` / `## Project files`), not by ordinal position. Per line in a
     block: take the **first whitespace-delimited token**; **skip** blank lines, any entry
     ending in `/` (directory entries like `docs/adr/`, `docs/security/`), and ignore any
     trailing annotation (e.g. `SETUP.md (deleted after init)` → `SETUP.md`).
  2. For each universal path: compare `<framework>/path` vs `<project>/path` byte-for-byte.
     Classify as `identical` | `changed` (exists, differs) | `added` (missing in project).
     (Byte comparison may over-report `changed` for CRLF/BOM-only differences on Windows
     checkouts; that is benign because `--apply` converges to framework bytes. Normalize
     newlines before comparing if Phase 2 shows noisy over-reporting on a real project.)
  3. For each project path: if it exists in both and differs, classify `manual-merge`
     (report only — never auto-applied). Missing project paths (e.g. `SETUP.md`) → skip.
  4. Without `--apply`: print the classification report and write `upgrade-report.json`.
     With `--apply`: copy every `changed`/`added` **universal** file framework→project
     (creating dirs). **Do NOT write any project-file path** — including `MEMORY.md` and
     `TEMPLATE_VERSION`. (The machine-readable version rides on `TEMPLATE_VERSION`, which is
     itself a universal file and is therefore copied automatically as a `changed` file; the
     human-readable `Framework version` line in `MEMORY.md` is handled in the Phase-4 manual
     -merge pass, keeping the structural guarantee "apply never writes a project file" pure.)
     Print what was applied.
  5. Exit non-zero if `<framework>/TEMPLATE.md` or either root is missing.
- **Step 1.2 — `.claude/skills/upgrade/SKILL.md`** (no frontmatter; Melange house style).
  Orchestration: locate framework root (default the Melange repo path; ask if ambiguous);
  run `upgrade_sync.py` report-only first; present applied/added/manual-merge/changed lists;
  require explicit confirmation before `--apply`; after apply, for each `manual-merge` project
  file show the framework-vs-project diff and guide a hand-merge; remind to commit on a branch.
  Hard rules: never run `--apply` before the report is shown and confirmed; never push (the
  human/PR step is separate); GitHub via `mcp__github__` only.
- **Step 1.3 — `.claude/commands/upgrade.md`** (`$ARGUMENTS` = optional project path / flags).
- **Step 1.4 — Register** (README-first): add `/upgrade` to `README.md` "Upgrading the
  framework" (point at the command as the automated path; keep the manual git-diff steps as
  fallback), to `CLAUDE.md` Utility Commands, to `AGENTS.md` Available Skills, and add all 3
  new files (`.claude/skills/upgrade/scripts/upgrade_sync.py`,
  `.claude/skills/upgrade/SKILL.md`, `.claude/commands/upgrade.md`) to `TEMPLATE.md`'s
  universal list. (Emergent property: because these 3 files are themselves universal, the
  tool self-propagates into every project it later upgrades.)
  Consumes: the report/apply contract from 1.1. Produces: the `/upgrade` entrypoint.
- **Completion signal:** `python scripts/upgrade_sync.py --framework . --project <tmp-copy>`
  prints a correct classification on a throwaway copy (Phase 2 proves it).
- **Estimate:** 3–4 h. Own PR (depends on Phase 0's TEMPLATE.md fix).

### Phase 2 — Eval-gate `/upgrade`  *(type (b) workflow — acceptance criterion, no faked delta)*
Per ADR 0008, a tooling/workflow skill is graded against a stated acceptance criterion, not a
planted-bug A/B.

- **Acceptance criterion (must all hold on a throwaway fixture):** make a temp copy of a real
  0.3.0 project (e.g. copy `quickshift` to scratch), then run the tool against framework-
  current and verify: (a) every new universal file is reported `added` and, after `--apply`,
  exists in the temp project byte-identical to the framework — the absorption set (skill-eval/*
  incl. scripts + references, receiving-code-review, simplification specialist, skill-grader,
  both commands) **and** the 3 `/upgrade` files added in Phase 1.4; (b) `AGENTS.md`/`review`
  SKILL etc. that changed are reported `changed` and updated; (c) `CLAUDE.md`, `README.md`,
  `.claude/settings.json`, **and `MEMORY.md`** are reported `manual-merge` and left UNTOUCHED
  by `--apply` (no project-file path is written); (d) the temp project's `TEMPLATE_VERSION`
  becomes `0.4.0` — via the universal-file copy, not a project-file write; (e) a second run
  reports all-identical, no changes (idempotent).
- **Dispatch** the run to an agent; capture the report; grade against (a)–(e). Record the
  acceptance result (not a delta) per the eval-evidence rule.
- **Completion signal:** all five criteria met on the throwaway copy; idempotent on re-run.
- **Estimate:** 1.5–2 h.

### Phase 3 — ADRs + release-doc sweep  *(framework repo)*
- **ADR `0013`** — `/upgrade` tool design: direct-content-comparison over git-tag-diff;
  version-agnostic sync to framework-current; no tag backfill; never auto-applies project
  files; never pushes.
- Update `docs/adr/melange/README.md` index; CHANGELOG `[0.4.0]` gains a `/upgrade` line.
- **Completion signal:** ADR indexed; consistency check clean.
- **Estimate:** 0.5–1 h. (Can fold into the Phase 1 PR.)

### Phase 4 — Roll out to the 5 projects  *(per-project; sequenced; gated)*
**Order: clean first.** `quickshift` (clean/main) → `cobalt` (commit/stash its 1 file first) →
`weirding` (feature branch + 3 dirty) → then the two flagged repos LAST, only after the user
rules on them.

Per-project sequence (each its own branch + PR; never silent):
1. **Pre-flight gate.** Confirm: working tree clean (or stash/commit the project's own
   uncommitted work first — ask), correct `origin` remote, on the intended base branch.
   **Abort and ask** if the remote is unexpected.
2. `git checkout -b melange/upgrade-v0.4.0` in the project.
3. Run `/upgrade` report-only; show applied/added/manual-merge lists; **explicit confirm**.
4. `--apply` (universal files + version records).
5. **Manual-merge pass:** for `CLAUDE.md`, `README.md`, `.claude/settings.json`, `MEMORY.md`,
   show framework-vs-project diffs and hand-merge only the framework-side improvements that
   are project-agnostic (e.g. settings `enabledMcpjsonServers` gaining `context7`); never
   clobber project-specific content. Dispatch the diff analysis to an agent.
6. Quality check per the project's own CLAUDE.md Commands table (build/test) to confirm the
   upgrade didn't break the project; if its commands are undefined, skip with a note.
7. Commit (conventional + co-author trailers), push, open PR via `mcp__github__`.
- **Special cases — do NOT auto-roll; surface to user first:**
  - **Radium**: `origin` = `Melange.git` (a pushed branch would land in the framework repo)
    **and** its `MEMORY.md` has no `Framework version` line (may not be a clean 0.3.0
    baseline despite the `TEMPLATE_VERSION` file). Two red flags — pause; the user must fix the
    remote and confirm the baseline, or exclude Radium, before any apply/push.
  - **diverge-converge**: owner `Devan-A` (not the user), 53 uncommitted files on
    `demo/one-off`. Not safe to branch/overwrite. Pause; the user decides (skip, or coordinate
    with the owner, or local-only).
- **Completion signal (per project):** PR open with universal files synced, version bumped,
  manual-merge handled, project build/test green (where defined).
- **Estimate:** 0.75–1 h each for the 3 clean-ish repos; the 2 flagged are user-gated.

---

## ADR Candidates
1. **`/upgrade` design** (Phase 1/3): direct-content-comparison vs git-tag-diff; version-
   agnostic sync; no tag backfill; project files never auto-applied; tool never pushes. →
   ADR 0013.
2. *(Minor, fold into #1)* No backfill of `v0.2.0`/`v0.3.0` tags — recorded so a future reader
   knows the gap is deliberate.

## Consistency self-review
`TEMPLATE.md` universal list is the single source the tool reads (Phase 1.1) and the thing
Phase 0.1 + 1.4 edit — same list, same paths, verified-on-disk in 0.1. `--apply` semantics are
stated once (1.1) and consumed identically by the skill (1.2) and the eval criteria (2). The
version string `0.4.0` appears in 0.2 (TEMPLATE_VERSION), 0.3 (CHANGELOG), 0.4 (tag), 2(d)
(project bump target) — consistent.

## Simplicity challenge
- **Considered: no tool, manual rollout per README.** Rejected — 5 projects × (overwrite N
  universal files + merge 4 project files) is exactly the error-prone toil the versioning
  memory said to automate once ≥2–3 projects exist; we now have 7.
- **Considered: a pure shell/git-tag-diff upgrade.** Rejected — the old tags don't exist;
  content-comparison is both simpler and more robust (version-agnostic).
- **Considered: tool auto-merges project files too.** Rejected — project files carry
  project-specific content; auto-merge would clobber it. Report-and-hand-merge is the only safe
  path (ETHOS, completeness over speed).
- **Kept minimal:** the tool is one stdlib script + a thin skill/command; no new deps, no
  network, no git operations inside the tool (git stays with the human/PR step).

## Sequencing
`0 (release)` → `1 (tool) [+3 ADR folded in]` → `2 (eval-gate)` → `4 (rollout: quickshift →
cobalt → weirding → [Radium, diverge-converge user-gated])`. Phase 0 must merge before Phase 4
(projects pull framework-current). Phases 0 and 1 can share a release branch or stack as two
PRs; recommend two PRs (release hygiene vs feature).

---
AWAITING HUMAN APPROVAL BEFORE PROCEEDING.
State: PROCEED, MODIFY [description], or REJECT.
