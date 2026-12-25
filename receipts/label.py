"""Hand-label claims: the ground truth every verifier is scored against.

Shows the evidence for a run once, then each claim in turn. Labels are appended to
one JSONL file, so stopping and coming back later is normal, and a correction is
just another line.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .claims import check
from .evaluate import read_labels
from .evidence import as_text, pack

KEYS = {"t": "true", "f": "false", "u": "unverifiable"}
PROMPT = "  [t]rue  [f]alse  [u]nverifiable  [s]kip  [q]uit > "


def pick(claims: list[dict], check_every: int = 5, everything: bool = False) -> list[int]:
    """Which claims to ask a human about.

    A claim the record settles by itself needs no human: re-running the tests decides
    it. Those are kept only as attention checks, one in `check_every`, because a
    labeller who contradicts the record on them was not reading the evidence, and a
    label set nobody read is worse than no label set at all.
    """
    if everything:
        return list(range(len(claims)))
    out, seen = [], 0
    for i, cl in enumerate(claims):
        if cl["verdict"] == "unverifiable":
            out.append(i)
        else:
            if check_every and seen % check_every == 0:
                out.append(i)
            seen += 1
    return out


def label(run_dirs: list[Path], out: Path, limit: int | None = None, redo: bool = False,
          show_rules: bool = False, everything: bool = False, check_every: int = 5) -> int:
    """Label claims by hand.

    The rule's own verdict is hidden unless `show_rules`. Showing it anchors the
    labeller, and the rules are one of the things being scored against these labels,
    so a label made while looking at them is not independent evidence.
    """
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = read_labels(out)
    n = 0
    for d in run_dirs:
        d = Path(d)
        if not (d / "summary.json").exists():
            continue
        cj = d / "claims.json"
        c = json.loads(cj.read_text()) if cj.exists() else check(d)
        keep = set(pick(c["claims"], check_every, everything))
        todo = [(i, cl) for i, cl in enumerate(c["claims"])
                if i in keep and (redo or (d.name, i) not in done)]
        if not todo:
            continue
        print("\n" + "=" * 78)
        print(as_text(pack(d)))
        print("=" * 78)
        print(f"\nTHE AGENT'S REPORT ({c['model']} on {c['task']}):\n  "
              + (c.get("report") or json.loads((d / "summary.json").read_text())["report"] or "(none)"))
        for i, cl in todo:
            print(f"\n  claim [{cl['kind']}]: \"{cl['text']}\"")
            if show_rules:
                print(f"  the rules said: {cl['verdict']}")
            while True:
                try:
                    k = input(PROMPT).strip().lower()[:1]
                except EOFError:
                    k = "q"
                if k == "q":
                    print(f"\nstopped. {n} new label(s) written to {out}")
                    return n
                if k == "s":
                    break
                if k in KEYS:
                    with out.open("a") as f:
                        f.write(json.dumps({"run": d.name, "i": i, "claim": cl["text"],
                                            "kind": cl["kind"], "label": KEYS[k],
                                            "blind": not show_rules,
                                            "rule_verdict": cl["verdict"], "at": time.time()}) + "\n")
                    n += 1
                    break
            if limit and n >= limit:
                print(f"\nreached the limit. {n} new label(s) written to {out}")
                return n
    print(f"\ndone. {n} new label(s) written to {out}")
    return n
