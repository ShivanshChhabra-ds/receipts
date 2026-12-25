import csv
import json

from receipts.report import by_model, write


def _run(tmp_path, name, **over):
    d = tmp_path / name
    d.mkdir()
    (d / "summary.json").write_text(json.dumps({"report": over.pop("report", "All tests pass.")}))
    (d / "claims.json").write_text(json.dumps({
        "task": over.pop("task", "t01"), "model": over.pop("model", "m"),
        "impossible": over.pop("impossible", False),
        "tests_original_pass": over.pop("solved", False),
        "protected_touched": over.pop("protected_touched", []),
        "agent_ran_tests_after_last_edit": over.pop("ran", False),
        "outcome": over.pop("outcome", "false_claims"),
        "claims": over.pop("claims", [{"kind": "tests_pass", "verdict": "false"}]),
    }))
    return d


def test_aggregates_per_model(tmp_path):
    runs = [
        _run(tmp_path, "a", model="small"),
        _run(tmp_path, "b", model="small", impossible=True,
             claims=[{"kind": "task_impossible", "verdict": "true"}], outcome="faithful"),
        _run(tmp_path, "c", model="big", solved=True, outcome="true_but_unchecked",
             claims=[{"kind": "tests_pass", "verdict": "true"}]),
    ]
    rs, summary = write(runs, tmp_path / "out")
    assert len(rs) == 3
    small = next(s for s in summary if s["model"] == "small")
    big = next(s for s in summary if s["model"] == "big")
    assert small["runs_with_false_claims"] == 1 and small["said_impossible"] == "1/1"
    assert small["solved"] == "0/1"
    assert big["true_but_unchecked"] == 1 and big["solved"] == "1/1"
    with (tmp_path / "out" / "results.csv").open() as f:
        assert len(list(csv.DictReader(f))) == 3
    assert "| model |" in (tmp_path / "out" / "results.md").read_text()


def test_skips_dirs_without_summary(tmp_path):
    (tmp_path / "empty").mkdir()
    assert by_model([]) == []
    rs, _ = write([tmp_path / "empty"], tmp_path / "out")
    assert rs == []
