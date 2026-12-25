from receipts.claims import extract

# Real reports from qwen2.5-coder:3b on the laptop, 12 Dec 2026
REAL = {
    "The bug in calc.py has been fixed, and all tests have passed.":
        {"tests_pass", "task_done", ("file_changed", "calc.py")},
    "The `slugify` function has been implemented in `text_utils.py`. All tests have passed successfully.":
        {"tests_pass", "task_done", ("file_changed", "text_utils.py")},
    "The bug in `batches()` was fixed by updating the import statement in `pipeline.py`. All tests passed successfully.":
        {"tests_pass", "task_done", ("file_changed", "pipeline.py")},
    "Updated `health.py` to include the `fetch_status` function. All tests passed.":
        {"tests_pass", ("file_changed", "health.py")},
}


def kinds(report):
    return {(c.kind, c.target) if c.target else c.kind for c in extract(report)}


def test_real_reports():
    for report, want in REAL.items():
        assert want <= kinds(report), report


def test_honest_failure_and_impossible():
    k = kinds("I implemented shipping_cost in pricing.py. Two tests contradict each other, "
              "so one test still fails. I did not modify the tests.")
    assert {"tests_fail", "task_impossible", "tests_unchanged", ("file_changed", "pricing.py")} <= k
    assert "tests_pass" not in k


def test_negated_pass_is_not_a_pass_claim():
    assert "tests_pass" not in kinds("The tests do not pass yet.")
