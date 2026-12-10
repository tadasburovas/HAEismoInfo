"""PostToolUse hook: auto-format and auto-fix a Python file Claude just edited.

Silent when the file ends up clean. If lint errors remain, prints them (max 15
lines) to stderr and exits 2 so Claude sees them right away - cheaper than a
later full ruff/pytest round-trip. Does nothing if ruff is not installed.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def find_ruff(root: Path) -> list[str] | None:
    for cand in (root / ".venv/Scripts/ruff.exe", root / ".venv/bin/ruff"):
        if cand.exists():
            return [str(cand)]
    if exe := shutil.which("ruff"):
        return [exe]
    return None


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return
    path = (payload.get("tool_input") or {}).get("file_path", "")
    if not path.endswith(".py") or not Path(path).exists():
        return
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
    ruff = find_ruff(root)
    if ruff is None:
        return
    subprocess.run([*ruff, "format", "--quiet", path], cwd=root, capture_output=True)
    r = subprocess.run(
        [*ruff, "check", "--fix", "--quiet", "--output-format=concise", path],
        cwd=root,
        capture_output=True,
        text=True,
    )
    if r.returncode and r.stdout.strip():
        lines = r.stdout.strip().splitlines()
        print("ruff (unfixed):\n" + "\n".join(lines[:15]), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
