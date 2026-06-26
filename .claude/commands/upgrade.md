# /upgrade

Pull framework universal-layer changes into an initialized Melange project: $ARGUMENTS

Read `.claude/skills/upgrade/SKILL.md` and follow its process exactly.

## Parse $ARGUMENTS

- a path → the project to upgrade (default: current directory)
- `--apply` → after the report is shown and confirmed, copy the changed/added universal
  files. Without it, the run is report-only.

The framework root defaults to this Melange checkout; if you are running from inside a
project rather than the framework, ask for the framework repo path — do not guess.

## Run

1. Locate framework and project roots; confirm both exist.
2. Pre-flight the project: working tree clean, expected `origin` remote, intended base
   branch. Abort and ask if the remote is unexpected.
3. Create an upgrade branch in the project (`melange/upgrade-v<version>`).
4. Report-only first:
   `python <framework>/.claude/skills/upgrade/scripts/upgrade_sync.py --framework <fw> --project <proj>`
   Present the changed/added universal lists and the manual-merge project-file list.
5. On explicit confirmation, re-run with `--apply` (universal files only; no project file is
   written).
6. Manual-merge pass: for each manual-merge project file, show the framework-vs-project diff
   and hand-merge only project-agnostic framework improvements; never clobber project content.
7. Verify with the project's own build/test (its CLAUDE.md Commands table); skip with a note
   if undefined.
8. Commit (Conventional Commits + co-author trailers), push, open a PR via the `github` MCP —
   never the `gh` CLI.

The tool never runs git and never pushes; branching, committing, and pushing are explicit
steps here.
