import json
import re

from models.requirement import Requirement
from models.test_case import TestSuite


class TestSuiteValidator:

    def validate(
        self,
        suite: TestSuite,
        requirement: Requirement,
    ) -> list[str]:

        errors = []
        seen_ids = set()
        seen_scenarios = set()

        if suite.requirement != requirement.title:
            errors.append("Requirement title does not match")

        if len(suite.test_cases) > 50:
            errors.append("Test suite exceeds the maximum of 50 test cases")

        for case in suite.test_cases:

            if case.test_id in seen_ids:
                errors.append(f"Duplicate test ID: {case.test_id}")

            seen_ids.add(case.test_id)

            if case.requirement_id != requirement.requirement_id:
                errors.append(
                    f"{case.test_id}: Requirement ID does not match"
                )

            if case.method != "GET":
                errors.append(
                    f"{case.test_id}: HTTP method is not permitted"
                )

            if not re.fullmatch(r"/posts/[0-9]{1,6}", case.endpoint):
                errors.append(
                    f"{case.test_id}: Unsupported or unsafe endpoint"
                )

            if case.method == "GET" and case.request_body is not None:
                errors.append(
                    f"{case.test_id}: GET requests must not contain a body"
                )

            scenario = (
                case.method,
                case.endpoint,
                json.dumps(case.request_body, sort_keys=True),
                case.expected_status,
                json.dumps(case.expected_response, sort_keys=True),
            )

            if scenario in seen_scenarios:
                errors.append(
                    f"{case.test_id}: Duplicate test scenario"
                )

            seen_scenarios.add(scenario)

        return errors