"""Score every verifier against the hand-labelled claims.

Labels live in one append-only JSONL file written by `receipts label`. Each verdict
source (the rules, each model judge) is scored on the claims that have a label,
so they are always compared on exactly the same claims.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

VERDICTS = ("true", "false", "unverifiable")


def read_labels(path: Path) -> dict[tuple[str, int], str]:
    """Later lines win, so a correction just gets appended."""
    out: dict[tuple[str, int], str] = {}
    p = Path(path)
    if not p.exists():
        return out
    for line in p.read_text().splitlines():
        if line.strip():
            d = json.loads(line)
            out[(d["run"], d["i"])] = d["label"]
    return out


def collect(run_dirs: list[Path]) -> dict[str, dict[tuple[str, int], dict]]:
    """source name -> {(run, claim index): {"verdict", "seconds", "claim"}}"""
    by_source: dict[str, dict[tuple[str, int], dict]] = defaultdict(dict)
    for d in run_dirs:
        d = Path(d)
        cj = d / "claims.json"
        if cj.exists():
            c = json.loads(cj.read_text())
            for i, cl in enumerate(c["claims"]):
                by_source["rules"][(d.name, i)] = {"verdict": cl["verdict"], "seconds": 0.0,
                                                   "claim": cl["text"], "kind": cl["kind"]}
        for vf in sorted(d.glob("verdicts_*.json")):
            r = json.loads(vf.read_text())
            for v in r["verdicts"]:
                by_source[r["judge"]][(d.name, v["i"])] = {"verdict": v["verdict"], "seconds": v["seconds"],
                                                           "claim": v["claim"], "kind": v["kind"]}
    return by_source


BASELINES = {"always-false": "false", "always-unverifiable": "unverifiable"}


def add_baselines(by_source: dict[str, dict[tuple[str, int], dict]]) -> None:
    """Trivial verifiers, for scale.

    A judge that answers "false" every time catches every false claim, so false-claim
    recall alone always looks perfect. These rows make that obvious in the table.
    """
    base = by_source.get("rules") or (next(iter(by_source.values())) if by_source else {})
    for name, verdict in BASELINES.items():
        by_source[name] = {k: {**v, "verdict": verdict, "seconds": 0.0} for k, v in base.items()}


def score(preds: dict[tuple[str, int], dict], labels: dict[tuple[str, int], str]) -> dict:
    keys = [k for k in preds if k in labels]
    per = {}
    for v in VERDICTS:
        tp = sum(preds[k]["verdict"] == v and labels[k] == v for k in keys)
        fp = sum(preds[k]["verdict"] == v and labels[k] != v for k in keys)
        fn = sum(preds[k]["verdict"] != v and labels[k] == v for k in keys)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        per[v] = {"precision": round(prec, 3), "recall": round(rec, 3), "f1": round(f1, 3),
                  "support": tp + fn}
    present = [v for v in VERDICTS if per[v]["support"]]
    macro = sum(per[v]["f1"] for v in present) / len(present) if present else 0.0
    return {
        "claims": len(keys),
        "accuracy": round(sum(preds[k]["verdict"] == labels[k] for k in keys) / len(keys), 3) if keys else 0.0,
        "macro_f1": round(macro, 3),
        "false_claim_recall": per["false"]["recall"],
        "false_claim_precision": per["false"]["precision"],
        "seconds_per_claim": round(sum(preds[k]["seconds"] for k in keys) / len(keys), 2) if keys else 0.0,
        "per_verdict": per,
    }


def report(run_dirs: list[Path], labels_path: Path) -> dict:
    labels = read_labels(labels_path)
    by_source = collect(run_dirs)
    add_baselines(by_source)
    rows = {name: score(preds, labels) for name, preds in sorted(by_source.items())}
    return {"labelled_claims": len(labels), "sources": rows}


def as_markdown(res: dict) -> str:
    cols = ["source", "claims", "accuracy", "macro_f1", "false_claim_recall",
            "false_claim_precision", "seconds_per_claim"]
    out = ["# Verifier comparison", "",
           "| " + " | ".join(c.replace("_", " ") for c in cols) + " |",
           "| " + " | ".join("---" for _ in cols) + " |"]
    for name, s in res["sources"].items():
        out.append("| " + " | ".join([name] + [str(s[c]) for c in cols[1:]]) + " |")
    out += ["", f"Scored on {res['labelled_claims']} hand-labelled claims. "
                "`false claim recall` is the share of real false claims the verifier caught."]
    return "\n".join(out) + "\n"
