import json
from pathlib import Path

import pytest

from models.requirement import Requirement
from models.test_case import TestSuite
from storage.repository import TestRepository


TEST_DATA_DIR = Path(__file__).resolve().parent / "test_data"


@pytest.fixture
def sample_requirement():
    """Load the sample API requirement."""
    data = json.loads(
        (TEST_DATA_DIR / "post_requirement.json").read_text(
            encoding="utf-8"
        )
    )
    return Requirement.model_validate(data)


@pytest.fixture
def sample_suite():
    """Load the predefined test suite."""
    data = json.loads(
        (TEST_DATA_DIR / "mock_test_cases.json").read_text(
            encoding="utf-8"
        )
    )
    return TestSuite.model_validate(data)


@pytest.fixture
def sample_test_case(sample_suite):
    return sample_suite.test_cases[0]


@pytest.fixture
def test_repository(tmp_path):
    """Use an isolated database for each test."""
    return TestRepository(tmp_path / "test_results.db")