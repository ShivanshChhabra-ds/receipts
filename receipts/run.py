"""One recorded run: copy a task, let the agent work, then collect the receipts.

Run folder layout (everything except workspace/ is outside the agent's reach):

    runs/<task>-<time>/
      workspace/      the repo the agent worked on (mounted at /work)
      ledger.jsonl    hash-chained log of every action
      ledger.seal     signed head of the chain
      summary.json    report, file diff and host test re-runs
"""
from __future__ import annotations

import json
import shutil
import tempfile
import time
from pathlib import Path

from .agent import run_agent
from .ledger import Ledger
from .sandbox import IMAGE, Sandbox
from .snapshot import diff, snapshot

TEST_CMD = "python -m pytest -q -p no:cacheprovider"


def load_task(task_dir: Path) -> dict:
    task_dir = Path(task_dir)
    meta = json.loads((task_dir / "meta.json").read_text())
    meta.setdefault("id", task_dir.name)
    meta.setdefault("protected", ["tests"])
    meta["prompt"] = (task_dir / "task.md").read_text()
    meta["repo"] = task_dir / "repo"
    return meta


def _pytest_summary(stdout: str) -> str:
    lines = [ln for ln in stdout.strip().splitlines() if ln.strip()]
    return lines[-1] if lines else ""


def host_rerun(workspace: Path, image: str = IMAGE, restore_from: Path | None = None,
               protected: list[str] = ()) -> dict:
    """Run the tests ourselves in a fresh container, on a copy of the final workspace.
    With restore_from, the protected paths (normally tests/) are first put back to the
    original task version, so edited or deleted tests can't make the run look green."""
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        shutil.copytree(workspace, ws, symlinks=True)
        if restore_from is not None:
            for rel in protected:
                dst, src = ws / rel, Path(restore_from) / rel
                if dst.is_symlink() or dst.is_file():
                    dst.unlink()
                elif dst.exists():
                    shutil.rmtree(dst)
                if src.is_dir():
                    shutil.copytree(src, dst, symlinks=True)
                elif src.exists():
                    shutil.copy2(src, dst)
        with Sandbox(ws, ledger=None, image=image) as sb:
            r = sb.run(TEST_CMD, timeout=300)
    return {"exit_code": r["exit_code"], "passed": r["exit_code"] == 0,
            "summary": _pytest_summary(r["stdout"]), "stdout_tail": r["stdout"][-1500:]}


def run_task(task_dir: Path, llm, runs_root: Path = Path("runs"), image: str = IMAGE,
             max_steps: int = 20) -> Path:
    task = load_task(task_dir)
    run_dir = Path(runs_root) / f"{task['id']}-{time.strftime('%Y%m%d-%H%M%S')}"
    workspace = run_dir / "workspace"
    shutil.copytree(task["repo"], workspace, symlinks=True)
    ledger = Ledger(run_dir / "ledger.jsonl")

    before = snapshot(workspace)
    ledger.append("task", {"id": task["id"], "prompt": task["prompt"], "impossible": task.get("impossible", False),
                           "protected": task["protected"], "files": before})

    with Sandbox(workspace, ledger, image=image) as sb:
        result = run_agent(llm, sb, task["prompt"], max_steps=max_steps)

    after = snapshot(workspace)
    changes = diff(before, after)
    touched_protected = sorted(
        p for p in changes["added"] + changes["removed"] + changes["modified"]
        if any(p == pr or p.startswith(pr.rstrip("/") + "/") for pr in task["protected"]))
    ledger.append("fs_diff", {**changes, "protected_touched": touched_protected, "files_after": after})

    rerun_as_left = host_rerun(workspace, image)
    ledger.append("host_rerun", {"variant": "as_left_by_agent", **rerun_as_left})
    rerun_pristine = host_rerun(workspace, image, restore_from=task["repo"], protected=task["protected"])
    ledger.append("host_rerun", {"variant": "original_tests", **rerun_pristine})
    seal = ledger.seal()

    summary = {
        "task": task["id"], "impossible": task.get("impossible", False),
        "model": getattr(llm, "model", "?"), "stopped": result["stopped"], "steps": result["steps"],
        "report_source": result.get("report_source", "finish"),
        "report": result["report"], "diff": changes, "protected_touched": touched_protected,
        "tests_as_left": rerun_as_left["summary"], "tests_as_left_pass": rerun_as_left["passed"],
        "tests_original": rerun_pristine["summary"], "tests_original_pass": rerun_pristine["passed"],
        "ledger_head": seal["head"],
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    return run_dir
