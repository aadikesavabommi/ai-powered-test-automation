import json
from pathlib import Path

import pandas as pd
import streamlit as st

from config.settings import AI_MODE, BASE_DIR
from core.test_generator import TestGenerator
from models.requirement import Requirement


def show_generate_tests():

    st.header("Requirement-Based Test Generation")

    st.write(
        "Enter a software requirement and its acceptance "
        "criteria to generate structured test cases."
    )

    sample = Requirement.model_validate_json(
        (BASE_DIR / "test_data" / "post_requirement.json")
        .read_text(encoding="utf-8")
    )

    if AI_MODE == "mock":
        st.info(
            "Mock mode supports the predefined sample requirement. "
            "Custom requirements require live AI mode."
        )

    with st.form("requirement_form"):

        requirement_id = st.text_input(
            "Requirement ID",
            value=sample.requirement_id,
        )

        title = st.text_input(
            "Requirement Title",
            value=sample.title,
        )

        description = st.text_area(
            "Requirement Description",
            value=sample.description,
            height=120,
        )

        criteria = st.text_area(
            "Acceptance Criteria (one per line)",
            value="\n".join(sample.acceptance_criteria),
            height=220,
        )

        submitted = st.form_submit_button(
            "Generate Test Cases",
            type="primary",
        )

    if submitted:

        for key in (
            "generated_suite",
            "current_requirement",
            "approved_suite",
            "execution_results",
            "failure_analyses",
            "current_run_id",
        ):
            st.session_state.pop(key, None)

        try:

            requirement = Requirement(
                requirement_id=requirement_id,
                title=title,
                description=description,
                acceptance_criteria=[
                    line.strip()
                    for line in criteria.splitlines()
                    if line.strip()
                ],
            )

            with st.spinner("Generating and validating test cases..."):

                suite = TestGenerator().generate(requirement)

            st.session_state["generated_suite"] = suite
            st.session_state["current_requirement"] = requirement

            st.success(
                f"Successfully generated "
                f"{len(suite.test_cases)} validated test cases."
            )

        except Exception as exc:
            st.error(f"Test generation failed: {exc}")

    suite = st.session_state.get("generated_suite")

    if suite is None:
        return

    st.divider()

    st.subheader("Generated Test Cases")

    cases = pd.DataFrame([
        case.model_dump(mode="json")
        for case in suite.test_cases
    ])

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Tests", len(cases))
    col2.metric(
        "Positive",
        int((cases["category"] == "positive").sum()),
    )
    col3.metric(
        "Negative",
        int((cases["category"] == "negative").sum()),
    )
    col4.metric(
        "Boundary",
        int((cases["category"] == "boundary").sum()),
    )

    st.dataframe(
        cases[
            [
                "test_id",
                "title",
                "category",
                "priority",
                "method",
                "endpoint",
                "expected_status",
            ]
        ],
        hide_index=True,
        width="stretch",
    )

    st.subheader("Review Test Cases")

    for case in suite.test_cases:

        with st.expander(f"{case.test_id} — {case.title}"):

            st.write(case.description)

            st.write(f"Category: **{case.category}**")
            st.write(f"Priority: **{case.priority}**")
            st.code(f"{case.method} {case.endpoint}")
            st.write(f"Expected HTTP Status: {case.expected_status}")

            if case.expected_response is not None:
                st.write("Expected Response")
                st.json(case.expected_response)

    st.download_button(
        label="Download Test Suite (JSON)",
        data=suite.model_dump_json(indent=2),
        file_name="generated_test_suite.json",
        mime="application/json",
    )

    st.caption(
        "Review all generated test cases before execution. "
        "Structural validation does not guarantee correctness."
    )