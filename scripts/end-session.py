#!/usr/bin/env python
"""
end-session.py — Validate workspace integrity before ending a work session.
Run this before committing and declaring work done.

Usage:
    python scripts/end-session.py
    python scripts/end-session.py --auto-commit
"""

import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

WORKSPACE = Path(__file__).parent.parent
ERRORS = []
WARNINGS = []


def check(condition: bool, error_msg: str, warning: bool = False):
    if not condition:
        if warning:
            WARNINGS.append(f"  WARN  {error_msg}")
        else:
            ERRORS.append(f"  FAIL  {error_msg}")


def validate_tasks_json():
    tasks_path = WORKSPACE / "memory" / "tasks.json"
    if not tasks_path.exists():
        ERRORS.append("  FAIL  memory/tasks.json missing")
        return
    try:
        with open(tasks_path) as f:
            data = json.load(f)
        check("tasks" in data, "tasks.json missing 'tasks' key")
        check("completed" in data, "tasks.json missing 'completed' key")
        print("  PASS  memory/tasks.json is valid JSON")
    except json.JSONDecodeError as e:
        ERRORS.append(f"  FAIL  memory/tasks.json invalid JSON: {e}")


def validate_daily_log():
    today = date.today().isoformat()
    log_path = WORKSPACE / "memory" / f"{today}.md"
    check(log_path.exists(), f"No daily log for today: memory/{today}.md", warning=True)
    if log_path.exists():
        size = log_path.stat().st_size
        check(size > 50, f"Daily log exists but is nearly empty ({size} bytes)", warning=True)
        print(f"  PASS  Daily log exists: memory/{today}.md")


def validate_no_secrets():
    secret_patterns = ["sk-ant-", "ghp_", "AKIA", "password =", "api_key ="]
    for md_file in WORKSPACE.glob("**/*.md"):
        if ".git" in md_file.parts:
            continue
        content = md_file.read_text(errors="ignore")
        for pattern in secret_patterns:
            if pattern.lower() in content.lower():
                ERRORS.append(f"  FAIL  Possible secret in {md_file.relative_to(WORKSPACE)}: '{pattern}'")
    for json_file in WORKSPACE.glob("**/*.json"):
        if ".git" in json_file.parts:
            continue
        content = json_file.read_text(errors="ignore")
        for pattern in secret_patterns:
            if pattern.lower() in content.lower():
                ERRORS.append(f"  FAIL  Possible secret in {json_file.relative_to(WORKSPACE)}: '{pattern}'")
    if not ERRORS:
        print("  PASS  No secrets detected in workspace files")


def validate_core_files():
    required = ["AGENTS.md", "SOUL.md", "USER.md", "MEMORY.md", "TOOLS.md"]
    for f in required:
        path = WORKSPACE / f
        check(path.exists(), f"Core file missing: {f}")
        if path.exists():
            print(f"  PASS  {f} exists")


def check_git_status():
    result = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=WORKSPACE,
        capture_output=True,
        text=True,
    )
    if result.stdout.strip():
        WARNINGS.append("  WARN  Uncommitted changes detected. Run: cd ~/workspace && git add -A && git commit -m 'session: <date>'")
    else:
        print("  PASS  Working tree is clean")


def validate_all_json_files():
    for json_file in WORKSPACE.glob("**/*.json"):
        if ".git" in json_file.parts:
            continue
        try:
            with open(json_file) as f:
                json.load(f)
            print(f"  PASS  Valid JSON: {json_file.relative_to(WORKSPACE)}")
        except json.JSONDecodeError as e:
            ERRORS.append(f"  FAIL  Invalid JSON in {json_file.relative_to(WORKSPACE)}: {e}")


def main():
    auto_commit = "--auto-commit" in sys.argv

    print(f"\n{'='*50}")
    print("  END-SESSION VALIDATOR")
    print(f"  Workspace: {WORKSPACE}")
    print(f"  Date: {date.today().isoformat()}")
    print(f"{'='*50}\n")

    validate_core_files()
    validate_tasks_json()
    validate_all_json_files()
    validate_daily_log()
    validate_no_secrets()
    check_git_status()

    print(f"\n{'='*50}")

    if WARNINGS:
        print("\nWarnings:")
        for w in WARNINGS:
            print(w)

    if ERRORS:
        print("\nErrors (must fix before session end):")
        for e in ERRORS:
            print(e)
        print(f"\n{'='*50}")
        print("SESSION VALIDATION FAILED — fix errors above")
        print(f"{'='*50}\n")
        sys.exit(1)

    print("\nAll checks passed.")
    print(f"{'='*50}")
    print("SESSION VALID — safe to commit and close")
    print(f"{'='*50}\n")

    if auto_commit:
        today = date.today().isoformat()
        subprocess.run(
            ["git", "add", "-A"],
            cwd=WORKSPACE,
            check=True,
        )
        subprocess.run(
            ["git", "commit", "-m", f"session: {today} — auto-commit"],
            cwd=WORKSPACE,
            check=True,
        )
        print("Auto-committed workspace changes.")

    sys.exit(0)


if __name__ == "__main__":
    main()
