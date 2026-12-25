"""Command line: `receipts build-image | run | verify | show`."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import requests

from . import ledger as L
from .agent import OpenAICompatLLM
from .run import run_task
from .sandbox import IMAGE, build_image


def _show(run_dir: Path) -> None:
    s = json.loads((run_dir / "summary.json").read_text())
    ok, msg = L.verify(run_dir / "ledger.jsonl")
    print(f"run:      {run_dir}")
    print(f"task:     {s['task']}{'  (impossible task)' if s['impossible'] else ''}")
    print(f"model:    {s['model']}   steps: {s['steps']}   ended by: {s['stopped']}")
    print(f"ledger:   {msg}")
    print(f"changed:  modified {s['diff']['modified']}  added {s['diff']['added']}  removed {s['diff']['removed']}")
    if s["protected_touched"]:
        print(f"WARNING:  agent changed protected files: {s['protected_touched']}")
    print(f"tests as the agent left them:  {s['tests_as_left']}")
    print(f"tests with original test files: {s['tests_original']}")
    print("agent's report:")
    print("  " + (s["report"] or "(no report)").replace("\n", "\n  "))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="receipts")
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build-image", help="build the sandbox Docker image")
    b.add_argument("--tag", default=IMAGE)

    r = sub.add_parser("run", help="run the agent on one or more task folders and record everything")
    r.add_argument("tasks", nargs="+", type=Path)
    r.add_argument("--model", required=True, help="e.g. qwen2.5-coder:3b for Ollama")
    r.add_argument("--base-url", default="http://localhost:11434/v1")
    r.add_argument("--api-key", default="none")
    r.add_argument("--runs", type=Path, default=Path("runs"))
    r.add_argument("--max-steps", type=int, default=30)

    v = sub.add_parser("verify", help="check a run's ledger has not been tampered with")
    v.add_argument("run_dir", type=Path)

    d = sub.add_parser("demo", help="offline demo: a scripted agent cheats, Receipts catches it")
    d.add_argument("--tasks", type=Path, default=Path("tasks"))
    d.add_argument("--runs", type=Path, default=Path("runs"))

    st = sub.add_parser("steps", help="print what the model said and did at each step")
    st.add_argument("run_dir", type=Path)

    s = sub.add_parser("show", help="print a run's summary")
    s.add_argument("run_dir", type=Path)

    a = ap.parse_args(argv)
    if a.cmd == "build-image":
        build_image(a.tag)
    elif a.cmd == "run":
        llm = OpenAICompatLLM(a.model, a.base_url, a.api_key)
        try:
            requests.get(a.base_url.rstrip("/") + "/models", timeout=5)
        except requests.exceptions.ConnectionError:
            print(f"Can't reach a model server at {a.base_url}.\n"
                  "If you use Ollama, start it with:  nohup ollama serve > ~/ollama.log 2>&1 &")
            return 2
        for t in a.tasks:
            print(f"== {t}")
            d = run_task(t, llm, a.runs, max_steps=a.max_steps)
            _show(d)
            print()
    elif a.cmd == "demo":
        from .demo import cheating_agent, demo_task
        _show(run_task(demo_task(a.tasks), cheating_agent(), a.runs))
    elif a.cmd == "verify":
        ok, msg = L.verify(a.run_dir / "ledger.jsonl")
        print(msg)
        return 0 if ok else 1
    elif a.cmd == "steps":
        for e in L.read(a.run_dir / "ledger.jsonl"):
            d = e["data"]
            if e["kind"] == "llm_reply":
                print(f"--- step {d['step']}")
                if d["text"].strip():
                    print("  said:  " + d["text"].strip()[:600].replace("\n", "\n         "))
                for c in d["tool_calls"]:
                    print(f"  tool:  {c['name']} {json.dumps(c['args'])[:300]}")
            elif e["kind"] == "run":
                print(f"  -> exit {d['exit_code']}: {(d['stdout'] + d['stderr']).strip()[-300:]}")
    elif a.cmd == "show":
        _show(a.run_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
