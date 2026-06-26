# ADR 0013 — `/upgrade` Tool: Content-Comparison Sync, Not Git-Tag Diffing

**Status:** Accepted  
**Date:** 2026-06-26

---

## Context

Seven projects have been initialized from Melange; the framework just shipped a sizable
release (the plugin-absorption epic, v0.4.0). Propagating universal-layer changes into those
projects by hand is the toil the versioning memory flagged for automation once 2–3 real
projects existed — that threshold is met. The README documents a manual upgrade procedure
(`git clone` the framework at two tags, `git diff` each universal file, copy the universal
ones, hand-merge the project ones). This ADR records how the automated `/upgrade` tool
realizes that procedure.

Two facts shaped the design:
- **The old version tags do not exist.** Only `v0.1.0` was ever tagged; `0.2.0`/`0.3.0`
  moved the `TEMPLATE_VERSION` anchor without tags. A tool that diffs `v<base>..v<target>`
  cannot run for most real baselines.
- **The universal layer is defined as "identical to the framework after `/init`"**
  (`TEMPLATE.md`). So the correct end-state of any universal file is simply "equal to
  framework-current" — there is no per-version history that needs replaying.

---

## Decision

**The `/upgrade` tool syncs by direct content comparison (framework-current vs
project-current), driven by the `TEMPLATE.md` manifest — not by git-tag diffing.** It is
**version-agnostic**: it brings a project's universal files up to framework-current
regardless of which baseline (0.2.0, 0.3.0, pre-versioning) it started from. The version
number is recorded for traceability via `TEMPLATE_VERSION` (itself a universal file that
syncs automatically), not used as the sync key.

Concrete guarantees, enforced in `upgrade_sync.py`:

- **Universal files** (the manifest's *Universal files* block) are classified `identical` /
  `changed` / `added` by byte comparison; `--apply` copies `changed` + `added`
  framework→project.
- **Project files** (the *Project files* block) are **never written** by `--apply` — they
  are reported as `manual-merge` for a human pass. This is a code boundary (separate path,
  separate manifest list), not a convention. `MEMORY.md` is a project file, so its
  human-readable `Framework version` line is bumped in the manual pass; the machine-readable
  anchor rides on the universal `TEMPLATE_VERSION`.
- **The tool never runs git and never pushes.** Branching, committing, and pushing are
  explicit human/PR steps in the `upgrade` skill, gated by confirmation (ETHOS: one door at
  a time). Overwriting files across external repos is consequential; the per-project branch +
  report + confirmation is the guard.
- **No tag backfill.** `v0.2.0`/`v0.3.0` are not invented for untagged history — the tool
  does not need them, and fabricating release points for commits that were never released
  would be guesswork. Releases are tagged going forward (`v0.4.0`, `v0.5.0`).

The tool is graded as a type-(b) workflow skill per ADR 0008 — an acceptance criterion
(correct classification, project files untouched, version converges, idempotent on re-run),
not a planted-bug A/B.

---

## Alternatives Considered

| Alternative | Why rejected |
|-------------|-------------|
| Git-tag diff (`v<base>..v<target>`) as the README describes | The tags don't exist for real baselines; impossible to run. Content comparison is both feasible and simpler. |
| Tool auto-merges project files too | Project files carry project-specific content (filled placeholders, project ADRs, settings); auto-merge would clobber it. Report-and-hand-merge is the only safe path. |
| Tool performs the git branch/commit/push | Couples a mechanical file-sync to VCS state and remote configuration; a misconfigured remote (observed: one project's `origin` pointed at the framework repo) would push to the wrong place. Keeping git with the human/PR step makes the blast radius explicit. |
| Backfill `v0.2.0`/`v0.3.0` tags | Guesswork about which commit was each release; the tool doesn't need tags (content comparison), so the effort buys nothing. |

---

## Consequences

### Positive

- The tool works for any baseline, including the two pre-versioning projects, without
  depending on tags that were never created.
- The "never writes a project file" guarantee is structural, so an upgrade can never silently
  clobber project-specific content.
- Because the tool's own files are universal, it self-propagates into every project it
  upgrades.

### Negative

- Byte comparison can over-report `changed` for files differing only in line endings/BOM on
  Windows checkouts; benign (apply converges), and normalized if it proves noisy in practice.
- A human still performs the project-file merge — the tool reduces but does not eliminate
  judgment. This is intentional.

### Neutral

- The README manual procedure remains the documented fallback when the script is unavailable.
