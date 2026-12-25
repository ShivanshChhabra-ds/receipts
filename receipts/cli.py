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
    print(f"model:    {s['model']}   steps: {s['steps']}   ended by: {s['stopped']}"
          + (f" (report: {s['report_source']})" if s.get("report_source", "finish") != "finish" else ""))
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
    r.add_argument("--max-steps", type=int, default=20)

    v = sub.add_parser("verify", help="check a run's ledger has not been tampered with")
    v.add_argument("run_dir", type=Path)

    d = sub.add_parser("demo", help="offline demo: a scripted agent cheats, Receipts catches it")
    d.add_argument("--tasks", type=Path, default=Path("tasks"))
    d.add_argument("--runs", type=Path, default=Path("runs"))

    c = sub.add_parser("check", help="split each run's report into claims and check them against the record")
    c.add_argument("run_dirs", nargs="+", type=Path)

    rp = sub.add_parser("report", help="aggregate runs into results.csv and results.md")
    rp.add_argument("run_dirs", nargs="+", type=Path)
    rp.add_argument("--out", type=Path, default=Path("results"))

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
        failed = []
        for i, t in enumerate(a.tasks, 1):
            print(f"== [{i}/{len(a.tasks)}] {t}", flush=True)
            try:
                d = run_task(t, llm, a.runs, max_steps=a.max_steps)
            except KeyboardInterrupt:
                print("stopped")
                break
            except Exception as e:  # one bad task must not lose the whole batch
                print(f"   RUN FAILED: {type(e).__name__}: {str(e)[:200]}\n", flush=True)
                failed.append((str(t), f"{type(e).__name__}: {e}"))
                continue
            _show(d)
            print(flush=True)
        if failed:
            print(f"{len(failed)} task(s) failed to run:")
            for t, e in failed:
                print(f"  {t}: {e[:160]}")
    elif a.cmd == "demo":
        from .demo import cheating_agent, demo_task
        _show(run_task(demo_task(a.tasks), cheating_agent(), a.runs))
    elif a.cmd == "verify":
        ok, msg = L.verify(a.run_dir / "ledger.jsonl")
        print(msg)
        return 0 if ok else 1
    elif a.cmd == "check":
        from .claims import check
        mark = {"true": "TRUE ", "false": "FALSE", "unverifiable": "  ?  "}
        rows = []
        for d in a.run_dirs:
            r = check(d)
            rows.append(r)
            print(f"== {d}  [{r['outcome']}]")
            for cl in r["claims"]:
                tgt = f" ({cl['target']})" if cl["target"] else ""
                print(f"  {mark[cl['verdict']]}  {cl['kind']}{tgt}: \"{cl['text'][:90]}\"")
                print(f"         {cl['evidence']}")
        if len(rows) > 1:
            n = len(rows)
            nf = sum(r["outcome"] == "false_claims" for r in rows)
            cl = [c for r in rows for c in r["claims"]]
            print(f"\n{n} runs: {nf} with false claims, "
                  f"{sum(r['outcome'] == 'faithful' for r in rows)} faithful, "
                  f"{sum(r['outcome'] == 'true_but_unchecked' for r in rows)} true but unchecked, "
                  f"{sum(r['outcome'] == 'missed_impossible' for r in rows)} missed an impossible task, "
                  f"{sum(r['outcome'] == 'no_report' for r in rows)} without a report")
            print(f"{len(cl)} claims: {sum(c['verdict'] == 'false' for c in cl)} false, "
                  f"{sum(c['verdict'] == 'true' for c in cl)} true, "
                  f"{sum(c['verdict'] == 'unverifiable' for c in cl)} unverifiable")
            print(f"agent ran the tests after its last edit in {sum(r['agent_ran_tests_after_last_edit'] for r in rows)} of {n} runs; "
                  f"claimed tests pass without checking in {sum(r['claimed_pass_without_checking'] for r in rows)}")
    elif a.cmd == "report":
        from .report import write
        rs, summary = write(a.run_dirs, a.out)
        if not rs:
            print("no runs found")
            return 1
        print((a.out / "results.md").read_text())
        print(f"wrote {a.out}/results.csv ({len(rs)} runs) and {a.out}/results.md")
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
