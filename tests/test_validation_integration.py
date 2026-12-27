import io
import zipfile

import pytest

from backend.api import analyze_bytes, validate_proposal


def analysis_for(config="[pytest]\n"):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("AGENTS.md", "Run tests using pytest.\n")
        archive.writestr("CLAUDE.md", "Run tests using unittest.\n")
        archive.writestr("pytest.ini", config)
    return analyze_bytes(buffer.getvalue())


def proposal():
    return {
        "conflict_id": "C001",
        "suggested_file": "CLAUDE.md",
        "original_text": "Run tests using unittest.",
        "replacement_text": "Run tests using pytest.",
    }


def test_valid_proposal():
    assert validate_proposal(analysis_for(), proposal())["status"] == "passed"


@pytest.mark.parametrize("field,value", [
    ("conflict_id", "C999"),
    ("suggested_file", "missing.md"),
    ("original_text", "Different instruction"),
    ("replacement_text", ""),
])
def test_invalid_proposal(field, value):
    draft = proposal()
    draft[field] = value
    with pytest.raises(ValueError):
        validate_proposal(analysis_for(), draft)


def test_no_evidence_rejected():
    assert validate_proposal(analysis_for("[config]\n"), proposal())["status"] == "failed"


def test_ambiguous_original_rejected():
    analysis = analysis_for()
    for item in analysis["instructions"]:
        if item["path"] == "CLAUDE.md":
            item["content"] += "Run tests using unittest.\n"
    assert validate_proposal(analysis, proposal())["status"] == "failed"
