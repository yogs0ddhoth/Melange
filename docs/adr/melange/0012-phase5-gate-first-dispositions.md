# ADR 0012 — Phase 5 Gate-First Dispositions: `run` Dropped, Worktrees Folded, Finishing-Branch Dropped

**Status:** Accepted  
**Date:** 2026-06-26

---

## Context

Phase 5 of the plugin-absorption epic evaluated six new-skill candidates, each disproven-by-
default and gated per ADR 0008. Three resolved earlier: `receiving-code-review` shipped (a
+0.50 type-(a) delta), `simplify` was dropped (its +0.25 was a report-format artifact; the
core detect-and-apply capability measured +0.00), and `subagent-driven-development` was
folded into AGENTS.md governance (ADR 0011).

This ADR records the disposition of the final three — `run`, `using-git-worktrees`, and
`finishing-a-development-branch`. The pre-screen flagged all three as high-redundancy, and
none has a discriminating planted-bug eval: they are workflow/procedural candidates, so per
ADR 0008 a faked pass-rate delta is forbidden and the disposition is by recorded judgment
against existing coverage. Recording them in one append-only ADR keeps the decision durable
so a future contributor does not re-propose a candidate the framework already covers.

---

## Decision

### `run` (5a) — DROPPED

Runtime observation — "drive the change's real entrypoint and capture what you observe" — is
**already a rule, not a skill**, by deliberate prior decision: the Verification Gate in
AGENTS.md states it explicitly, and ADR 0007 records that the POC `verify` skill measured
+0.00 for a strong model because the discipline is reflexive. The only thing `run` would add
beyond `dev-loop` (signal-based running) and that rule is a per-project-type launch playbook
(how to start a CLI vs. server vs. TUI vs. browser app), which the base model produces
reflexively. No new eval is warranted — the verify-POC already measured this regime. Dropped;
no standalone skill, no fold.

### `using-git-worktrees` (5d) — FOLDED

This is the one candidate with a **genuine coverage gap**: Melange had no worktree guidance
at all, while the native `EnterWorktree` tool and the dispatch `isolation: "worktree"` option
exist and are referenced nowhere. The superpowers skill's core message — *prefer the native
tool, verify the directory is ignored, check a clean baseline, never nest* — reduces to a
concise rule for a harness that already provides native worktree tooling. Folded into
AGENTS.md's new **Isolated Workspaces** section rather than shipped as a ~200-line procedural
skill that would mostly say "use the native tool." No discriminating A/B is feasible for a
procedural setup workflow, so this is a judgment fold (like 5f), not a gated skill.

### `finishing-a-development-branch` (5e) — DROPPED

Branch completion is already governed: the Session Completion Protocol (test-gate + the
build/test/changelog/roadmap checklist), the Destructive Operations confirmation, ETHOS's
"one door at a time," and the `careful` hook. The candidate's additive bits — a structured
four-option integration menu and a typed-discard confirmation — are mild ceremony over what
exists; the typed-discard reinforces a guard `careful` already provides. This very session
executed the exact flow (verify merged → typed confirmation → delete branch) using only the
existing governance, which is live evidence the discipline is already present. Dropped.

---

## Alternatives Considered

| Alternative | Why rejected |
|-------------|-------------|
| Ship `run` as a skill with a per-type launch playbook | The verify-POC (ADR 0007) already measured runtime observation at +0.00 for a strong model; AGENTS.md already mandates driving the real entrypoint. A launch-playbook skill is dead weight. |
| Ship a full `using-git-worktrees` skill | Mostly restates "prefer the native tool"; the genuine additive content (ignore-check, clean baseline, no-nesting) is a few lines. A concise rule supersedes the plugin at a fraction of the context cost. |
| Drop `using-git-worktrees` entirely | Would leave the one real gap unaddressed; worktrees are genuinely useful for parallel file-mutating agents and are not mentioned anywhere in the framework. |
| Ship `finishing-a-development-branch` | Duplicates the Session Completion Protocol + destructive-ops confirmation + `careful`; the manual execution this session proves the workflow is already induced. |
| One ADR per candidate | Two of three are drops with no artifact; a single dispositions ADR is the proportionate record. |

---

## Consequences

### Positive

- The Phase 5 epic concludes with a clean, honest tally: **one skill shipped
  (`receiving-code-review`), two folds (`subagent-driven-development`, `using-git-worktrees`),
  three drops (`simplify`, `run`, `finishing-a-development-branch`)** — the eval-gate de-bloated
  five of six candidates, exactly as the disprove-by-default plan predicted.
- The one genuine gap (worktrees) is captured at minimal always-available cost.
- The drops are recorded append-only, so they are not re-proposed without new evidence.

### Negative

- No invocable `run` or `finishing-a-development-branch` procedure ships; both rely on the
  existing rules and the base model's reflexive behavior. Judged acceptable on the evidence.

### Neutral

- This closes the plugin-absorption epic. The superpowers, code-review, and skill-creator
  plugins are now superseded for this framework (context7 retained as the one external MCP,
  ADR 0010); their useful disciplines are either shipped, folded, or shown redundant.
