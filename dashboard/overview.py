import pandas as pd
import streamlit as st

from storage.repository import TestRepository


def show_overview():

    st.header("Dashboard Overview")

    repository = TestRepository()
    runs = repository.get_runs()

    if not runs:
        st.info(
            "No test executions available. "
            "Generate and execute a test suite to get started."
        )
        return

    total_runs = len(runs)
    total_tests = sum(run["total_tests"] for run in runs)
    passed = sum(run["passed"] for run in runs)
    failed = sum(run["failed"] for run in runs)
    errors = sum(run["errors"] for run in runs)

    pass_rate = (
        passed / total_tests * 100
        if total_tests else 0
    )

    average_response_time = (
        sum(
            run["average_response_time_ms"] * run["total_tests"]
            for run in runs
        ) / total_tests
        if total_tests else 0
    )

    st.subheader("Execution Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Runs", total_runs)
    col2.metric("Total Tests", total_tests)
    col3.metric("Passed", passed)
    col4.metric("Pass Rate", f"{pass_rate:.2f}%")

    col5, col6, col7 = st.columns(3)

    col5.metric("Failed", failed)
    col6.metric("Errors", errors)
    col7.metric(
        "Avg Response Time",
        f"{average_response_time:.2f} ms",
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Test Result Distribution")

        distribution = pd.DataFrame({
            "Status": ["Passed", "Failed", "Errors"],
            "Count": [passed, failed, errors],
        })

        st.bar_chart(
            distribution,
            x="Status",
            y="Count",
        )

    with right:

        st.subheader("Pass Rate Trend")

        trend = pd.DataFrame(list(reversed(runs)))

        trend["Run"] = range(1, len(trend) + 1)

        st.line_chart(
            trend,
            x="Run",
            y="pass_rate",
        )

    st.divider()

    st.subheader("Recent Test Executions")

    recent_runs = pd.DataFrame(runs[:5])

    columns = {
        "requirement_title": "Requirement",
        "ai_mode": "AI Mode",
        "total_tests": "Tests",
        "passed": "Passed",
        "failed": "Failed",
        "errors": "Errors",
        "pass_rate": "Pass Rate (%)",
        "executed_at": "Executed At (UTC)",
    }

    st.dataframe(
        recent_runs[list(columns)].rename(columns=columns),
        hide_index=True,
        width="stretch",
    )