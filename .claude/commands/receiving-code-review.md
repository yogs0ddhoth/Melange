# /receiving-code-review

Process code review feedback with technical rigor for: $ARGUMENTS

Read `.claude/skills/receiving-code-review/SKILL.md` and follow its process exactly.

## Parse $ARGUMENTS

$ARGUMENTS is the feedback to process, or a reference to it:

- a number → fetch the PR's review comments via the `github` MCP (`github` server)
- pasted findings or a `/review` report → operate on that text
- a free-text list of items → treat each as one review item
- absent → the feedback is already in the conversation; operate on that

## Run

1. Read all feedback before reacting. Do not respond to one item while others are unread.
2. Restate each item in your own words; mark any you cannot restate as unclear.
3. If anything is unclear, stop and ask for clarification on those items before
   implementing ANY item — items are often coupled.
4. Verify each suggestion against the actual codebase, not memory. Grep for usage before
   building any "proper" feature a reviewer requests (YAGNI).
5. Push back on wrong suggestions with technical reasoning; escalate architectural
   conflicts to your human partner before acting.
6. Implement in order — blocking → simple → complex — testing each fix individually.
7. Acknowledge correct feedback by stating the fix, never with performative agreement or
   gratitude.

If replying on a PR, reply within the inline comment thread via the `github` MCP — MCP
only, never the `gh` CLI. If a `mcp__github__*` call fails, surface the error and stop.
