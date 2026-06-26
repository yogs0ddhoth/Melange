# Plan — Absorb plugin capabilities into the Melange framework

**Branch (recommended for implementation):** `melange/plugin-absorption`
(the current `melange/poc-verify-skill` branch carries only the POC artifacts; see Phase 2
for their disposition.)

**Goal:** Fold the genuinely-additive capabilities of the `superpowers`, `code-review`, and
`skill-creator` plugins into the Melange framework, and wire in `context7` as an MCP server,
so a user running Melange no longer needs those plugins (`context7` stays as the one external
dependency, an MCP server). Authoring is done **through** skill-creator and **eval-gated**:
no new standalone skill ships unless an A/B (with-skill vs. baseline) benchmark shows a
positive pass-rate delta. Non-discriminating candidates are demoted to orchestrator rules.

---

## Governing constraints (carried into every phase)

- **README-first registration** (AGENTS.md rule): a new skill/agent/governing doc is added to
  `README.md`'s Key-files/command tables *before* it is referenced from CLAUDE.md, AGENTS.md,
  or any skill.
- **GitHub via `mcp__github__` only** — never `gh` CLI. Both plugins lean on `gh`; absorb the
  technique, keep MCP (`create_pull_request_review` supports inline path+line comments).
- **Verification is additive to the test gate**, never a replacement — reconcile with ETHOS
  "Honest builds," do not contradict it.
- **`--fix`/auto-apply** capabilities are flag-gated, agent-dispatched, and behavior-preserving.
- **Out of scope:** `ultra` cloud review, skill-creator packaging (`package_skill.py`), and the
  POSIX-only description-trigger optimizer (`run_eval.py`/`run_loop.py`).
- **"Build"/completion for a markdown-only framework** = (a) cross-reference consistency across
  README/CLAUDE/AGENTS (the `configure` consistency gate), plus (b) for each new skill, a
  recorded eval-gate benchmark *per the methodology below*.

## Eval-gate methodology (refined per planner review)

The POC's planted-bug A/B measures **bug-catching outcomes**. It is a valid acceptance test
only for skills whose value *is* catching defects. The gate is therefore typed per skill:

- **Bug-catching skills** (e.g. a future verify-style skill): planted-bug A/B, control = no
  skill. Positive pass-rate delta required; ~+0.00 → demote to rule or drop.
- **Workflow / orchestration skills** (`run`, `using-git-worktrees`,
  `finishing-a-development-branch`, `receiving-code-review`, `subagent-driven-development`):
  the planted-bug benchmark does **not** measure what they do — do **not** apply it. Each gets
  a skill-specific acceptance criterion stated up front (e.g. for `run`: did the agent launch
  and drive the real surface; for worktrees: was an isolated workspace correctly created and
  cleaned). If no discriminating eval is feasible, the skill is accepted as a **documented
  workflow convenience without an A/B** — never faked to manufacture a delta (ETHOS: honest
  builds).
- **Hardening edits to existing skills** (Phases 3–4): control = **current skill version**,
  treatment = **hardened version** (not no-skill). A ~+0.00 result means "no measurable change"
  → **default to reverting the edit** unless an independent correctness/consistency reason
  justifies keeping it. ("Demote" is meaningless for an in-place edit.)
- **Exempt from any gate** (state explicitly so future readers don't flag them): `skill-eval`
  itself (chicken-and-egg — it is the gate), and Phase 4 `review` (its multi-specialist output
  is not A/B-able on the planted-bug harness; validated instead by running it against a known
  diff and confirming effort-levels + MCP-only inline comments behave).

Each skill records, alongside its benchmark, *which gate type applied and the acceptance
criterion used.* These per-skill decisions are captured in ADR #2.

## Protected / high-care files

The CLAUDE.md Protected Files list is still `{{PLACEHOLDER}}` (template not initialized), so no
formal Tier-1/2 entries apply. But these governance files are framework-critical and changed
here — treat as high-care, diff-reviewed:
- `ETHOS.md` — **[UNIVERSAL]**, "do not change without a strong reason." Phase 2 adds an
  additive tie-in only. **Requires explicit approval** (flagged below).
- `CLAUDE.md`, `AGENTS.md`, `README.md` — injected into every session; edited in Phases 0/2/4/5.

---

## Phases

### Phase 0 — context7 MCP integration  *(no eval-gate; config/docs)*
- **Modify:** `README.md` (Key files + MCP table — first), `CLAUDE.md` (MCP Servers table),
  `AGENTS.md` (Available MCP Servers table), `.claude/skills/research/SKILL.md`,
  `.claude/agents/researcher.md`.
- **Decision to settle:** whether context7 is documented as plugin-provided or added to
  `.mcp.json`. Default: document as available + state the **division of labor** — `context-creator`
  analyzes *existing/local* code; `context7` fetches *upstream library/framework docs*.
- **Completion signal:** all three MCP tables list context7; `research`/`researcher` name it as
  the go-to for live library docs; consistency gate clean.
- **Estimate:** 1–2 h. Independently shippable.

### Phase 1 — `skill-eval` capability + `configure` hardening  *(the gate engine — build early)*
Built first so subsequent phases are gated by Melange's *own* harness, not the plugin.
- **Create:** `.claude/skills/skill-eval/SKILL.md`; vendored `scripts/aggregate_benchmark.py`
  and `eval-viewer/generate_review.py` (confirmed Windows-clean in POC); `.claude/agents/grader.md`;
  `.claude/commands/skill-eval.md`.
- **Modify:** `.claude/skills/configure/SKILL.md` — absorb `quick_validate.py` frontmatter checks
  **adapted to Melange's no-frontmatter, command-invoked convention** (validate the SKILL.md +
  paired command + table registration instead of YAML frontmatter); add progressive-disclosure
  guidance and the `description = "Use when…" triggers, not a workflow summary` rule (noting it
  applies to description-triggered skills; Melange skills are command-invoked, so this is guidance
  for any future auto-triggered skills). Register skill-eval in README/CLAUDE/AGENTS.
- **License:** vendoring skill-creator scripts — check `LICENSE.txt`; attribute in the skill dir.
- **ADR candidate #3** — skill-eval harness as a framework capability.
- **Completion signal:** `/skill-eval` runs an A/B benchmark on a sample skill on Windows and
  emits `benchmark.json` + static viewer.
- **Estimate:** 4–6 h.

### Phase 2 — Governance: verification gate + skill-invocation discipline + resolve POC `verify`
**Framing (per planner):** AGENTS.md already says "Never claim DONE without reading actual
output" and ETHOS already encodes "evidence over assertion." Phase 2 **consolidates and sharpens**
those existing rules — it does NOT add a duplicative parallel section — to avoid bloating the
files injected into every session.
- **Modify:** `AGENTS.md` — sharpen the existing Completion Status Protocol with the *specific*
  additions that aren't already there: independently inspect the VCS diff rather than trust an
  agent's success report; runtime-observation as a named evidence class additive to tests. **This
  is where the demoted `verify` discipline lands** (POC +0.00 for Opus → rule, not skill). Add a
  **Parallel Dispatch** subsection.
- **Modify:** `CLAUDE.md` — Skill-Invocation Discipline (red-flags rationalization table + user >
  skill > system priority).
- **Modify (high-care):** `ETHOS.md` — one additive line tying runtime verification to "Honest
  builds" as a second evidence class. **Requires explicit approval**; recorded in ADR #1.
- **Resolve POC artifacts — conditional on base branch:** if implementation branches from `main`,
  the `verify` skill/command do not exist there → no deletion needed (just add the AGENTS.md rule).
  If it branches from `melange/poc-verify-skill`, delete `.claude/skills/verify/` and
  `.claude/commands/verify.md` — *destructive, requires explicit confirmation at execution* (ETHOS
  "one door at a time"). POC eval data stays in scratchpad, out of the repo. **Recommended base:
  branch `melange/plugin-absorption` from `main`** (clean), making this a no-op.
- **ADR candidates #1** (runtime verification as an evidence class additive to tests) and
  **#2** (absorbing external-plugin disciplines + the eval-gate policy itself).
- **Completion signal:** governance files consistent; verify rule present; no orphaned verify
  skill references.
- **Estimate:** 2–3 h.

### Phase 3 — Harden existing skills  *(content edits; eval-gate where a discriminating test exists)*
- **Modify:** `.claude/skills/testing/SKILL.md` (test-first Iron Law + RED→GREEN→REFACTOR +
  rationalization table); `debugging/SKILL.md` (3-failed-fixes architectural circuit-breaker +
  component-boundary instrumentation); `ideation/SKILL.md` (hard-gate before code, 2–3 approaches,
  spec self-review); `planning/SKILL.md` (bite-sized 2–5 min steps, no-placeholders rule, per-task
  Interfaces block). **Planning must land before Phase 5f.**
- **Eval-gate:** apply the gate to discipline additions where a discriminating eval is feasible
  (test-first is a good candidate; circuit-breaker harder). Record results; demote any +0.00.
- **Completion signal:** edits in place, consistency gate clean, eval results recorded.
- **Estimate:** 4–6 h.

### Phase 4 — `review` skill upgrade
- **Modify:** `.claude/skills/review/SKILL.md` + `.claude/commands/review.md`; **add**
  `.claude/skills/review/specialists/simplification.md` (reuse/altitude dimension).
- **Add:** effort levels `low|medium|high|max` (default medium); a confidence-scoring **verify
  pass** (0–100, drop <80, explicit false-positive classes, rank by severity); **fresh-context
  subagent reviewer** (crafted context, not session history); per-task review cadence;
  **`--comment` inline PR posting via `mcp__github__create_pull_request_review`** (full-SHA
  permalinks, SHA obtained via MCP, never `gh`).
- **Completion signal:** review documents effort levels + MCP-only inline comments; new specialist
  registered in the command's specialist list.
- **Estimate:** 3–4 h.

### Phase 5 — New skills — **its own epic; one scoped PR + eval record per skill** (per planner)
Six independent eval-gated skill builds is an epic, not a single phase. Land Phases 0–4 + 6 as the
"absorption core" first; treat each skill below as a separate scoped plan/PR carrying its own eval
evidence and its **gate type** (see Eval-gate methodology — bug-catching vs. workflow vs. exempt).
Each: draft via skill-creator → apply the *typed* gate → register in README/CLAUDE/AGENTS + add
command if it earns its place; if a bug-catching candidate scores ~+0.00, demote to a rule or drop;
workflow skills use their stated acceptance criterion (never a faked delta).
- **5a `run`** — launch/drive the app per project type (CLI/server/TUI/GUI/library); pairs with
  `dev-loop`. *(Engine for any future runtime-observation work.)*
- **5b `simplify`** — quality-only cleanup (reuse/simplification/efficiency/altitude), explicitly
  excludes bug-hunting (defers to `review`), applies fixes via dispatched agent behind a flag.
- **5c `receiving-code-review`** — no performative agreement, verify-against-codebase before
  implementing, YAGNI-grep, technical pushback, clarify-all-before-implementing-any.
- **5d `using-git-worktrees`** — isolated workspaces; prefer the native `EnterWorktree` tool;
  `git check-ignore` verification; clean-baseline check.
- **5e `finishing-a-development-branch`** — test-gated 4-option integration tree; typed-discard
  confirmation (reinforces `careful` + ETHOS "one door at a time").
- **5f `subagent-driven-development`** — fresh-implementer-per-task loop, file-handoff-by-path,
  compaction-surviving progress ledger, never-pre-judge-findings reviewer prompts. **Depends on
  Phase 3 planning changes** (bite-sized steps + Interfaces blocks).
- **Completion signal (per sub-phase):** recorded benchmark; skill registered *or* documented as
  demoted with the eval evidence.
- **Estimate:** 2–4 h each; 5a–5e are parallelizable across agents, 5f after 3 + 5a.

### Phase 6 — ADRs, consistency sweep, changelog & roadmap
- **Create:** `docs/adr/melange/0007…0009` (the three candidates); update both ADR index READMEs.
- **Modify:** `CHANGELOG.md` (user-facing entry); `docs/planning/PROJECT_ROADMAP.md`.
- **Completion signal:** every new skill appears in README Key files; all cross-refs resolve;
  ADRs indexed; consistency gate clean.
- **Estimate:** 2–3 h.

---

## ADR candidates
1. **Runtime verification as a distinct evidence class additive to tests** (Phase 2) — includes
   the ETHOS.md UNIVERSAL edit rationale (append-only record of a high-impact governance change).
2. **Absorbing external-plugin disciplines into Melange + the eval-gate policy** (Phase 2) —
   cross-component, hard to reverse, sets precedent. **Records the per-skill gate-type decisions
   and the existing-skill-hardening control design** (from the Eval-gate methodology section).
3. **Shipping a `skill-eval` harness as a framework capability** (Phase 1) — vendors third-party
   scripts; captures the LICENSE.txt/attribution outcome.
4. **Retaining context7 as the one external dependency while absorbing the three plugins** (Phase
   0) — CLAUDE.md treats adding external dependencies as ADR-worthy; records the
   context-creator (local/existing code) vs. context7 (upstream library docs) division of labor.
   May be folded into ADR #2 if kept brief.

## Simplicity challenge
**Simplest viable approach:** Phase 0 (context7) + Phase 2 (fold the few clearly-valuable
disciplines straight into governance as rules) — ship in a day, no new skills, no harness.

**Why more phases are justified:** the user's explicit goal is *full supersession* of three
plugins with an *eval-gated* method so dead-weight skills never ship. That requires (a) the
skill-eval harness to exist as the gate (Phase 1), and (b) each candidate discipline actually
built and measured (Phases 3–5). The eval-gate is itself the simplicity mechanism — it deletes
anything that doesn't earn its tokens (as the POC already did for `verify`). Phases are ordered
so the gate engine and the planning-skill dependency exist before the skills that need them, and
each phase is independently completable and consistency-checkable.

## Sequencing summary
`0 (context7)` → `1 (skill-eval gate engine)` → `2 (governance + verify resolution)` →
`3 (harden skills incl. planning)` → `4 (review)` → `5a–5e (parallel) , then 5f` → `6 (ADRs/sweep)`.
Phase 0 and Phase 1 are independent and could run in parallel.
