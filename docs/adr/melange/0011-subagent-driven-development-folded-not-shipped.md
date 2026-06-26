# ADR 0011 — Subagent-Driven Development: Folded into Governance, Not Shipped as a Skill

**Status:** Accepted  
**Date:** 2026-06-26

---

## Context

Phase 5 of the plugin-absorption epic evaluated six candidate skills, each disproven-by-
default and gated per ADR 0008. The fifth candidate was `subagent-driven-development` — the
superpowers plugin's ~400-line workflow skill for executing a multi-task plan by dispatching
a fresh implementer subagent per task, reviewing each, and running a broad whole-branch
review at the end.

A pre-screen against the operational tree found that **the workflow itself is already
governed by Melange**:

- Agent-Based Development mandate — "the top-level session is orchestration only; dispatch
  all build/test/debug work" (CLAUDE.md, AGENTS.md).
- Parallel Dispatch rules (CLAUDE.md).
- The Verification Gate — the orchestrator independently inspects the VCS diff and distrusts
  an agent's success report (AGENTS.md).
- Fresh-context reviewer packaging — a crafted context package, not session history
  (`review` skill).
- **Never-pre-judge reviewer prompts — present verbatim** in the `review` skill.

Only three specifics in the plugin skill were genuinely absent from Melange:

1. **Model-selection-per-role** — name the subagent model explicitly; use the cheapest model
   that fits the role.
2. **A compaction-surviving in-flight progress ledger** — Melange had only session-boundary
   save/restore (`context-save`), not a per-task ledger maintained mid-run.
3. **File-handoff-by-path** — Melange's existing guidance prescribed a *pasted* crafted
   context package; the additive insight is to move bulk artifacts by file reference.

This decision is cross-component (touches AGENTS.md, which is injected into every session)
and precedent-setting for how workflow-shaped candidates are admitted — which is why it is
recorded as an ADR, as the Phase 5 plan flagged.

---

## Decision

**Fold the three additive specifics into AGENTS.md's Agent-Based Development section as
concise governance rules, and do NOT ship a standalone `subagent-driven-development`
skill.**

The eval-gate is typed by purpose (ADR 0008). `subagent-driven-development` is a
workflow/orchestration skill (type b): its value is sequencing a multi-task run, not
catching a planted defect. ADR 0008 forbids manufacturing a pass-rate delta for a workflow
skill, and **no honest discriminating A/B is feasible** for a full multi-task orchestration
in the eval harness — it would require a controller that itself dispatches implementers and
reviewers across several tasks, which the harness cannot grade deterministically, and which
the verify-POC already noted does not reproduce in cheap single-subagent evals.

Given that (a) the workflow is already mandated by existing governance, (b) the base model
induces the workflow reflexively (the consistent Phase 3 / 5b finding), and (c) the only
measurable additive value is three discrete rules, shipping a ~400-line skill that
duplicates the existing mandate would ship dead-weight context — exactly what the eval-gate
exists to prevent. The three rules are added the same way Phase 2's governance rules were:
by ADR-backed judgment, since they are governance, not a gated skill.

---

## Alternatives Considered

| Alternative | Why rejected |
|-------------|-------------|
| Ship the full `subagent-driven-development` skill (assembled per-task loop + prompt templates + the 3 nuggets) | Duplicates the Agent-Based Development mandate the framework already enforces; the base model induces the loop reflexively, so the skill's net new behavior is the 3 rules — not worth a ~400-line skill. Its bash scripts (`task-brief`, `review-package`) are also POSIX-only, a Windows-portability cost. |
| Fake a workflow A/B to "gate" it like a bug-catching skill | Forbidden by ADR 0008 and ETHOS (honest builds) — the planted-bug harness does not measure what an orchestration workflow does. |
| Fold only model-per-role + ledger; drop file-handoff-by-path | File-handoff-by-path is a genuine refinement of the existing crafted-context-package guidance and is cheap to state; dropping it would leave a real context-cost lever unstated. |
| Do nothing (rely on the existing mandate alone) | Loses three genuinely-absent, genuinely-useful disciplines (per-role models, compaction-surviving ledger, handoff-by-path) that the existing governance did not cover. |

---

## Consequences

### Positive

- The three additive disciplines are captured at minimal, always-available cost (concise
  AGENTS.md rules) and supersede the plugin for this purpose.
- No ~400-line workflow skill is loaded for a workflow the framework already mandates.
- Sets the precedent: a workflow-shaped candidate whose workflow is already governed is
  reduced to its additive rules and folded, not shipped whole.

### Negative

- No invocable, templated per-task execution procedure ships — a user wanting that exact
  scaffolding must compose it from the Agent-Based Development rules, the `planning` skill
  (bite-sized steps + Interfaces), and the `review` skill. Judged acceptable because the
  base model assembles the loop from those parts.

### Neutral

- The reverted/dropped candidates of Phase 5 (`simplify` dropped; the gate-first three still
  to be settled) and this fold are recorded as the epic's dispositions; only candidates that
  ship a skill get their own PR.
