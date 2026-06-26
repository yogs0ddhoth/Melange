# Changelog

Template release notes. Each entry describes what changed in the template itself — new
skills, updated hooks, structural improvements — so initialized projects can evaluate
whether to pull in a version upgrade.

Initialized projects: clear this file and start your own changelog from scratch. Write in
user-facing language ("you can now X"), not developer language ("we refactored Y"). Use
the `/changelog` command to generate entries from commits.

## [Unreleased]

## [0.5.1] — 2026-06-26

- **Fix: `.gitignore` is now a project file, not universal.** `/upgrade` previously overwrote a
  project's `.gitignore` with the framework's generic one, un-ignoring stack-specific paths
  (build caches, virtualenvs, generated artifacts) — which could then be swept into a commit.
  `.gitignore` is now classified as a project file in `TEMPLATE.md`, so `/upgrade` reports it as
  manual-merge and never overwrites it. If you ran `/upgrade` before this fix, confirm your
  project's `.gitignore` still has its own patterns.

## [0.5.0] — 2026-06-26

- **New `/upgrade` command + skill.** Pull framework universal-layer changes into an
  initialized project automatically: it reads the `TEMPLATE.md` manifest, syncs every
  universal file up to framework-current by content comparison, and reports the project
  files (`CLAUDE.md`/`README`/`settings`/`MEMORY`/`docs`) that need a manual merge — it
  never overwrites project-specific content, and never runs git or pushes. This is the
  automated path for the README "Upgrading the framework" procedure; the manual `git diff`
  steps remain the fallback. Version-agnostic (converges to framework-current rather than
  diffing version tags); design recorded in ADR 0013.

## [0.4.0] — 2026-06-26

Absorbed the most useful capabilities of the superpowers, code-review, and skill-creator
plugins into the framework so they are no longer needed (context7 is kept as an MCP server).
Every new or changed skill was eval-gated before shipping.

- **New `context7` MCP server.** You can now pull up-to-date, version-specific docs for any
  third-party library, framework, SDK, or CLI directly into context. Use `context-creator`
  for your own/existing code and `context7` for upstream docs. The `researcher` agent now
  consults it before relying on training-cutoff knowledge.
- **New `/skill-eval` command + `skill-grader` agent.** A/B eval-gate a skill (with-skill vs.
  baseline) before it ships, with a Windows-clean benchmark + HTML review viewer. Typed gates
  distinguish bug-catching, workflow, and hardening-edit skills so non-discriminating skills
  get demoted to rules instead of bloating every session.
- **Stronger `/review`.** Effort levels (`low|medium|high|max`), a confidence-scoring verify
  pass that drops low-confidence/false-positive findings, a new reuse/altitude `simplification`
  specialist, fresh-context reviewer dispatch, per-task review cadence, and optional `--comment`
  inline PR posting via the GitHub MCP (never `gh`).
- **New `/receiving-code-review` skill.** Respond to review feedback with technical rigor
  instead of performative agreement — verify each suggestion against the codebase before
  implementing, push back on wrong suggestions, YAGNI-grep unused features, and clarify all
  items before implementing any. Eval-gated (type-(a), measured **+0.50** pass-rate delta vs.
  no-skill on a weak model under pressure framing — baseline agents blindly removed a
  load-bearing guard a senior reviewer wrongly flagged; with-skill agents verified and pushed
  back).
- **Sharper completion discipline.** The Completion Status Protocol now names runtime
  observation as an evidence class additive to tests, and tells the orchestrator to inspect the
  diff itself rather than trust an agent's success report. A Skill-Invocation Discipline and a
  parallel-dispatch note were added to `CLAUDE.md`.
- **Dispatch discipline for multi-task runs.** `AGENTS.md` now tells the orchestrator to name
  the subagent model per role (cheapest that fits), hand bulk artifacts off by file path
  instead of pasting them into prompts, and keep a compaction-surviving progress ledger so a
  resumed session never re-dispatches completed tasks. Absorbed from the superpowers
  subagent-driven-development workflow — the workflow itself was already mandated, so only
  these three additive rules were folded in rather than shipping a duplicate skill (ADR 0011).
- **Isolated-workspace guidance.** `AGENTS.md` now covers git worktrees: for parallel or
  risky file-mutating work, prefer the native worktree tooling over a manual `git worktree
  add`, and (if creating one by hand) verify the directory is ignored and check a clean
  baseline. The one genuine gap surfaced by the plugin-absorption review (ADR 0012).
- **Plugin-absorption epic concluded.** Across the epic, six external-plugin skill candidates
  were eval-gated: one shipped (`receiving-code-review`), two folded into governance rules
  (`subagent-driven-development`, `using-git-worktrees`), and three were shown redundant and
  dropped (`simplify`, `run`, `finishing-a-development-branch`). The superpowers, code-review,
  and skill-creator plugins are now superseded; context7 is retained as the one external MCP.
- **Hardened `/plan`.** Plans now use bite-sized (2–5 min) test→commit steps, per-task
  Interfaces (Consumes/Produces) blocks, and a no-placeholders rule.
- **`/configure` skill-authoring quality guidance** (structure/registration checks adapted to
  Melange's command-invoked skills, progressive disclosure, triggering-description rule).
- Four framework ADRs (0007–0010) record the verification-evidence-class decision, the
  plugin-absorption + eval-gate policy, the vendored `skill-eval` harness, and retaining
  context7 as the one external dependency.

## [0.1.0] — 2026-04-30

Initial template release. Includes full skill set, agent definitions, hooks, and the
universal/project layer split with `TEMPLATE_VERSION` and `TEMPLATE.md` for version
tracking and upgrade guidance.
