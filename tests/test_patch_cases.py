from backend.validator import validate_repository_patch


def test_valid_minimal_patch():
    files = {
        "CLAUDE.md": (
            "Run tests using unittest.\n"
            "Use Python 3.11."
        )
    }

    result = validate_repository_patch(
        repository_files=files,
        target_file="CLAUDE.md",
        old_instruction="Run tests using unittest.",
        new_instruction="Run tests using pytest.",
        evidence_status="supported"
    )

    assert result["valid"] is True
    assert "Run tests using pytest." in result["modified_text"]


def test_nonexistent_file():
    result = validate_repository_patch(
        repository_files={"AGENTS.md": "Use pytest."},
        target_file="CLAUDE.md",
        old_instruction="Use unittest.",
        new_instruction="Use pytest.",
        evidence_status="supported"
    )

    assert result["valid"] is False


def test_incorrect_original_text():
    result = validate_repository_patch(
        repository_files={
            "CLAUDE.md": "Run tests using unittest."
        },
        target_file="CLAUDE.md",
        old_instruction="Run tests using nose.",
        new_instruction="Run tests using pytest.",
        evidence_status="supported"
    )

    assert result["valid"] is False


def test_unrelated_instructions_preserved():
    files = {
        "CLAUDE.md": (
            "Run tests using unittest.\n"
            "Never modify database files."
        )
    }

    result = validate_repository_patch(
        repository_files=files,
        target_file="CLAUDE.md",
        old_instruction="Run tests using unittest.",
        new_instruction="Run tests using pytest.",
        evidence_status="supported"
    )

    assert result["valid"] is True

    assert (
        "Never modify database files."
        in result["modified_text"]
    )


def test_insufficient_evidence():
    result = validate_repository_patch(
        repository_files={
            "CLAUDE.md": "Run tests using unittest."
        },
        target_file="CLAUDE.md",
        old_instruction="Run tests using unittest.",
        new_instruction="Run tests using pytest.",
        evidence_status="insufficient_evidence"
    )

    assert result["valid"] is False