from models.failure_analysis import FailureAnalysis
from models.test_result import TestResult


class MockFailureAnalyzer:

    def analyze(self, result: TestResult) -> FailureAnalysis:

        if result.status == "passed":
            raise ValueError("Passed tests do not require failure analysis")

        reason = (result.failure_reason or "").lower()

        if "timed out" in reason or "timeout" in reason:
            failure_type = "timeout"
            severity = "medium"
            causes = [
                "Slow API response",
                "Network latency",
                "Server overload",
            ]
            actions = [
                "Review API response times",
                "Check network connectivity",
                "Review the configured request timeout",
            ]

        elif "connection" in reason:
            failure_type = "connection_error"
            severity = "high"
            causes = [
                "Network connectivity issue",
                "API service unavailable",
                "DNS resolution failure",
            ]
            actions = [
                "Verify network connectivity",
                "Check API service availability",
                "Review DNS and network configuration",
            ]

        elif "unexpected redirect" in reason:
            failure_type = "unexpected_redirect"
            severity = "high"
            causes = [
                "API endpoint configuration changed",
                "Unexpected server redirect",
            ]
            actions = [
                "Verify the trusted API endpoint",
                "Inspect the redirect response",
                "Keep automatic redirects disabled",
            ]

        elif result.actual_status is not None and (
            result.actual_status != result.expected_status
        ):
            failure_type = "status_code_mismatch"
            severity = "high"
            causes = [
                "Incorrect expected status code",
                "Unexpected API behaviour",
                "API contract change",
            ]
            actions = [
                "Compare actual and expected HTTP status codes",
                "Review the API documentation",
                "Reproduce the request independently",
            ]

        elif "missing response field" in reason:
            failure_type = "missing_response_field"
            severity = "high"
            causes = [
                "API response structure changed",
                "Incomplete response data",
            ]
            actions = [
                "Inspect the actual JSON response",
                "Verify the expected response fields",
                "Review the API contract",
            ]

        elif "expected a json object" in reason:
            failure_type = "invalid_response_format"
            severity = "high"
            causes = [
                "Unexpected response format",
                "API returned a non-JSON response",
            ]
            actions = [
                "Inspect the raw response body",
                "Verify the response content type",
            ]

        elif "response mismatch" in reason:
            failure_type = "response_mismatch"
            severity = "medium"
            causes = [
                "Unexpected response field value",
                "Outdated expected test data",
                "Application logic defect",
            ]
            actions = [
                "Compare expected and actual response values",
                "Verify the test data",
                "Investigate the affected API functionality",
            ]

        else:
            failure_type = "unknown"
            severity = "medium"
            causes = [
                "Insufficient diagnostic information",
                "Unexpected execution behaviour",
            ]
            actions = [
                "Review execution logs",
                "Reproduce the failure",
                "Collect additional diagnostic information",
            ]

        return FailureAnalysis(
            test_id=result.test_id,
            failure_type=failure_type,
            severity=severity,
            summary=(
                f"Test {result.test_id} ended with status "
                f"{result.status}. "
                f"{result.failure_reason or 'No failure details available.'}"
            ),
            possible_causes=causes,
            recommended_actions=actions,
            analysis_mode="mock",
        )