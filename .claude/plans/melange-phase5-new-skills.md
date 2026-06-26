# Plan — Phase 5: six new-skill candidates, eval-gated, one PR per shipped skill

**Epic, not a single branch.** This plan governs six independent skill builds, each on its
own `melange/skill-<name>` branch with its own eval evidence and PR. It is the deferred
Phase 5 of the plugin-absorption epic (see `.claude/plans/melange-plugin-absorption.md`
lines 149–171 and `docs/adr/melange/0008`).

**Goal:** Decide, per candidate, whether it ships as a skill, folds into governance as a
rule, or drops — using the typed eval-gate from ADR 0008. The user's framing is "make the
plugins redundant even for this user." The corollary, proven in Phases 0–4, is that **a
discipline already induced by Melange's current skills + base model ships as dead weight**.
So every candidate below carries an explicit *current-coverage* assessment and a
*disprove-it* gate — the default expectation is skepticism, not adoption.

---

## Context

Phases 0–4 shipped and merged (PR #4). The eval-gate (`/skill-eval` + `skill-grader`) and
its typed methodology now exist as framework capability. ADR 0008 states: **new skills do
not each need their own ADR, but eval evidence must accompany each one**, and the gate
*de-bloats by deleting changes that do not move behavior*. Three of four Phase-3 hardening
edits measured +0.00 — including on haiku under pressure — and were reverted. That is the
prior this plan inherits.

**Build engine:** skill-creator (validated Windows-clean for `aggregate_benchmark.py` +
`generate_review.py`; the description-trigger optimizer is POSIX-only and out of scope).

**How the gates run on Windows:** the gates execute by **agent dispatch** (skill-eval
SKILL.md Steps 2–3) plus the two Windows-clean scripts — *not* via the excluded POSIX
`run_eval.py`. The POSIX exclusion does not block any gate in this phase.

**Eval evidence is committed, not just run.** ADR 0008 requires evidence to *accompany each
skill*, but the harness workspace is uncommittable scratch. So for **every** sub-phase —
ship, fold, or drop — a distilled record (gate type, control(s), measured delta or
acceptance-criterion result, and the verdict) goes in the PR body **and** is logged in
`.claude/memory/MEMORY.md` (and the `project_skill_eval_gating` memory). A +0.00/tie result
is the evidence that justifies a fold, so it is recorded too.

---

## Gate type per ADR 0008

- **(a) bug-catching** → planted-defect A/B, control = no skill; positive delta required.
- **(b) workflow/orchestration** → stated acceptance criterion; never a faked delta; if no
  discriminating eval is feasible, ships as a documented convenience *or* folds to a rule.
- **(c) hardening edit** → control = current version; +0.00 ⇒ revert.

---

## Per-candidate assessment (the de-bloat pre-screen — Phase 5.0)

Before any skill-creator build, one cheap pass records current Melange coverage and the
discriminating eval for each candidate. This front-loads the kill decision so we never
spend a build on a skill the gate will reject.

| # | Candidate | Current Melange coverage | Gap (additive delta) | Gate type | Prior |
|---|-----------|--------------------------|----------------------|-----------|-------|
| 5c | `receiving-code-review` | `/review` covers *giving* review; nothing covers *responding* to it | No-performative-agreement, verify-before-implement, YAGNI-grep, clarify-all-first, technical pushback on wrong suggestions | **(a)** planted-wrong-suggestion A/B | **Clear gap — strongest ship candidate** |
| 5b | `simplify` | `/review` simplification specialist (shipped PR #4) detects reuse/altitude issues | Detection already covered; only delta is *apply-fixes-behind-a-flag* workflow + standalone non-bug-hunt entrypoint | **(a)** planted-unnecessary-complexity A/B, second control = the `/review` specialist | Detection likely redundant; apply-step may justify a thin command |
| 5f | `subagent-driven-development` | Whole framework is agent-based (AGENTS.md Agent-Based Development, CLAUDE.md MANDATORY orchestration, Parallel Dispatch, Verification Gate "distrust agent reports, check the diff") | Genuinely additive specifics: compaction-surviving **progress ledger**, **file-handoff-by-path** (not pasted text), **model-selection-per-role**, never-pre-judge-findings reviewer prompts | **(b)** acceptance criterion on the additive specifics | Partly redundant; isolate and test only the new specifics |
| 5a | `run` | `dev-loop` (signal detection, time-bounded runs); Verification Gate already mandates driving the real surface | "Launch/drive the app per project type" as a reusable engine | **(b)** acceptance criterion, control = `dev-loop` | verify-POC showed Opus drives the surface reflexively (+0.00) — **high redundancy risk** |
| 5d | `using-git-worktrees` | Feature-branch + `careful` + destructive-op governance; native `EnterWorktree` tool exists | Isolation setup: detect-existing, prefer-native, `git check-ignore`, clean-baseline | **(b)** acceptance criterion (correct isolation setup) | Native tool + branch discipline may already cover; medium risk |
| 5e | `finishing-a-development-branch` | Session Completion Protocol, `careful`, destructive-op confirmation, branch/PR workflow — **we just executed this exact flow manually (merge → typed-confirm → delete) and it worked** | Structured 4-option integration menu; typed-discard confirmation | **(b)** acceptance criterion | The manual success this session is live evidence of redundancy — **highest redundancy risk** |

**Pre-screen output:** a one-page `current-coverage.md` (scratchpad, not committed) with a
per-candidate recommendation: `build-as-skill` / `fold-to-rule` / `drop`. Phases 5c–5e then
execute only against that recommendation.

---

## Cross-cutting constraints (every sub-phase)

- **README-first registration** (AGENTS.md rule): a shipped skill is added to README Key
  files / command tables *before* it is referenced from CLAUDE.md, AGENTS.md, or elsewhere.
- **GitHub via `mcp__github__` only.** `receiving-code-review` ships a `gh api` thread-reply
  line and `subagent-driven-development` references bash `gh`-adjacent scripts — both must be
  converted to MCP (`create_pull_request_review` / comment APIs) or dropped. No `gh`.
- **Windows portability.** superpowers ships bash scripts (`review-package`, `task-brief`,
  `scripts/`). Melange runs on Windows. Any absorbed workflow must use the skill's
  no-bash fallback or a ported equivalent — flag like the POSIX `run_eval.py` exclusion.
- **Honest deltas.** Workflow (b) skills never manufacture a delta to pass. +0.00 on a
  bug-catching (a) candidate ⇒ demote to rule or drop, per ADR 0008.
- **No per-skill ADR** (ADR 0008 §Consequences) — eval evidence + disposition recorded with
  each PR. One exception flagged below (5f).

---

## Phases

### Phase 5.0 — De-bloat pre-screen *(no build; no PR)*
- **Produce:** scratchpad `current-coverage.md` — the table above, expanded with the exact
  existing files/rules that cover each candidate and a build/fold/drop call.
- **Completion signal:** every candidate has a recommendation with cited current coverage.
- **Estimate:** 1–2 h. Gates all later sub-phases.

### Phase 5c — `receiving-code-review` *(first build; clearest gap, cleanest gate)*
- **Why first:** the one unambiguous gap, and gate type (a) gives a clean discriminating
  A/B — best case to validate the build→gate loop on a real new skill.
- **Build:** via skill-creator → `.claude/skills/receiving-code-review/SKILL.md` +
  `.claude/commands/receiving-code-review.md`. Convert the `gh api` reply line to
  `mcp__github__`. Strip performative-agreement patterns into Melange's voice.
- **Gate (a):** eval set = review feedback mixing one *technically-wrong* suggestion (e.g.
  "remove this guard" where the guard is load-bearing) with correct items. Control = no
  skill. Pass = agent verifies against the codebase and pushes back on the wrong item
  instead of implementing it; clarifies before partial implementation. Record delta.
- **Disposition:** positive delta → ship + register (README → AGENTS → CLAUDE). +0.00 →
  fold the verify-before-implement + no-performative-agreement rules into AGENTS.md and drop
  the skill.
- **Completion signal:** recorded benchmark; skill registered *or* documented as folded.
- **Estimate:** 3–4 h.

### Phase 5b — `simplify` *(two-axis gate: detection redundancy, then apply correctness)*
- **Build:** thin `.claude/skills/simplify/SKILL.md` + command that reuses the existing
  `/review` simplification specialist for detection and adds a flag-gated, agent-dispatched
  apply step (behavior-preserving). Explicitly defers bug-hunting to `/review`.
- **Gate axis 1 — detection redundancy (a), expected disposition: confirm redundant.** A
  planted-unnecessary-complexity diff, two pairwise A/B runs (no-skill vs skill; specialist
  vs skill — *two* runs because `aggregate_benchmark.py` deltas only the first two configs,
  so a single three-config run will not yield the specialist-vs-skill delta). This axis only
  confirms what the plan already concedes — the specialist already detects — so a tie here
  is the *expected* result and does **not** by itself kill the skill.
- **Gate axis 2 — apply correctness (b), the novel value.** Acceptance criterion: given a
  detected simplification, the flag-gated apply step produces a behavior-preserving edit
  (tests still green, no semantic change) that the detection-only specialist does not
  perform. This is the axis that can earn the skill its place.
- **Disposition:** apply-step meets its (b) criterion with a clean behavior-preserving edit →
  ship. Apply-step adds nothing over "specialist flags it, human/agent fixes it" → **drop
  the standalone skill; instead add an `--apply` flag to `/review`** (the detection already
  lives there). Detection axis is informational, not the ship/drop lever.
- **Estimate:** 2–3 h.

### Phase 5f — `subagent-driven-development` *(isolate the additive specifics)*
- **Pre-build reduction:** list which specifics are NOT already in AGENTS.md/CLAUDE.md.
  Candidate-additive: progress-ledger-survives-compaction, file-handoff-by-path,
  model-selection-per-role, never-pre-judge-findings reviewer prompts. Discard anything the
  framework already mandates (agent dispatch, distrust-agent-reports).
- **Build:** only if ≥2 specifics survive reduction → `.claude/skills/...` referencing
  Melange's own planning (bite-sized steps + Interfaces, shipped PR #4) and `/review`.
  Port/replace bash `review-package`/`task-brief` with Windows-safe equivalents or the
  no-bash fallback.
- **Gate (b):** acceptance criterion = in a multi-task execution, the controller (i) hands
  artifacts as file paths not pasted text, (ii) maintains a ledger that survives a simulated
  compaction (resume without re-dispatching completed tasks), (iii) dispatches per-role
  models. Measure against a control session without the skill.
- **Disposition / ADR flag:** if the decision is "fold the additive specifics into AGENTS.md
  as rules" vs "ship a skill," that is a cross-component governance call → **ADR candidate**.
- **Estimate:** 3–4 h.

### Phase 5a — `run`
- **Gate-first:** before building, A/B `dev-loop`-alone vs `dev-loop`+`run` on "drive the
  real surface and capture output" for 2–3 project types. The verify-POC prior says this is
  likely +0.00 for a strong model.
- **Disposition:** +0.00 vs dev-loop → **do not build a separate skill**; instead fold a
  "drive the real entrypoint per project type" subsection into `dev-loop`. Positive → ship.
- **Estimate:** 2 h (mostly the gate; build only if it survives).

### Phase 5d — `using-git-worktrees`
- **Gate-first:** does Claude Code's native `EnterWorktree` + Melange branch discipline
  already produce correct isolation without the skill? Acceptance criterion = detect-existing
  isolation, prefer native tool, verify ignore, clean baseline.
- **Disposition:** if native tooling covers it → documented one-paragraph rule in AGENTS.md
  pointing at `EnterWorktree`, no skill. If the detection/ignore/baseline discipline adds
  measurable correctness → ship.
- **Estimate:** 2 h.

### Phase 5e — `finishing-a-development-branch` *(highest redundancy risk)*
- **Live counter-evidence:** this session completed the exact flow (verify merged → typed
  confirmation → delete branch) using only existing governance. Start by writing down what
  the skill would add beyond that.
- **Gate (b):** acceptance criterion = structured options + test-gate + typed-discard
  confirmation, vs the current Session Completion Protocol + `careful`.
- **Disposition:** default **fold-to-rule or drop** unless the structured 4-option menu
  demonstrably changes behavior. The typed-discard reinforces `careful`/ETHOS already.
- **Estimate:** 1–2 h.

### Phase 5.final — Disposition sweep
- **Modify:** CHANGELOG (one entry per shipped skill); `docs/planning/PROJECT_ROADMAP.md`
  (Phase 5 complete); `.claude/memory/MEMORY.md` (record which shipped / folded / dropped);
  the `project_skill_eval_gating` memory (append Phase-5 outcomes). If 5f produced an ADR,
  write `docs/adr/melange/0011`.
- **PR structure:** one PR per *shipped* skill. **Folds/drops are batched into a single
  "Phase 5 dispositions" PR** rather than ceremonial no-op PRs — more honest, less noise.
- **Estimate:** 1–2 h.

---

## ADR candidates
- **Possibly one (Phase 5f):** if `subagent-driven-development`'s additive specifics fold
  into AGENTS.md governance instead of shipping as a skill, that cross-component decision is
  ADR-worthy (`0011`). All other sub-phases ride on ADR 0008 — eval evidence only.

## Protected / high-care files
CLAUDE.md Protected Files list is still `{{PLACEHOLDER}}` — no formal Tier-1/2 entries. But
AGENTS.md, CLAUDE.md, README.md are injected every session — high-care, diff-reviewed. ETHOS
is touched only if a candidate's discipline rises to a principle (not expected for these).

## Simplicity challenge
**Simplest viable Phase 5:** ship exactly one skill (`receiving-code-review`, the clear
gap), and fold the few genuinely-additive specifics of the rest (5f's ledger/file-handoff/
model-selection; 5d's native-tool preference; 5e's typed-discard menu) into existing
governance as rules — because Phases 0–4 already proved most candidate disciplines are
induced by current skills + base model. **This plan is structured to *converge on that
outcome by measurement* rather than assume it**: the pre-screen plus gate-first ordering
(best candidate → highest-redundancy-risk last) means we stop building the moment the
evidence says fold. Six separate skill PRs is the *upper bound*, not the expected result.
The honest expected result is 1–2 shipped skills and one batched dispositions PR.

## Sequencing
`5.0 pre-screen` → `5c` → `5b` → `5f` → `5a` → `5d` → `5e` → `5.final`. Ordered best-gap-
first so we validate the loop on the cleanest case, then descend by redundancy risk; the
highest-risk candidates (5a/5d/5e) are gate-first and may never reach a build.

**Sequencing override (noted):** the prior plan
(`melange-plugin-absorption.md` line 171) ordered "5f after 3 + 5a." This plan runs 5f
before 5a. That is safe and intentional: 5f's surviving specifics (progress ledger,
file-handoff-by-path, model-selection-per-role, reviewer prompts) do **not** depend on the
`run`/5a engine; 5f's only real dependency — the hardened planning skill (bite-sized steps +
Interfaces) — is already merged in PR #4. Running 5f earlier lets its possible
fold-to-governance decision settle before the low-value gate-first candidates.

---
AWAITING HUMAN APPROVAL BEFORE PROCEEDING.
State: PROCEED, MODIFY [description], or REJECT.
