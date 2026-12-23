from models.test_result import TestResult


def calculate_metrics(results: list[TestResult]) -> dict:
    total = len(results)

    passed = sum(r.status == "passed" for r in results)
    failed = sum(r.status == "failed" for r in results)
    errors = sum(r.status == "error" for r in results)

    durations = [r.response_time_ms for r in results]

    return {
        "total_tests": total,
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "pass_rate": round(passed / total * 100, 2) if total else 0.0,
        "failure_rate": round(failed / total * 100, 2) if total else 0.0,
        "error_rate": round(errors / total * 100, 2) if total else 0.0,
        "average_response_time_ms": (
            round(sum(durations) / total, 2) if total else 0.0
        ),
        "minimum_response_time_ms": min(durations, default=0.0),
        "maximum_response_time_ms": max(durations, default=0.0),
        "total_duration_ms": round(sum(durations), 2),
    }