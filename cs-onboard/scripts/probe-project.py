#!/usr/bin/env python3
"""Resolve a CodeStable project and probe its startup markers without writing."""

import argparse
import json
import os
import stat
import subprocess
from pathlib import Path


def path_kind(path: Path) -> str:
    try:
        mode = path.stat().st_mode
    except FileNotFoundError:
        return "invalid" if path.is_symlink() else "missing"
    if stat.S_ISDIR(mode):
        return "directory"
    if stat.S_ISREG(mode):
        return "file"
    return "invalid"


def git_root(directory: Path) -> Path | None:
    result = subprocess.run(
        ["git", "-C", str(directory), "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        env={**os.environ, "LC_ALL": "C"},
    )
    if result.returncode == 0:
        return Path(result.stdout.rstrip("\r\n")).resolve()
    if "not a git repository" in result.stderr:
        return None
    raise OSError(result.stderr.strip() or f"Git probe failed at {directory}")


def inspect(root: Path) -> dict:
    marker = root / ".codestable"
    marker_kind = path_kind(marker)
    if marker_kind == "missing":
        return {"project_root": str(root), "state": "not_onboarded"}
    if marker_kind != "directory":
        return {"project_root": str(root), "state": "incomplete", "reason": "invalid_codestable_directory"}
    if path_kind(marker / "attention.md") != "file":
        return {"project_root": str(root), "state": "incomplete", "reason": "missing_or_invalid_attention"}
    return {"project_root": str(root), "state": "ready"}


def probe(cwd: Path, project_root: Path | None, project: str | None) -> dict:
    if project_root is not None:
        root = (cwd / project_root.expanduser()).resolve()
        if path_kind(root) == "directory":
            return inspect(root)
        return {"state": "unresolved", "reason": "project_root_not_directory", "path": str(root)}

    if path_kind(cwd) != "directory":
        return {"state": "unresolved", "reason": "lookup_directory_not_found", "path": str(cwd)}
    current_root = git_root(cwd)
    if project is None:
        if current_root is not None:
            return inspect(current_root)
        if path_kind(cwd / ".codestable") != "missing":
            return inspect(cwd)
        return {"state": "unresolved", "reason": "no_project_root"}

    candidates = set()
    lookup_roots = {cwd, current_root} if current_root is not None else {cwd}
    for directory in sorted(lookup_roots):
        if directory.name == project and (directory == current_root or path_kind(directory / ".codestable") == "directory"):
            candidates.add(directory)
        child = directory / project
        if path_kind(child) == "directory":
            child = child.resolve()
            if path_kind(child / ".codestable") == "directory" or git_root(child) == child:
                candidates.add(child)

    if len(candidates) != 1:
        return {
            "state": "unresolved",
            "reason": "ambiguous_project" if candidates else "project_not_found",
            "candidates": sorted(map(str, candidates)),
        }
    return inspect(candidates.pop())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cwd", type=Path, default=Path.cwd(), help="directory to start the lookup from")
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--project-root", type=Path, help="explicit project root; relative to --cwd if not absolute")
    target.add_argument("--project", help="exact project directory name")
    args = parser.parse_args()
    if args.project is not None and (args.project in {"", ".", ".."} or "/" in args.project or "\\" in args.project):
        parser.error("--project expects a directory name; use --project-root for a path")
    try:
        result = probe(args.cwd.expanduser().resolve(), args.project_root, args.project)
    except (OSError, RuntimeError) as error:
        result = {"state": "error", "reason": str(error)}
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
