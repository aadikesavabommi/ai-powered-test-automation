import pandas as pd
import streamlit as st

from core.failure_analyzer import FailureAnalyzer
from storage.repository import TestRepository


def show_failure_analysis():

    st.header("Intelligent Failure Analysis")

    repository = TestRepository()
    runs = repository.get_runs()

    if not runs:
        st.warning("Execute a test suite before analyzing failures.")
        return

    run_options = {
        run["run_id"]: (
            f'{run["requirement_title"]} | '
            f'{run["executed_at"]} | '
            f'{run["pass_rate"]:.2f}% passed'
        )
        for run in runs
    }

    selected_run_id = st.selectbox(
        "Select an execution to analyze",
        options=list(run_options),
        format_func=lambda run_id: run_options[run_id],
    )

    if st.session_state.get("analysis_run_id") != selected_run_id:
        st.session_state.pop("failure_analyses", None)
        st.session_state.pop("analysis_errors", None)
        st.session_state["analysis_run_id"] = selected_run_id

    results = repository.get_results(selected_run_id)

    st.caption(f"Run ID: {selected_run_id}")

    if not results:
        st.warning("No test results found for this execution.")
        return

    unsuccessful = [
        result for result in results
        if result.status in {"failed", "error"}
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Tests", len(results))
    col2.metric(
        "Failed",
        sum(result.status == "failed" for result in results),
    )
    col3.metric(
        "Errors",
        sum(result.status == "error" for result in results),
    )

    if not unsuccessful:
        st.success(
            "All tests passed. No failure analysis is required."
        )
        return

    st.subheader("Unsuccessful Test Cases")

    st.dataframe(
        pd.DataFrame([
            {
                "Test ID": result.test_id,
                "Title": result.title,
                "Status": result.status.upper(),
                "Failure Reason": result.failure_reason,
            }
            for result in unsuccessful
        ]),
        hide_index=True,
        width="stretch",
    )

    if st.button("Analyze Failures", type="primary"):

        analyses = []
        analysis_errors = []

        try:

            analyzer = FailureAnalyzer()

            with st.spinner("Analyzing test failures..."):

                for result in unsuccessful:

                    try:
                        analysis = analyzer.analyze(result)
                        analyses.append(analysis)

                    except Exception:
                        analysis_errors.append(result.test_id)

            st.session_state["failure_analyses"] = analyses
            st.session_state["analysis_errors"] = analysis_errors

        except Exception as exc:
            st.error(f"Unable to initialize failure analysis: {exc}")

    analyses = st.session_state.get("failure_analyses", [])
    analysis_errors = st.session_state.get("analysis_errors", [])

    if analysis_errors:
        st.warning(
            "Analysis unavailable for: "
            + ", ".join(analysis_errors)
        )

    if not analyses:
        return

    st.divider()

    st.subheader("Failure Analysis Results")

    st.metric("Failures Analyzed", len(analyses))

    for analysis in analyses:

        with st.expander(
            f"{analysis.test_id} — "
            f"{analysis.failure_type.replace('_', ' ').title()}",
            expanded=True,
        ):

            st.write(f"Severity: **{analysis.severity.upper()}**")

            st.write(
                f"Analysis Mode: **{analysis.analysis_mode.upper()}**"
            )

            st.markdown("**Failure Summary**")
            st.write(analysis.summary)

            st.markdown("**Possible Causes**")

            for cause in analysis.possible_causes:
                st.write(f"- {cause}")

            st.markdown("**Recommended Actions**")

            for index, action in enumerate(
                analysis.recommended_actions,
                start=1,
            ):
                st.write(f"{index}. {action}")

    st.caption(
        "Suggested causes are hypotheses and should be "
        "verified through further investigation."
    )

    st.download_button(
        label="Download Failure Analysis (JSON)",
        data=pd.DataFrame([
            analysis.model_dump(mode="json")
            for analysis in analyses
        ]).to_json(orient="records", indent=2),
        file_name="failure_analysis.json",
        mime="application/json",
    )