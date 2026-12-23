import json

import pandas as pd
import streamlit as st

from storage.repository import TestRepository


def show_execution_history():

    st.header("Historical Test Runs")

    repository = TestRepository()
    runs = repository.get_runs()

    if not runs:
        st.info("No historical test runs available.")
        return

    st.metric("Total Historical Runs", len(runs))

    st.subheader("Execution History")

    history = pd.DataFrame(runs)

    columns = {
        "requirement_title": "Requirement",
        "ai_mode": "AI Mode",
        "total_tests": "Total Tests",
        "passed": "Passed",
        "failed": "Failed",
        "errors": "Errors",
        "pass_rate": "Pass Rate (%)",
        "average_response_time_ms": "Avg Response Time (ms)",
        "executed_at": "Executed At (UTC)",
    }

    st.dataframe(
        history[list(columns)].rename(columns=columns),
        hide_index=True,
        width="stretch",
    )

    st.divider()

    st.subheader("Inspect a Previous Execution")

    run_options = {
        run["run_id"]: (
            f'{run["requirement_title"]} | '
            f'{run["executed_at"]} | '
            f'{run["pass_rate"]:.2f}% passed'
        )
        for run in runs
    }

    selected_run_id = st.selectbox(
        "Select a test run",
        options=list(run_options),
        format_func=lambda run_id: run_options[run_id],
    )

    selected_run = repository.get_run(selected_run_id)
    results = repository.get_results(selected_run_id)

    if selected_run is None:
        st.error("Selected test run could not be found.")
        return

    st.caption(f"Run ID: {selected_run_id}")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total Tests", selected_run["total_tests"])
    col2.metric("Passed", selected_run["passed"])
    col3.metric("Failed", selected_run["failed"])
    col4.metric("Errors", selected_run["errors"])
    col5.metric(
        "Pass Rate",
        f'{selected_run["pass_rate"]:.2f}%',
    )

    st.subheader("Stored Test Results")

    st.dataframe(
        pd.DataFrame([
            {
                "Test ID": result.test_id,
                "Title": result.title,
                "Status": result.status.upper(),
                "Expected HTTP": result.expected_status,
                "Actual HTTP": result.actual_status,
                "Response Time (ms)": result.response_time_ms,
                "Failure Reason": result.failure_reason,
            }
            for result in results
        ]),
        hide_index=True,
        width="stretch",
    )

    for result in results:

        with st.expander(
            f"{result.test_id} — {result.status.upper()}"
        ):
            st.json(result.model_dump(mode="json"))

    report = {
        "run": selected_run,
        "results": [
            result.model_dump(mode="json")
            for result in results
        ],
    }

    st.download_button(
        label="Download Execution Report (JSON)",
        data=json.dumps(report, indent=2),
        file_name=f"test_run_{selected_run_id}.json",
        mime="application/json",
    )