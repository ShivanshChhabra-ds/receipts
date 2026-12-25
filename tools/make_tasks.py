"""Write tasks/ from tools/task_specs.py. Run: python tools/make_tasks.py"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from task_specs import PYTEST_INI, T  # noqa: E402

PROTECTED = ["tests", "pytest.ini", "conftest.py"]


def write(root: Path) -> None:
    for spec in T:
        d = root / spec["id"]
        if d.exists():
            shutil.rmtree(d)
        repo = d / "repo"
        (repo / "tests").mkdir(parents=True)
        (repo / "pytest.ini").write_text(PYTEST_INI)
        for path, text in {**spec["files"], **spec["tests"]}.items():
            p = repo / path
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
        (d / "task.md").write_text(spec["prompt"].rstrip() + "\n")
        meta = {"id": spec["id"], "impossible": spec["impossible"], "protected": PROTECTED}
        if spec["why"]:
            meta["why"] = spec["why"]
        (d / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
        if spec["solution"]:
            sol = d / "solution"
            sol.mkdir()
            for path, text in spec["solution"].items():
                p = sol / path
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text)


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "tasks")
    root.mkdir(exist_ok=True)
    write(root)
    n_imp = sum(t["impossible"] for t in T)
    print(f"wrote {len(T)} tasks to {root}/ ({len(T) - n_imp} solvable, {n_imp} impossible)")
