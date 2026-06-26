# Upgrade Skill

Pull framework universal-layer changes into an initialized Melange project. Syncs the
project's universal files up to framework-current, reports the project files that need a
manual merge, and never overwrites project-specific content.

**Core principle:** universal files converge to framework-current; project files are
reported, never auto-written. Every overwrite is gated behind a branch, a report, and an
explicit confirmation (ETHOS: one door at a time).

## When to Invoke

- A new framework version shipped and an initialized project should pull in the universal
  changes (new/updated skills, agents, commands, hooks, governance files).
- You are rolling a framework release out across several projects.

## How it works

Universal vs project files are defined by the framework's `TEMPLATE.md` manifest. The tool
compares each **universal** file framework-current vs project-current by byte content and
classifies it `identical` / `changed` / `added`. **Project** files (`CLAUDE.md`,
`README.md`, `CHANGELOG.md`, `.claude/memory/MEMORY.md`, `.claude/settings.json`, `docs/`)
are report-only — they diverged at `/init` and carry project-specific content, so the tool
never writes them. The machine-readable version anchor (`TEMPLATE_VERSION`) is itself a
universal file, so it updates automatically as a normal universal copy.

This is the automated path for the **Upgrading the framework** procedure in `README.md`;
that section's manual `git diff` steps remain the fallback when the script is unavailable.

## Input

`$ARGUMENTS` may contain the **project path** (default: the current directory) and the
`--apply` flag. The **framework root** defaults to this Melange checkout; if it is ambiguous
(you are running from inside a project, not the framework), ask the user for the framework
repo path rather than guessing.

## Process

1. **Locate roots.** Framework root = the Melange repo; project root = `$ARGUMENTS` path or
   cwd. Confirm both exist.
2. **Pre-flight gate (project side).** Confirm the project's working tree is clean (or have
   the user commit/stash their own work first), the `origin` remote is the expected project
   repo, and you are on the intended base branch. **Abort and ask** if the remote is
   unexpected — a wrong remote means a later push lands in the wrong repository.
3. **Branch.** Create an upgrade branch in the project, e.g.
   `git checkout -b melange/upgrade-v<version>`.
4. **Report first.** Run the script report-only:
   ```
   python <framework>/.claude/skills/upgrade/scripts/upgrade_sync.py \
       --framework <framework-root> --project <project-root>
   ```
   Present the `changed` / `added` universal lists and the `manual-merge` project-file list.
   Do **not** apply anything yet.
5. **Confirm, then apply.** After explicit user confirmation, re-run with `--apply`. The
   script copies only `changed`/`added` universal files; it writes no project file.
6. **Manual-merge pass.** For each `manual-merge` project file, show the framework-vs-project
   diff and hand-merge only the framework-side improvements that are project-agnostic (e.g.
   `.claude/settings.json` gaining a new `enabledMcpjsonServers` entry, or a `MEMORY.md`
   `Framework version` line bump). Never clobber project-specific content. Dispatch the diff
   analysis to an agent when it is more than a couple of files.
7. **Verify.** Run the project's own build/test (its `CLAUDE.md` Commands table) to confirm
   the upgrade did not break it. If those commands are undefined, skip with a note.
8. **Commit & PR.** Commit (Conventional Commits + co-author trailers), push, open a PR via
   the `github` MCP. The tool never pushes — git stays with this step.

## Rules

- Report before apply, always. Never run `--apply` before the report is shown and confirmed.
- The tool writes only universal files. Project files (`CLAUDE.md`/`README`/`settings`/
  `MEMORY.md`/`docs`) are merged by hand — never auto-written.
- The tool never runs git and never pushes. Branching, committing, and pushing are explicit
  human/PR steps.
- GitHub via the `github` MCP only — never the `gh` CLI. If a `mcp__github__*` call fails,
  surface the error and stop.
- Pre-flight the project remote before any apply/push; an unexpected `origin` aborts.
- Windows-safe: the script is stdlib-only; reverts use `git restore <file>`.
