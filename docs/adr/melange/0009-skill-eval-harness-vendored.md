# ADR 0009 — Shipping a Skill-Eval Harness as a Vendored Framework Capability

**Status:** Accepted  
**Date:** 2026-06-25

---

## Context

The eval-gate policy (ADR 0008) requires that every new or changed skill be measured with an
A/B benchmark before it ships. That policy is only enforceable if the measurement tool is part
of the framework. The `skill-creator` plugin ships an output-quality A/B harness that does
exactly this, but it lives in the plugin — relying on it would re-create the external dependency
ADR 0008 is trying to eliminate. If the plugin is uninstalled or changes, Melange loses the
ability to enforce its own gate.

The `skill-creator` harness has two distinct parts. The first is an **output-quality A/B
benchmark**: `aggregate_benchmark.py` (runs with/without-skill trials and aggregates pass
rates) plus `eval-viewer/generate_review.py` (renders a static review of the runs). Both were
confirmed during the POC to be **Windows-clean and stdlib-only** — no POSIX assumptions, no
third-party Python dependencies. The second part is a **description-trigger optimizer**
(`run_eval.py` / `run_loop.py`) that tunes a skill's auto-trigger description; it is POSIX-only
and irrelevant to Melange's command-invoked skill convention.

`skill-creator` is Apache-2.0 licensed, so vendoring its scripts carries an attribution
obligation.

---

## Decision

**Vendor the output-quality A/B harness into the framework at `.claude/skills/skill-eval/`**,
paired with a `skill-grader` agent, so eval-gating outlives the plugin:

- Vendor `aggregate_benchmark.py` and `eval-viewer/generate_review.py` (both Windows-clean,
  stdlib-only).
- **Do NOT vendor** the POSIX-only description-trigger optimizer (`run_eval.py` /
  `run_loop.py`) — it does not apply to Melange's command-invoked skills and would import
  POSIX assumptions into a cross-platform framework.
- Record the Apache-2.0 license and attribution in `references/ATTRIBUTION.md` within the skill
  directory.

Melange now owns copies of these scripts and runs its own gate independent of any plugin.

---

## Alternatives Considered

| Alternative | Why rejected |
|-------------|-------------|
| Depend on `skill-creator` for evals | Defeats self-containment (ADR 0008) — the gate would break if the plugin is uninstalled or changes. The whole point is that the gate outlives the plugin. |
| Rebuild the harness from scratch | The scripts are small, stdlib-only, and already proven on Windows in the POC. Rewriting risks regressions for no benefit. |
| Vendor the entire `skill-creator` harness including the optimizer | The description-trigger optimizer is POSIX-only and irrelevant to command-invoked skills — it would add unmaintainable, non-portable code. |

---

## Consequences

### Positive

- The eval-gate is enforceable using Melange's own tooling, with no external plugin required.
- The harness is Windows-clean and stdlib-only, so it runs in the framework's primary
  environment without extra setup.
- Attribution is recorded, satisfying the Apache-2.0 obligation.

### Negative

- **Maintenance burden:** Melange now owns copies of third-party scripts. Upstream fixes do not
  flow in automatically; the framework maintainer must port them if needed.

### Neutral

- The vendored scripts live under `.claude/skills/skill-eval/`; `references/ATTRIBUTION.md`
  documents their origin and license.
- If the upstream harness gains a capability worth pulling in, that is a deliberate
  re-vendoring decision, not an automatic update.
