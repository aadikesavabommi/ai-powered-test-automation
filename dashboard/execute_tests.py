import pandas as pd
import streamlit as st

from config.settings import AI_MODE
from core.metrics import calculate_metrics
from core.test_executor import TestExecutor
from core.test_validator import TestSuiteValidator
from storage.repository import TestRepository


def show_execute_tests():

    st.header("API Test Execution")

    suite = st.session_state.get("generated_suite")
    requirement = st.session_state.get("current_requirement")

    if suite is None or requirement is None:
        st.warning(
            "Generate a test suite before executing tests."
        )
        return

    st.subheader("Execution Configuration")

    st.write(f"Requirement: **{requirement.title}**")
    st.write(f"Total Test Cases: **{len(suite.test_cases)}**")
    st.write(f"AI Mode: **{AI_MODE.upper()}**")

    st.info(
        "Tests execute read-only GET requests against "
        "the public JSONPlaceholder API."
    )

    st.dataframe(
        pd.DataFrame([
            {
                "Test ID": case.test_id,
                "Title": case.title,
                "Method": case.method,
                "Endpoint": case.endpoint,
                "Expected Status": case.expected_status,
            }
            for case in suite.test_cases
        ]),
        hide_index=True,
        width="stretch",
    )

    existing_results = st.session_state.get("execution_results")

    if existing_results is None:

        with st.form("execution_approval"):

            approved = st.checkbox(
                "I have reviewed the generated test cases "
                "and approve their execution."
            )

            execute = st.form_submit_button(
                "Execute Test Suite",
                type="primary",
            )

        if execute:

            if not approved:
                st.warning("Approve the test suite before execution.")
                return

            try:

                errors = TestSuiteValidator().validate(
                    suite,
                    requirement,
                )

                if errors:
                    raise ValueError("\n".join(errors))

                executor = TestExecutor()
                results = []

                progress = st.progress(0)
                status = st.empty()

                total = len(suite.test_cases)

                for index, case in enumerate(suite.test_cases):

                    status.info(
                        f"Executing {case.test_id}: {case.title}"
                    )

                    result = executor.execute(case)
                    results.append(result)

                    progress.progress((index + 1) / total)

                status.empty()

                st.session_state["execution_results"] = results
                st.session_state.pop("failure_analyses", None)

                st.success("Test execution completed.")

            except Exception as exc:
                st.error(f"Execution failed: {exc}")

    results = st.session_state.get("execution_results")

    if results is None:
        return

    if not st.session_state.get("current_run_id"):

        try:

            repository = TestRepository()

            run_id = repository.save_run(
                requirement,
                results,
                AI_MODE,
            )

            st.session_state["current_run_id"] = run_id

        except Exception as exc:
            st.error(f"Unable to save execution results: {exc}")

    metrics = calculate_metrics(results)

    st.divider()
    st.subheader("Execution Results")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total Tests", metrics["total_tests"])
    col2.metric("Passed", metrics["passed"])
    col3.metric("Failed", metrics["failed"])
    col4.metric("Errors", metrics["errors"])
    col5.metric("Pass Rate", f'{metrics["pass_rate"]:.2f}%')

    col6, col7 = st.columns(2)

    col6.metric(
        "Average Response Time",
        f'{metrics["average_response_time_ms"]:.2f} ms',
    )

    col7.metric(
        "Total Request Duration",
        f'{metrics["total_duration_ms"]:.2f} ms',
    )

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

    st.subheader("Detailed Execution Results")

    for result in results:

        with st.expander(
            f"{result.test_id} — {result.status.upper()}"
        ):
            st.json(result.model_dump(mode="json"))

    run_id = st.session_state.get("current_run_id")

    if run_id:
        st.success("Execution results saved to SQLite.")
        st.caption(f"Run ID: {run_id}")

    if metrics["failed"] or metrics["errors"]:
        st.warning(
            "Unsuccessful tests detected. "
            "Open the Failure Analysis page to investigate."
        )

    if st.button("Prepare Another Execution"):

        for key in (
            "execution_results",
            "failure_analyses",
            "current_run_id",
        ):
            st.session_state.pop(key, None)

        st.rerun()