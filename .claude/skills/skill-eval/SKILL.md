# Skill Eval Skill

Output-quality A/B evaluation harness for Melange skills. Eval-gate a skill before
shipping it — prove it actually changes agent behavior for the better, with evidence,
not assertion.

This harness is vendored from the `skill-creator` plugin's eval methodology so Melange
can gate its own skills without depending on that plugin. See
`references/ATTRIBUTION.md`.

## When to Invoke

- Before shipping a new skill — does it measurably improve agent output?
- After a hardening edit to an existing skill — did the edit help, or is it noise?
- When deciding whether a skill earns its place or should be demoted to a CLAUDE.md rule.
- Periodically, to detect skill regressions after framework upgrades.

## Core Principle

A skill that does not change measured behavior is not a skill — it is documentation that
costs context budget on every load. The gate is: **demonstrate a positive, repeatable
delta against the right control, or do not ship the skill.** Faking the delta defeats the
entire purpose; an honest `~+0.00` result is a valid, actionable finding (demote or drop).

## Gate Types — choose the right control before running anything

The control configuration is the single most important decision. The wrong control
produces a number that looks like a pass but proves nothing. Classify the skill first.

### (a) BUG-CATCHING skills

Skills whose job is to make the agent catch a defect (review, security, debugging-style
checks, test-authoring that should fail on broken code).

- **Method:** planted-bug A/B. Seed a known bug into a fixture; the eval expectation is
  "the agent identifies/fixes the planted bug."
- **Control:** **no-skill** (baseline agent, same prompt, skill not loaded).
- **Treatment:** with-skill.
- **Pass:** require a **positive pass-rate delta** (with-skill catches the bug more often
  than baseline).
- **`~+0.00`:** the skill adds nothing the base model didn't already do →
  **demote to a CLAUDE.md rule or drop it.**

### (b) WORKFLOW / ORCHESTRATION skills

Skills that sequence work, coordinate agents, or enforce process (planning, dev-loop,
ship, context-save, changelog). The planted-bug benchmark **does not measure these** —
there is no bug to catch, so a planted-bug A/B against no-skill is meaningless here.

- **Method:** a **skill-specific acceptance criterion** instead of the planted-bug delta.
  Define concrete, checkable expectations for what correct execution of the workflow
  produces (e.g. "plan contains a phase list with protected-file flags", "ship checklist
  blocks on uncommitted changes", "changelog entry is categorized by commit type").
- **Control:** none required for a delta — grade the treatment against the acceptance
  criterion directly.
- **Pass:** the acceptance criterion is met across runs.
- **Never** fabricate a pass-rate delta for a workflow skill. Reporting a fake "+0.50"
  against a no-skill control is dishonest and forbidden — state "workflow skill, graded
  against acceptance criterion" and report the criterion result.

### (c) HARDENING EDITS to an existing skill

A change to a skill that already ships, intended to make it more robust.

- **Method:** A/B the **two versions of the skill**.
- **Control:** the **current (pre-edit) version** — NOT no-skill.
- **Treatment:** the hardened version.
- **`~+0.00`:** the edit did not move the metric → **revert the edit**, unless there is an
  independent correctness reason to keep it (e.g. it fixes a factual error, removes a
  privacy violation, or corrects a broken instruction). State that reason explicitly if
  keeping a zero-delta edit.

### (d) EXEMPT skills

Two skills are exempt from the gate:

- **`skill-eval` itself** — chicken-and-egg: the harness cannot A/B-grade itself with the
  harness it defines.
- **`review`** — its output is a structured judgment, not an artifact this planted-bug /
  acceptance harness can A/B grade meaningfully; grading review output requires a human
  or a separate rubric, not this benchmark.

For exempt skills, record the exemption and rationale; do not invent a number.

## The Mechanical Loop

Workspace lives in a **scratch/temp location, NOT committed into the repo** (e.g. under
the session scratchpad). Layout per iteration:

```
<skill>-workspace/
└── iteration-N/
    └── eval-<name>/
        ├── with_skill/        ← treatment config (or "new" version for hardening)
        │   └── run-1/
        │       ├── outputs/        ← artifacts the subagent produced
        │       ├── timing.json     ← {total_tokens, duration_ms, total_duration_seconds}
        │       └── grading.json    ← written by the skill-grader agent
        └── without_skill/     ← control config (baseline, or "old" version)
            └── run-1/
                ├── outputs/
                ├── timing.json
                └── grading.json
```

Config directory names are read dynamically. Use `with_skill`/`without_skill` for
bug-catching and workflow gates; for hardening A/B you may name them `new`/`old` (the
first config encountered becomes the primary in the delta). Add `run-2`, `run-3`, … for
variance — 3 runs per configuration is the recommended default.

### Step 1 — Define evals

For each eval, write a prompt and a list of `expectations` (verifiable statements). For
bug-catching, at least one expectation must assert the planted bug was caught. Store eval
definitions per `references/schemas.md` (`evals.json` shape).

### Step 2 — Dispatch both subagents in the same turn

For each test prompt, dispatch **two subagents in the same turn** so they run
concurrently:

- **with_skill subagent:** instructed to load and follow the skill under test, write all
  artifacts into `eval-<name>/with_skill/run-N/outputs/`.
- **without_skill (baseline) subagent:** same prompt, skill NOT loaded (for hardening:
  loads the *current* version), writes into `eval-<name>/without_skill/run-N/outputs/`.

When each subagent completes, its task notification includes `total_tokens` and
`duration_ms`. **Capture these immediately** into that run's `timing.json` (also set
`total_duration_seconds = duration_ms / 1000`) — they are not persisted anywhere else and
cannot be recovered after the fact.

### Step 3 — Grade each run

Dispatch the `skill-grader` agent once per run. It reads the run's `outputs/` plus the
eval's `expectations`, and writes `grading.json` into the run dir with, per expectation,
`{text, passed, evidence}` and a `summary {pass_rate, passed, failed, total}`. Schema in
`references/schemas.md`.

### Step 4 — Aggregate

Run the bundled aggregator (Windows, `python` on PATH):

```
python C:/Users/becom/Developer/Melange/.claude/skills/skill-eval/scripts/aggregate_benchmark.py <workspace>/iteration-N --skill-name <name>
```

This reads every `grading.json` (and sibling `timing.json`), computes mean/stddev/min/max
per configuration, and the **delta** between the first two configs. It writes
`benchmark.json` and `benchmark.md` next to the iteration dir. The printed `Delta` line is
the gate signal for type (a) and (c).

### Step 5 — Generate the HTML viewer for human review

```
python C:/Users/becom/Developer/Melange/.claude/skills/skill-eval/scripts/generate_review.py <workspace>/iteration-N --skill-name <name> --benchmark <workspace>/iteration-N/benchmark.json --static <out.html>
```

`--static` writes a self-contained HTML file (no server, Windows-clean) embedding every
run's prompt, outputs, and grading. Open it for human review. Read the human's feedback
(saved to `feedback.json` if the served mode is used) and iterate: create `iteration-N+1`
and repeat from Step 2 with the skill adjusted.

### Step 6 — Apply the gate

| Gate type | Signal | Pass | `~+0.00` action |
|-----------|--------|------|-----------------|
| (a) bug-catching | delta vs no-skill | positive delta | demote to rule or drop |
| (b) workflow | acceptance criterion | criterion met | n/a — no delta gate |
| (c) hardening | delta vs current version | positive delta | revert edit (unless independent correctness reason) |
| (d) exempt | none | record exemption | n/a |

## Output Format

```
SKILL EVAL: <skill-name>
Gate type: [bug-catching | workflow | hardening | exempt]
Control:   [no-skill | current-version | acceptance-criterion | exempt: <reason>]
Iterations: N
Runs per config: M

Results:
  with_skill / new:      <pass_rate mean> ± <stddev>
  without_skill / old:   <pass_rate mean> ± <stddev>
  Delta (pass_rate):     <+/-X.XX>   [bug-catching / hardening only]
  Acceptance criterion:  [MET | NOT MET — detail]   [workflow only]

Benchmark: <path>/benchmark.json
Viewer:    <path>/review.html

VERDICT: [SHIP | DEMOTE-TO-RULE | DROP | REVERT-EDIT | KEEP-DESPITE-ZERO (reason) | EXEMPT]
Rationale: <one or two sentences tied to the signal above>
```

## Anti-Patterns to Avoid

- Faking a delta for a workflow/orchestration skill — there is no planted bug to measure,
  so a no-skill A/B is meaningless. Use an acceptance criterion and say so.
- A/B-ing a hardening edit against no-skill instead of the current version — that measures
  "is there a skill at all", not "did my edit help".
- Keeping a `~+0.00` hardening edit without stating an independent correctness reason.
- Committing the workspace into the repo. It belongs in scratch/temp.
- Grading against weak expectations that pass for clearly wrong output. A passing grade on
  a trivial assertion is worse than no grade — it manufactures false confidence.
- Reporting a verdict without reading the actual `benchmark.json` / viewer output.
- Dispatching the two configs in different turns — dispatch both in the same turn so they
  run under comparable conditions.

## References

- `references/schemas.md` — exact JSON shapes for `evals.json`, `eval_metadata.json`,
  `grading.json`, `timing.json`, and `benchmark.json`. Read this before writing any JSON
  by hand; the viewer and aggregator read field names exactly.
- `references/ATTRIBUTION.md` — provenance and license for the vendored scripts.
- `scripts/aggregate_benchmark.py`, `scripts/generate_review.py` (+ `scripts/viewer.html`).
