# ADR 0008 — Absorbing External-Plugin Disciplines and the Eval-Gate Policy

**Status:** Accepted  
**Date:** 2026-06-25

---

## Context

Three external plugins — `superpowers` (workflow and verification disciplines), `code-review`
(multi-specialist review with inline PR comments), and `skill-creator` (skill authoring plus an
output-quality eval harness) — provided capabilities a Melange user found useful but that lived
*outside* the framework. Depending on them undermines Melange's goal of being self-contained:
an initialized project should not need to install three plugins to get the framework's intended
behavior.

The naive path — copy every plugin skill into Melange wholesale — fails the framework's own
quality bar. Every skill loaded into a session costs context tokens, and ETHOS demands that
additions earn their place. Some plugin disciplines genuinely change agent behavior; others are
already induced by Melange's existing skills and would ship as pure dead weight. There was no
way to tell which was which without measurement.

This decision is cross-component (touches skills, governance files, and the MCP layer), hard to
reverse (sets the precedent for how every future skill is admitted), and policy-setting — which
is why it is recorded as an ADR.

---

## Decision

**Absorb the useful capabilities of the three plugins into Melange so the plugins become
unnecessary, and gate every new or changed skill with an A/B eval before it ships.** One
external dependency is retained deliberately — `context7` stays as an MCP server (see ADR 0010);
it provides live upstream docs that cannot be absorbed as prompt text.

The eval-gate is **typed by skill purpose** — there is no single universal acceptance test:

- **(a) Bug-catching skills** → planted-bug A/B with control = *no skill*. A positive pass-rate
  delta is required to ship. ~+0.00 ⇒ demote to a governance rule or drop.
- **(b) Workflow / orchestration skills** → a skill-specific acceptance criterion stated up
  front (e.g. "did the agent launch and drive the real surface"). The planted-bug harness does
  not measure what these do, so it is not applied. A delta is **never faked** to manufacture a
  pass (ETHOS: honest builds); if no discriminating eval is feasible, the skill ships as a
  documented workflow convenience without an A/B.
- **(c) Hardening edits to existing skills** → control = the *current* version (not no-skill),
  treatment = the hardened version. A ~+0.00 result means "no measurable change" ⇒ **revert the
  edit** unless an independent correctness or consistency reason justifies keeping it.
- **(d) Exempt:** `skill-eval` itself (chicken-and-egg — it is the gate) and the `review` skill
  (its multi-specialist output is not A/B-able on the planted-bug harness; validated instead by
  running it against a known diff).

**Recorded results — the precedent in action.** Phase 3 hardening edits were measured, and the
gate deleted the ones that did not move behavior:

| Edit | Gate type | Result | Disposition |
|------|-----------|--------|-------------|
| `testing` hardening | (c) | +0.00 on **both** Opus 4.8 and haiku-under-pressure | **Reverted** |
| `ideation` hardening | (c) | +0.00 on both Opus 4.8 and haiku-under-pressure | **Reverted** |
| `debugging` hardening | (c) | +0.00 on both Opus 4.8 and haiku-under-pressure | **Reverted** |
| `planning` hardening (bite-sized steps + per-task Interfaces + no-placeholders) | (c) | Positive delta (target elements 1 → 3) | **Kept** |

The three reverted edits measured +0.00 because the current skills already induce the
disciplines the edits were trying to add. The planning edit measured a real lift and was kept.
This is the precedent: **the eval-gate de-bloats by deleting changes that do not move behavior.**

---

## Alternatives Considered

| Alternative | Why rejected |
|-------------|-------------|
| Absorb the plugins wholesale without gating | Ships dead-weight context cost — exactly the edits the gate later reverted would have shipped. Violates ETHOS's "additions must earn their place." |
| Keep depending on the three plugins | Defeats the goal of a self-contained framework; an initialized project would need three external installs to get intended behavior. |
| A single universal acceptance test for all skills | The planted-bug harness measures bug-catching, not workflow correctness — applying it to workflow skills would force faked deltas. Typing the gate is what keeps it honest. |

---

## Consequences

### Positive

- Every shipped skill carries recorded evidence that it changes behavior; the framework stays
  lean.
- The reverted edits are documented, so a future contributor does not re-add them without new
  evidence.
- Self-containment improves: the plugins are no longer required.

### Negative

- Gating every skill change adds an eval step to the authoring loop (cost borne by the
  framework maintainer, not end users).
- Owning absorbed capabilities means owning their maintenance (see ADR 0009 for the harness).

### Neutral

- Each skill records which gate type applied and the acceptance criterion used.
- This policy is now the admission standard for all future skills — a new ADR is not required
  per skill, but the eval evidence must accompany each one.
