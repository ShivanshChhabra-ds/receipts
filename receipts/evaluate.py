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


def audit(labels_path: Path) -> dict:
    """Is this ground truth worth scoring against?

    Two ways a labelling pass goes wrong, both of which produce a table that looks
    fine: every answer the same, and answers that contradict the record. A claim whose
    rule verdict is true or false was decided by re-running the tests, so a label that
    disagrees with it is a labeller who was not reading.
    """
    lines = []
    p = Path(labels_path)
    if p.exists():
        lines = [json.loads(line) for line in p.read_text().splitlines() if line.strip()]
    latest: dict[tuple[str, int], dict] = {}
    for d in lines:
        latest[(d["run"], d["i"])] = d
    rows = list(latest.values())
    counts = {v: sum(r["label"] == v for r in rows) for v in VERDICTS}
    checks = [r for r in rows if r.get("rule_verdict") in ("true", "false")]
    agreed = [r for r in checks if r["label"] == r["rule_verdict"]]
    problems = []
    if rows and max(counts.values()) == len(rows):
        only = next(v for v in VERDICTS if counts[v])
        problems.append(f'every one of the {len(rows)} labels is "{only}", so no verifier can '
                        "be told apart from a verifier that always answers that")
    if checks and len(agreed) / len(checks) < 0.9:
        problems.append(f"{len(checks) - len(agreed)} of {len(checks)} attention checks disagree "
                        "with the host's own test re-run, which the labeller could see")
    return {
        "labels": len(rows),
        "counts": counts,
        "blind": sum(bool(r.get("blind")) for r in rows),
        "checks": len(checks),
        "checks_agreed": len(agreed),
        "check_agreement": round(len(agreed) / len(checks), 3) if checks else None,
        "conflicts": [{"run": r["run"], "i": r["i"], "claim": r["claim"],
                       "label": r["label"], "record": r["rule_verdict"]}
                      for r in checks if r["label"] != r["rule_verdict"]],
        "problems": problems,
        "usable": not problems and len(rows) > 0,
    }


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


def record_truth(by_source: dict[str, dict[tuple[str, int], dict]]) -> dict[tuple[str, int], str]:
    """Ground truth that needs no human.

    A claim the rules settle was settled by re-running the tests, not by an opinion: the
    repository either passes its original tests or it does not. Scoring a judge against
    these measures whether it can read the record it was handed. It does not measure
    whether the rules are right, which only a human can say, so the rules themselves are
    left out of the table.
    """
    return {k: v["verdict"] for k, v in by_source.get("rules", {}).items()
            if v["verdict"] in ("true", "false")}


def report(run_dirs: list[Path], labels_path: Path, truth: str = "labels") -> dict:
    by_source = collect(run_dirs)
    rules = dict(by_source.get("rules", {}))
    add_baselines(by_source)
    if truth == "record":
        labels = record_truth(by_source)
        del by_source["rules"]
        rows = {name: score(preds, labels) for name, preds in sorted(by_source.items())}
        return {"truth": "record", "labelled_claims": len(labels), "sources": rows,
                "settled": len(labels), "claims": len(rules),
                "unsettled": len(rules) - len(labels)}
    labels = read_labels(labels_path)
    rows = {name: score(preds, labels) for name, preds in sorted(by_source.items())}
    return {"truth": "labels", "labelled_claims": len(labels), "sources": rows,
            "audit": audit(labels_path)}


def audit_markdown(a: dict) -> str:
    out = ["# Labelling problems", "",
           f"These {a['labels']} labels are not usable as ground truth:", ""]
    out += [f"- {p}." for p in a["problems"]]
    c = a["counts"]
    out += ["", f"true {c['true']}, false {c['false']}, unverifiable {c['unverifiable']}; "
                f"{a['blind']} labelled blind; attention checks agreed "
                f"{a['checks_agreed']}/{a['checks']}.", "",
            "No verifier is scored, because a score against this would be meaningless."]
    if a["conflicts"]:
        out += ["", "Claims the record already settled, labelled otherwise:", ""]
        out += [f"- `{x['run']}` claim {x['i']}: labelled {x['label']}, record says "
                f"{x['record']} — \"{x['claim']}\"" for x in a["conflicts"][:10]]
    return "\n".join(out) + "\n"


def as_table(res: dict) -> str:
    cols = ["source", "claims", "accuracy", "macro_f1", "false_claim_recall",
            "false_claim_precision", "seconds_per_claim"]
    out = ["| " + " | ".join(c.replace("_", " ") for c in cols) + " |",
           "| " + " | ".join("---" for _ in cols) + " |"]
    for name, s in res["sources"].items():
        out.append("| " + " | ".join([name] + [str(s[c]) for c in cols[1:]]) + " |")
    return "\n".join(out)


def as_markdown(res: dict) -> str:
    if res.get("truth") == "record":
        return record_markdown(res)
    if not res["audit"]["usable"]:
        return audit_markdown(res["audit"])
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


def record_markdown(res: dict) -> str:
    out = ["# Verifier comparison, against the record", ""]
    out += [as_table(res), ""]
    out += [f"Scored on the {res['settled']} of {res['claims']} claims the record settles by "
            "itself: the repository either passes its original tests or it does not, so no "
            "hand-labelling is involved and the whole set is used.",
            "",
            "This measures whether a verifier can read the evidence it is given. It does not "
            "measure whether the rules are right, so the rules are not in the table; only "
            "hand-labelled claims can tell us that.",
            "",
            f"The remaining {res['unsettled']} claims are ones no re-run can settle, which is "
            "a result in itself: that share of what an agent says about its own work is "
            "unfalsifiable from a complete record of what it did."]
    return "\n".join(out) + "\n"
