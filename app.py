import streamlit as st

from config.settings import AI_MODE, validate_settings
from dashboard.overview import show_overview
from dashboard.generate_tests import show_generate_tests
from dashboard.execute_tests import show_execute_tests
from dashboard.failure_analysis import show_failure_analysis
from dashboard.execution_history import show_execution_history


st.set_page_config(
    page_title="AI Test Automation Platform",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main():

    st.title("AI-Powered Test Automation Platform")

    st.caption(
        "Requirement-driven test generation, API testing "
        "and intelligent failure analysis."
    )

    try:
        validate_settings()

    except ValueError as exc:
        st.error(f"Configuration error: {exc}")
        st.stop()

    with st.sidebar:

        st.header("Navigation")

        page = st.radio(
            "Select a page",
            [
                "Dashboard",
                "Generate Tests",
                "Execute Tests",
                "Failure Analysis",
                "Execution History",
            ],
        )

        st.divider()

        st.subheader("Configuration")

        st.write(f"AI Mode: **{AI_MODE.upper()}**")

        if AI_MODE == "mock":
            st.info("Mock mode — no AI API credits required.")
        else:
            st.warning("Live mode — AI API usage may incur charges.")

        st.divider()

        st.caption("Developed by Aadi Kesava Bommi")

    if page == "Dashboard":
        show_overview()

    elif page == "Generate Tests":
        show_generate_tests()

    elif page == "Execute Tests":
        show_execute_tests()

    elif page == "Failure Analysis":
        show_failure_analysis()

    elif page == "Execution History":
        show_execution_history()


if __name__ == "__main__":
    main()