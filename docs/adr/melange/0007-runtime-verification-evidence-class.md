# ADR 0007 — Runtime Verification as an Evidence Class Additive to Tests

**Status:** Accepted  
**Date:** 2026-06-25

---

## Context

Melange already encodes "evidence over assertion" in ETHOS.md ("Honest builds") and
"Never claim DONE without reading actual output" in AGENTS.md. During the plugin-absorption
work a question surfaced: should the framework treat *runtime verification* — actually
running the change at its real surface (CLI, server, UI, library call) and observing the
behavior, plus independently inspecting the VCS diff rather than trusting an agent's success
report — as a first-class, named discipline? The `superpowers` plugin ships this as a
`verification-before-completion` skill, and a proof-of-concept built a Melange `verify` skill
via `skill-creator`.

The non-obvious part is *how* the discipline should ship, not *whether* it is valuable. A new
skill costs context tokens in every session that loads it, so the framework only ships skills
that produce a measured behavioral lift. The POC `verify` skill was eval-gated with the
planted-bug A/B harness (see ADR 0009): across 10 A/B runs — including a pressure test
designed to make the agent cut corners — it was **non-discriminating for Opus 4.8 (delta
+0.00)**. The baseline agents already ran the program and caught the planted bugs without the
skill present. A skill that does not change behavior is dead weight.

But "no measured lift as a skill" is not the same as "not worth stating." The underlying
discipline — distrust agent self-reports, run the real surface, read the actual diff — is a
genuine constraint that belongs in the governance layer regardless of whether a skill induces
it.

---

## Decision

**Runtime verification is a named evidence class that is ADDITIVE to the test gate, never a
replacement for it.** It ships as a rule, not a skill:

- A **Verification Gate** rule in the Completion Status Protocol of `AGENTS.md`: running the
  change at its real surface and independently inspecting the diff are named evidence,
  required *in addition to* a passing test suite — they never substitute for tests.
- One **additive line in `ETHOS.md` "Honest builds"** naming runtime observation as a second
  evidence class alongside passing tests.

The POC `verify` **skill is not shipped** — it was demoted to this rule on the basis of its
+0.00 eval result.

**Scope and precondition:** verification supplements the test gate; it does not authorize
skipping or weakening tests. "I ran it and it looked right" is never accepted in place of a
test that would catch a regression.

**`ETHOS.md` is a [UNIVERSAL] file** ("do not change without a strong reason"). This ADR is
the append-only record justifying that edit: the change is a single additive line that
sharpens an existing principle rather than altering one, and the governance impact is recorded
here per the requirement that high-impact universal-file changes carry a rationale.

---

## Alternatives Considered

| Alternative | Why rejected |
|-------------|-------------|
| Ship `verify` as a standalone skill | Eval-gated at +0.00 over 10 A/B runs (incl. a pressure test) for Opus 4.8 — baseline agents already verified and caught planted bugs. No measured behavioral lift to justify the per-session token cost. |
| Do nothing | The distrust-agent-reports / run-the-real-surface / read-the-diff discipline is worth stating explicitly even though a skill does not move the needle. Leaving it implicit risks agents trusting self-reports. |
| Replace the test gate with verification | Contradicts ETHOS "Honest builds" — verification observes one execution; tests catch regressions across the surface. Strictly additive, never substitutive. |

---

## Consequences

### Positive

- The discipline is captured at zero per-session token cost beyond two short governance lines.
- The test gate is reinforced, not diluted: verification is explicitly framed as additive.
- The eval result is on record, so a future contributor does not re-build the `verify` skill
  without new evidence.

### Negative

- A rule is weaker than a loaded skill at the moment of action — it relies on the agent
  honoring AGENTS.md rather than a triggered procedure. Accepted because the eval showed the
  skill added nothing for the target model.

### Neutral

- If a future model regresses on baseline verification behavior, the skill question can be
  reopened — but only with a fresh eval showing a positive delta.
- The ETHOS.md edit sets precedent that additive sharpening of a universal principle is
  permissible when recorded in an append-only ADR.
