import logging
import re
from time import perf_counter

import requests

from config.settings import API_BASE_URL, REQUEST_TIMEOUT
from models.test_case import TestCase
from models.test_result import TestResult


logger = logging.getLogger(__name__)

TRUSTED_BASE_URL = "https://jsonplaceholder.typicode.com"


class TestExecutor:

    def __init__(self):
        if API_BASE_URL != TRUSTED_BASE_URL:
            raise ValueError("Untrusted API base URL")

        if not 0 < REQUEST_TIMEOUT <= 60:
            raise ValueError("Request timeout must be between 1 and 60 seconds")

        self.base_url = API_BASE_URL
        self.timeout = REQUEST_TIMEOUT

    def execute(self, case: TestCase) -> TestResult:
        if (
            case.method != "GET"
            or not re.fullmatch(r"/posts/[0-9]{1,6}", case.endpoint)
            or case.request_body is not None
        ):
            raise ValueError("Unsafe or unsupported test case")

        result = TestResult(
            test_id=case.test_id,
            requirement_id=case.requirement_id,
            title=case.title,
            method=case.method,
            endpoint=case.endpoint,
            status="error",
            expected_status=case.expected_status,
            expected_response=case.expected_response,
        )

        url = f"{self.base_url}{case.endpoint}"

        logger.info(
            "Executing %s | %s %s",
            case.test_id,
            case.method,
            case.endpoint,
        )

        start_time = perf_counter()

        try:
            response = requests.get(
                url,
                timeout=self.timeout,
                allow_redirects=False,
            )

            result.response_time_ms = round(
                (perf_counter() - start_time) * 1000, 2
            )

            result.actual_status = response.status_code

            try:
                result.actual_response = response.json()
            except ValueError:
                result.actual_response = response.text

            failures = []

            if 300 <= response.status_code < 400:
                failures.append("Unexpected redirect response")

            if response.status_code != case.expected_status:
                failures.append(
                    f"Expected HTTP {case.expected_status}, "
                    f"received HTTP {response.status_code}"
                )

            if case.expected_response is not None:
                if not isinstance(result.actual_response, dict):
                    failures.append("Expected a JSON object")
                else:
                    for key, expected in case.expected_response.items():
                        if key not in result.actual_response:
                            failures.append(f"Missing response field: {key}")
                        elif result.actual_response[key] != expected:
                            failures.append(f"Response mismatch for '{key}'")

            if failures:
                result.status = "failed"
                result.failure_reason = "; ".join(failures)
            else:
                result.status = "passed"

        except requests.RequestException as exc:
            result.response_time_ms = round(
                (perf_counter() - start_time) * 1000, 2
            )
            result.status = "error"
            result.failure_reason = str(exc)

        logger.info(
            "%s | %s | %.2f ms",
            result.test_id,
            result.status.upper(),
            result.response_time_ms,
        )

        return result