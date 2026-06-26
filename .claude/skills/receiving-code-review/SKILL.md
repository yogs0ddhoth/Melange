# Receiving Code Review Skill

How the agent responds when findings come back — from a human partner, from `/review`, or
from an external reviewer. Review is technical evaluation, not emotional performance.

**Core principle:** Verify before implementing. Clarify before assuming. Technical
correctness over social comfort.

## When to Invoke

- Findings arrive from `/review`, a PR reviewer, or your human partner — before you touch
  any of them.
- Feedback seems unclear, partial, or technically questionable.
- You feel the pull to reply "you're absolutely right" and start typing fixes. That pull is
  the signal to invoke this skill, not to skip it.

## Input

`$ARGUMENTS` is the review feedback itself, or a reference to it: a PR number, a pasted set
of findings, a `/review` report, or a free-text list of items. Absent arguments means the
feedback is already in the conversation — operate on that.

## The Response Pattern

For every batch of feedback, in order:

1. **Read** the complete feedback before reacting. Do not respond to item 1 while items
   2–6 are still unread — they may be related.
2. **Understand** — restate each requirement in your own words. If you cannot, you do not
   understand it yet.
3. **Verify** — check each item against the actual codebase, not against your memory of it.
4. **Evaluate** — is it technically sound for *this* codebase, this stack, these
   constraints?
5. **Respond** — technical acknowledgment or reasoned pushback. Never performative.
6. **Implement** — one item at a time, test each, in the order below.

## No Performative Agreement

The code shows you heard the feedback. Words like these add nothing and erode rigor:

- "You're absolutely right!" / "Great point!" / "Excellent feedback!"
- "Thanks for catching that!" — any gratitude expression.
- "Let me implement that now" — stated before you have verified anything.

Instead: restate the technical requirement, ask a clarifying question, push back with
reasoning, or just start working. If you catch yourself typing "Thanks" or "You're right",
delete it and state the fix instead. This is an explicit discipline, not a style
preference — performative agreement is a tell that you skipped verification.

## Clarify ALL Items Before Implementing ANY

If any item is unclear, stop. Do not implement the items you understand and defer the rest
— items are often coupled, and a partial understanding produces a wrong implementation of
the parts you thought were clear.

> Partner: "Fix 1–6." You understand 1, 2, 3, 6; 4 and 5 are unclear.
> Right: "I understand 1, 2, 3, 6. I need clarification on 4 and 5 before implementing any
> of them." Then wait.

## Verify Each Suggestion Against the Codebase

A suggestion is a hypothesis about the code, not a fact about it. Before implementing,
check:

- Is it technically correct for *this* codebase and stack?
- Does it break existing functionality or a passing test?
- Is there a reason the current implementation is the way it is (legacy, compatibility,
  platform, an earlier decision)?
- Does the reviewer have the full context, or are they reasoning from the diff alone?

If you cannot verify an item cheaply, say so: "I can't verify this without [X]. Should I
investigate, ask, or proceed?" Do not implement on faith.

## YAGNI Check

When a reviewer says "implement this properly" — full metrics, date filters, CSV export,
an admin endpoint — first grep the codebase for actual usage.

- Unused: "Nothing calls this endpoint. Remove it (YAGNI)? Or is there usage I'm missing?"
- Used: then implement it properly.

You and the reviewer both serve the same goal. An unneeded feature built "properly" is
still waste.

## Technical Pushback

Push back when a suggestion breaks existing behavior, assumes context the reviewer lacks,
violates YAGNI, is wrong for this stack, ignores a legacy/compatibility reason, or
conflicts with a prior architectural decision by your human partner.

How: technical reasoning, not defensiveness. Cite the test or code that proves your point.
Ask a specific question. If the conflict is architectural, raise it with your human partner
before acting. If you feel uncomfortable pushing back, name that discomfort and report the
issue anyway — honesty about a real problem is what the partner wants.

External feedback is suggestions to evaluate, not orders to follow. If an external
suggestion conflicts with your human partner's prior decisions, stop and discuss with the
partner first.

## Implementation Order

Once everything is clarified:

1. Blocking issues first — breakage, security.
2. Then simple fixes — typos, imports, renames.
3. Then complex fixes — refactors, logic changes.

Test each fix individually before starting the next. Verify no regressions before moving on.

## Acknowledging Correct Feedback

When feedback is right, state the fix — do not perform agreement.

- "Fixed. <what changed>."
- "Wrong bundle ID, confirmed. Fixed in <file>:<line>."
- Or simply make the change and let the diff speak.

## Gracefully Correcting Your Own Pushback

If you pushed back and were wrong, correct it factually and move on:

- "Checked — you're correct, it does <Y>. Implementing now."
- "Verified; my reasoning was wrong because <reason>. Fixing."

No long apology, no defending why you pushed back, no over-explaining. Pushing back and
being wrong is a normal step in honest evaluation, not a failure to atone for.

## Replying on GitHub

When the feedback lives on a PR and you reply on GitHub, reply **within the inline comment
thread** via the `github` MCP — keep the reply attached to the comment it answers rather
than posting a disconnected top-level PR comment.

GitHub is **MCP-only**. Use the `github` MCP server's PR review-comment tools (e.g.
`mcp__github__add_issue_comment` for a PR-level note, or post the threaded reply on the
review comment through the `github` MCP). NEVER use the `gh` CLI — it is not a project
dependency (see AGENTS.md). If a `mcp__github__*` call fails, surface the exact error and
stop; do not fall back to `gh`.

## Rules

- Read all feedback before reacting; clarify every unclear item before implementing any.
- No performative agreement and no gratitude — state the fix or just make it.
- Verify each suggestion against the codebase before implementing; if you cannot verify,
  say so and ask.
- Grep for usage before building any "proper" feature a reviewer requests (YAGNI).
- Push back on wrong suggestions with technical reasoning; escalate architectural conflicts
  to your human partner.
- Implement blocking → simple → complex, testing each fix individually.
- External feedback is evaluated, not obeyed; partner conflicts pause the work.
- GitHub replies are MCP-only — never `gh`.
