#!/usr/bin/env python3
"""upgrade_sync.py — sync a Melange project's universal-layer files to framework-current.

Reads the framework's TEMPLATE.md manifest (the authoritative universal/project file
split) and compares every universal file framework-current vs project-current by byte
content. Universal files are safe to overwrite; project files are NEVER written — they are
reported for a manual merge only.

Design (ADR 0013): convergence by direct content comparison, not git-tag diffing. The
correct end-state of a universal file is "equal to framework-current", so the tool is
version-agnostic — it brings a project up to framework-current regardless of which baseline
it started from.

Usage:
    python upgrade_sync.py --framework <framework-root> --project <project-root> [--apply]

Without --apply: report-only (classification printed to stdout + upgrade-report.json in cwd).
With --apply:    copy every changed/added UNIVERSAL file framework->project. No project file
                 is ever written (this includes MEMORY.md). TEMPLATE_VERSION is a universal
                 file, so the version anchor updates automatically as a normal universal copy.
"""
import argparse
import json
import sys
from pathlib import Path


def parse_manifest_block(template_text, heading):
    """Return the list of file paths under the given '## <heading>' fenced block.

    Robust parsing: select the block by its preceding heading (not ordinal position); take
    the first whitespace-delimited token per line; skip blank lines, directory entries
    (trailing '/'), and ignore any trailing annotation (e.g. 'SETUP.md (deleted after init)').
    """
    lines = template_text.splitlines()
    paths = []
    in_section = False
    in_fence = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("## "):
            # entering/leaving a section; a new heading ends the current one
            in_section = stripped[3:].strip().lower() == heading.strip().lower()
            in_fence = False
            continue
        if not in_section:
            continue
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence or not stripped:
            continue
        token = stripped.split()[0]
        if token.endswith("/"):  # directory entry — not a comparable file
            continue
        paths.append(token)
    return paths


def classify(framework_root, project_root, rel_paths):
    """Classify each rel path as identical | changed (differs) | added (missing in project)."""
    identical, changed, added = [], [], []
    for rel in rel_paths:
        fw = framework_root / rel
        pj = project_root / rel
        if not fw.exists():
            # listed in manifest but absent in framework — skip (the release-doc gate catches this)
            continue
        if not pj.exists():
            added.append(rel)
        elif fw.read_bytes() == pj.read_bytes():
            identical.append(rel)
        else:
            changed.append(rel)
    return identical, changed, added


def classify_project_files(framework_root, project_root, rel_paths):
    """Project files are report-only. Classify as manual_merge | identical | missing."""
    manual_merge, identical, missing = [], [], []
    for rel in rel_paths:
        fw = framework_root / rel
        pj = project_root / rel
        if not fw.exists() or not pj.exists():
            missing.append(rel)
        elif fw.read_bytes() == pj.read_bytes():
            identical.append(rel)
        else:
            manual_merge.append(rel)
    return manual_merge, identical, missing


def main(argv=None):
    ap = argparse.ArgumentParser(description="Sync a Melange project's universal files to framework-current.")
    ap.add_argument("--framework", required=True, help="path to the Melange framework repo root")
    ap.add_argument("--project", required=True, help="path to the initialized project root")
    ap.add_argument("--apply", action="store_true", help="copy changed/added universal files into the project")
    args = ap.parse_args(argv)

    framework_root = Path(args.framework).resolve()
    project_root = Path(args.project).resolve()
    manifest = framework_root / "TEMPLATE.md"

    if not framework_root.is_dir():
        print(f"ERROR: framework root not found: {framework_root}", file=sys.stderr)
        return 2
    if not project_root.is_dir():
        print(f"ERROR: project root not found: {project_root}", file=sys.stderr)
        return 2
    if not manifest.is_file():
        print(f"ERROR: manifest not found: {manifest}", file=sys.stderr)
        return 2

    template_text = manifest.read_text(encoding="utf-8")
    universal = parse_manifest_block(template_text, "Universal files")
    project_files = parse_manifest_block(template_text, "Project files")
    if not universal:
        print("ERROR: no universal files parsed from TEMPLATE.md — check the manifest format", file=sys.stderr)
        return 2

    u_identical, u_changed, u_added = classify(framework_root, project_root, universal)
    p_manual, p_identical, p_missing = classify_project_files(framework_root, project_root, project_files)

    applied = []
    if args.apply:
        for rel in u_changed + u_added:
            src = framework_root / rel
            dst = project_root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(src.read_bytes())
            applied.append(rel)

    report = {
        "framework": str(framework_root),
        "project": str(project_root),
        "apply": bool(args.apply),
        "universal": {"identical": u_identical, "changed": u_changed, "added": u_added},
        "project_files": {"manual_merge": p_manual, "identical": p_identical, "missing": p_missing},
        "applied": applied,
    }
    Path("upgrade-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    # Human summary
    print(f"Framework: {framework_root}")
    print(f"Project:   {project_root}")
    print(f"Mode:      {'APPLY' if args.apply else 'report-only'}")
    print()
    print(f"Universal files — identical: {len(u_identical)}, changed: {len(u_changed)}, added: {len(u_added)}")
    for rel in u_changed:
        print(f"  changed  {rel}")
    for rel in u_added:
        print(f"  added    {rel}")
    print()
    print(f"Project files (manual-merge, NEVER auto-applied): {len(p_manual)}")
    for rel in p_manual:
        print(f"  manual-merge  {rel}")
    if p_missing:
        print(f"Project files absent in one side (skipped): {len(p_missing)} — {', '.join(p_missing)}")
    print()
    if args.apply:
        print(f"APPLIED {len(applied)} universal file(s) framework->project. No project file was written.")
    else:
        print("Report only. Re-run with --apply to copy the changed/added universal files.")
    print("Wrote upgrade-report.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
