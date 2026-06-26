# Review Skill

Structured code review using parallel specialist analysis, a confidence-scoring verify
pass, and optional inline PR comments. Stack-agnostic.

## When to Invoke

- After EACH completed task during development — not only before a PR. Review the task's
  diff, triage findings, fix what blocks, and move on. See "Per-task cadence" below.
- Before opening a PR — catch issues before reviewers see them
- During PR review — provide structured, evidence-backed feedback
- After completing an implementation — verify it matches the approved plan

## Input

Accepts an optional effort level and an optional target, in either order:

```
/review                  # current branch vs. main, medium effort
/review 123              # PR #123, medium effort
/review high 123         # PR #123, high effort
/review max feature/csv  # branch, max effort
```

- Target is a PR number (fetch diff via GitHub MCP), a branch name
  (`git diff <branch>...HEAD`), or absent (`git diff $(git merge-base HEAD origin/main)...HEAD`).
- Effort is one of `low | medium | high | max`. Default `medium`.
- `--comment` posts verified findings as inline PR comments (see "Inline PR comments").

### Effort levels

Effort controls breadth vs. confidence — it does NOT change the confidence floor in the
verify pass (that floor is always 80).

| Level | Behavior |
|-------|----------|
| `low` | Fewest findings. Only the most obvious, high-confidence defects. Fast pass. |
| `medium` (default) | Balanced. Fewer, high-confidence findings — the everyday setting. |
| `high` | Broader coverage. Specialists dig deeper and may surface lower-confidence findings for the verify pass to adjudicate. |
| `max` | Widest net. Exhaustive specialist analysis; many candidate findings, all still subject to the verify pass before they reach the report. |

low/medium favor signal over recall; high/max favor recall — they generate more candidate
findings, but the verify pass (Step 4) still drops anything below 80 confidence, so the
*reported* set stays trustworthy at every level.

## Process

### Step 1 — Get the diff

Run the appropriate git command or GitHub MCP call. If the diff is empty, report "nothing
to review" and stop.

Also check for a saved plan file: look in `.claude/plans/` for a file named after the
current branch. If found, read it — it will be used for scope drift detection in Step 3.

### Step 2 — Run specialist analysis in parallel

Dispatch all eight specialists simultaneously. Each reads the diff and returns findings
scoped to its domain. Read each specialist's checklist from
`.claude/skills/review/specialists/`.

Specialists:
1. `security.md` — injection, secrets, auth boundaries
2. `performance.md` — N+1 queries, blocking I/O, unbounded allocations
3. `migration.md` — schema changes, reversibility, lock duration
4. `api-contract.md` — breaking changes, versioning, backwards compatibility
5. `maintainability.md` — complexity, naming, error handling (always run)
6. `simplification.md` — reuse and altitude: does it reimplement existing code, is it at the right abstraction level (always run)
7. `testing.md` — coverage gaps, assertion quality, test independence
8. `red-team.md` — adversarial thinking, failure modes, silent failures

For each specialist: apply its checklist to the actual diff. Only report findings present
in the diff — do not report theoretical risks the diff does not introduce. Mark each
finding with file and line number.

Skip a specialist entirely if its domain is not touched by the diff:
- Skip `migration.md` if no schema migration files are changed
- Skip `api-contract.md` if no API interface files are changed
- Run `maintainability.md` and `simplification.md` on every review without exception

#### Dispatching to a fresh-context reviewer

When a specialist (or the whole review) is dispatched to a subagent, give the reviewer a
CRAFTED context package, NOT the orchestrator's session history. The package contains:

- The diff under review (and only the relevant slices for a scoped specialist)
- The specialist checklist
- The constraints it needs: protected-file list, privacy rules, the saved plan's scope

Why: a reviewer that inherits the builder's running narrative will rationalize the same
blind spots the builder had, and it burns the controller's context budget for nothing. A
crafted package keeps the reviewer focused on the change itself and preserves orchestrator
context.

Reviewer prompts MUST NOT pre-judge findings. Never instruct a reviewer with "this is at
most minor", "don't bother flagging X", or "we already decided Y is fine" — that biases it
toward silence. Ask it to apply the checklist honestly and report everything it sees; the
verify pass (Step 4) is where confidence is adjudicated, not the prompt.

### Step 3 — Scope drift detection

If a plan file was found in Step 1, compare the diff against the plan's scope:

- Is code being changed that was not in the plan's file list?
- Are any planned files absent from the diff?
- Does the size or nature of the diff match the plan's complexity estimate?

Report scope drift as DRIFT DETECTED or NO DRIFT. Scope drift is not automatically a
blocker — it may be legitimate expansion — but it must be surfaced.

### Step 4 — Verify pass (confidence scoring)

Specialists are tuned to over-report; this pass is the filter that earns the report's
trust. Take every candidate finding from Step 2 and score it 0–100 for confidence that it
is a **real, in-scope defect introduced by this diff**. Then:

- DROP every finding scoring below 80.
- Rank the survivors by severity (HIGH → MEDIUM → LOW).

Drop these false-positive classes outright (they score below 80 by definition):

- **Pre-existing** — the issue exists in code the diff did not introduce or change.
- **Linter/formatter territory** — anything an auto-formatter or the project linter would
  catch (spacing, import order, trailing commas, unused-import style). Not review material.
- **Pure style nitpicks** — subjective preference with no correctness, security, or
  maintainability consequence.
- **Already suppressed intentionally** — guarded by an explicit, justified suppression or
  a comment documenting the deliberate choice.

The final report shows ONLY verified findings (confidence ≥ 80). If nothing survives the
verify pass, say so explicitly — "no findings survived verification" — rather than padding
the report with low-confidence noise.

### Step 5 — Aggregate and report

```
REVIEW: <branch or PR>   (effort: <low|medium|high|max>)
Diff: <N files changed, +X -Y lines>
Plan: <found at .claude/plans/... | not found>

Scope Drift: [NO DRIFT | DRIFT DETECTED — description]

Security:        [PASS | FINDINGS] — <count> findings
Performance:     [PASS | FINDINGS] — <count> findings
Migration:       [PASS | FINDINGS | SKIPPED]
API Contract:    [PASS | FINDINGS | SKIPPED]
Maintainability: [PASS | FINDINGS] — always run
Simplification:  [PASS | FINDINGS] — always run
Testing:         [PASS | FINDINGS]
Red Team:        [PASS | FINDINGS]

Verified findings: <count> (dropped <count> below confidence 80)

VERDICT: [APPROVE | REQUEST CHANGES]

---
Verified findings (confidence ≥ 80):

[Security]
  <file>:<line> — <description> — <severity: HIGH/MEDIUM/LOW> — confidence: <0–100>

[Simplification]
  <file>:<line> — reimplements <existing file>:<line> — <severity> — confidence: <0–100>

[...other specialists with surviving findings...]

Recommendations:
  [Any positive findings or suggestions worth highlighting even if not blocking]
```

APPROVE: no HIGH findings, no unresolved scope drift.
REQUEST CHANGES: any HIGH severity finding, or scope drift without explanation.
MEDIUM and LOW findings are noted but do not block APPROVE.

## Per-task cadence

During development, run review after EACH completed task — not just once before the PR. A
short feedback loop catches a wrong shape while it is one task deep instead of after it has
propagated through five more. Triage every verified finding into one of three buckets:

| Bucket | Action |
|--------|--------|
| Critical | Fix immediately, before doing anything else. |
| Important | Fix before proceeding to the next task. |
| Minor | Note it (in the task notes or MEMORY.md if it is a standing concern); proceed. |

## Inline PR comments (`--comment`)

When `--comment` is passed and the target is a PR, post each verified finding as an inline
PR review comment. This is **MCP-only** — Melange forbids the `gh` CLI (see AGENTS.md).

1. Resolve the PR's head commit SHA via the `github` MCP (`mcp__github__get_pull_request`)
   or the `git` MCP. Use the FULL 40-character SHA — never a short SHA — so permalinks in
   comment bodies stay stable.
2. For each verified finding, build a comment with `path`, `line`, and a `body`. The body
   states the finding, its severity and confidence, and a full-SHA permalink to the line
   (`https://github.com/<owner>/<repo>/blob/<full-sha>/<path>#L<line>`).
3. Post the review via `mcp__github__create_pull_request_review`, attaching the per-finding
   comments. One review, multiple inline comments.

CRITICAL constraints:
- NEVER use the `gh` CLI as a fallback. If a `mcp__github__*` call fails, surface the exact
  error and STOP. Do not retry with `gh` — the binary is not a project dependency.
- Only verified findings (confidence ≥ 80) are posted. The verify pass runs before any
  comment is created; `--comment` never posts a dropped finding.

## Rules

- Only report findings present in the diff — never flag pre-existing code not touched
- Every finding must cite file and line number — no vague "the auth module has issues"
- Report only verified findings (confidence ≥ 80); state explicitly when none survive
- Do not suppress verified MEDIUM/LOW findings — they belong in the report even if not blocking
- Never APPROVE a diff that introduces a HIGH security finding regardless of other factors
- GitHub operations are MCP-only — never shell out to `gh`
