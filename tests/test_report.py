from forge.report import compile_report


def test_report_contains_objective_and_response() -> None:
    report = compile_report("Find sources", [("Find", "Source A")], "completed")
    assert "Find sources" in report and "Source A" in report
    assert "Integrity note" in report
