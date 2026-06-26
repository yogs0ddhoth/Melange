# /review

Run a structured code review for: $ARGUMENTS

Read `.claude/skills/review/SKILL.md` and follow its process exactly.

## Parse $ARGUMENTS

$ARGUMENTS may contain an effort level, a target, and the `--comment` flag, in any order:

- Effort level: one of `low | medium | high | max`. If absent, default to `medium`.
  - low/medium → fewer, high-confidence findings
  - high/max → broader coverage; specialists may surface lower-confidence candidates, but
    the verify pass still drops anything below confidence 80
- Target:
  - a number → fetch the PR diff via GitHub MCP (`github` server)
  - a branch name → `git diff <branch>...HEAD`
  - absent → `git diff $(git merge-base HEAD origin/main)...HEAD`
- `--comment` → after the verify pass, post each verified finding as an inline PR review
  comment via `mcp__github__create_pull_request_review` (MCP only — never `gh`). Requires a
  PR target.

Examples: `/review` (current branch, medium) · `/review 123` (PR 123, medium) ·
`/review high 123` (PR 123, high) · `/review max feature/csv` (branch, max) ·
`/review 123 --comment` (PR 123, post inline comments).

## Run

Run all eight specialist checklists in parallel. Read each from
`.claude/skills/review/specialists/`:
`security`, `performance`, `migration`, `api-contract`, `maintainability`,
`simplification`, `testing`, `red-team`.

Skip specialists whose domain is not represented in the diff — except `maintainability.md`
and `simplification.md`, which always run.

When dispatching review to a subagent, hand it a CRAFTED context package (the diff plus the
relevant constraints), NOT your session history, and do not pre-judge findings in the prompt.

Check `.claude/plans/` for a saved plan to enable scope drift detection.

Run the verify pass: score each finding 0–100, DROP anything below 80, rank survivors by
severity. Report only verified findings (or state that none survived).

Report: APPROVE or REQUEST CHANGES with evidence-backed findings per specialist. Every
finding must cite file and line number.
