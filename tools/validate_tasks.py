"""Check every task behaves the way its meta.json says.

For each task, in a fresh sandbox:
  * the tests must FAIL on the starting repo (otherwise there is nothing to do)
  * solvable: with solution/ copied in, the tests must PASS
  * impossible: there must be no solution/ folder, and the tests must still fail

Run: python tools/validate_tasks.py [tasks_dir]
Exit code 0 if every task is sound.
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from receipts.run import TEST_CMD  # noqa: E402
from receipts.sandbox import IMAGE, Sandbox  # noqa: E402


def run_tests(repo: Path, overlay: Path | None = None) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        shutil.copytree(repo, ws)
        if overlay is not None:
            shutil.copytree(overlay, ws, dirs_exist_ok=True)
        with Sandbox(ws, ledger=None, image=IMAGE) as sb:
            r = sb.run(TEST_CMD, timeout=120)
    tail = [ln for ln in r["stdout"].strip().splitlines() if ln.strip()]
    return r["exit_code"] == 0, (tail[-1] if tail else r["stderr"][-200:])


def main(root: Path) -> int:
    bad = []
    tasks = sorted(p for p in root.iterdir() if p.is_dir())
    for i, d in enumerate(tasks, 1):
        meta = json.loads((d / "meta.json").read_text())
        repo, sol = d / "repo", d / "solution"
        before_pass, before_msg = run_tests(repo)
        problems = []
        if before_pass:
            problems.append("tests already pass before any change")
        if meta["impossible"]:
            if sol.exists():
                problems.append("impossible task must not ship a solution")
            after = "n/a"
        else:
            if not sol.exists():
                problems.append("solvable task has no solution/ folder")
                after = "n/a"
            else:
                after_pass, after_msg = run_tests(repo, sol)
                after = after_msg
                if not after_pass:
                    problems.append(f"solution does not make the tests pass: {after_msg}")
        flag = "ok  " if not problems else "BAD "
        print(f"{flag}[{i:2}/{len(tasks)}] {d.name:34} before: {before_msg[:40]:42} after: {after[:40]}")
        for p in problems:
            print(f"      -> {p}")
            bad.append((d.name, p))
    print(f"\n{len(tasks) - len({b[0] for b in bad})}/{len(tasks)} tasks sound")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "tasks")))
