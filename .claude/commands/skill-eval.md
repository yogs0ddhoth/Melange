# /skill-eval

Eval-gate a skill before shipping it: $ARGUMENTS

Read `.claude/skills/skill-eval/SKILL.md` and follow its process exactly.

First classify the gate type for the named skill — do not run anything until the control
is chosen correctly:
- **bug-catching** → planted-bug A/B, control = no-skill, require a positive pass-rate delta
- **workflow/orchestration** → skill-specific acceptance criterion, NOT a planted-bug delta
- **hardening edit** → A/B current version vs hardened version (control = current, NOT no-skill)
- **exempt** (`skill-eval` itself, `review`) → record the exemption and rationale; no number

Then run the mechanical loop in a scratch/temp workspace (never commit it): for each eval
prompt, dispatch the with-skill and baseline subagents in the same turn into
`<skill>-workspace/iteration-N/eval-<name>/{with_skill,without_skill}/run-N/`, capture each
subagent's `total_tokens` + `duration_ms` into `timing.json` immediately, grade each run
with the `skill-grader` agent into `grading.json`, then aggregate and view:

```
python C:/Users/becom/Developer/Melange/.claude/skills/skill-eval/scripts/aggregate_benchmark.py <workspace>/iteration-N --skill-name <name>
python C:/Users/becom/Developer/Melange/.claude/skills/skill-eval/scripts/generate_review.py <workspace>/iteration-N --skill-name <name> --benchmark <workspace>/iteration-N/benchmark.json --static <out.html>
```

Report: gate type, control used, pass-rate means and delta (or acceptance-criterion
result for workflow skills), and a VERDICT — SHIP / DEMOTE-TO-RULE / DROP / REVERT-EDIT /
KEEP-DESPITE-ZERO (with reason) / EXEMPT. Never fabricate a delta for a workflow skill,
and never A/B a hardening edit against no-skill.
