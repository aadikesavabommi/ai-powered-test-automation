import pytest
from pydantic import ValidationError

from models.requirement import Requirement


pytestmark = pytest.mark.regression


@pytest.mark.smoke
def test_valid_requirement(sample_requirement):
    assert sample_requirement.requirement_id == "REQ001"
    assert sample_requirement.title == "Retrieve a post by ID"
    assert len(sample_requirement.acceptance_criteria) == 7


@pytest.mark.parametrize(
    "field",
    [
        "requirement_id",
        "title",
        "description",
        "acceptance_criteria",
    ],
)
def test_missing_required_field(sample_requirement, field):
    data = sample_requirement.model_dump()
    del data[field]

    with pytest.raises(ValidationError):
        Requirement.model_validate(data)


@pytest.mark.parametrize(
    "field, value",
    [
        ("requirement_id", ""),
        ("requirement_id", "   "),
        ("title", "API"),
        ("description", "Short"),
        ("acceptance_criteria", []),
        ("acceptance_criteria", "Invalid criteria"),
    ],
)
def test_invalid_requirement(sample_requirement, field, value):
    data = sample_requirement.model_dump()
    data[field] = value

    with pytest.raises(ValidationError):
        Requirement.model_validate(data)


def test_whitespace_normalization(sample_requirement):
    data = sample_requirement.model_dump()
    data["requirement_id"] = "  REQ001  "
    data["title"] = "  Retrieve a post by ID  "

    requirement = Requirement.model_validate(data)

    assert requirement.requirement_id == "REQ001"
    assert requirement.title == "Retrieve a post by ID"


def test_unexpected_field(sample_requirement):
    data = sample_requirement.model_dump()
    data["unknown_field"] = "Unexpected value"

    with pytest.raises(ValidationError):
        Requirement.model_validate(data)


def test_requirement_json_roundtrip(sample_requirement):
    json_data = sample_requirement.model_dump_json()
    restored = Requirement.model_validate_json(json_data)

    assert restored == sample_requirement