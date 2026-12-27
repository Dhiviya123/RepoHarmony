import io
import zipfile

from backend.extractor import extract_instructions
from backend.detector import detect_conflicts
from backend.verifier import extract_evidence, verify_conflicts


def create_zip(files):
    buffer = io.BytesIO()

    with zipfile.ZipFile(buffer, "w") as archive:
        for filename, content in files.items():
            archive.writestr(filename, content)

    return buffer.getvalue()


def test_instruction_extraction():

    zip_bytes = create_zip({
        "sample/AGENTS.md": "Run tests using pytest.",
        "sample/CLAUDE.md": "Run tests using unittest."
    })

    instructions = extract_instructions(zip_bytes)

    assert len(instructions) == 2


def test_no_instruction_files():

    zip_bytes = create_zip({
        "sample/main.py": "print('Hello')"
    })

    instructions = extract_instructions(zip_bytes)

    assert len(instructions) == 0


def test_same_test_framework():

    instructions = [
        {
            "path": "AGENTS.md",
            "content": "Run tests using pytest."
        },
        {
            "path": "CLAUDE.md",
            "content": "Run tests using pytest."
        }
    ]

    conflicts = detect_conflicts(instructions)

    assert len(conflicts) == 0


def test_different_test_frameworks():

    instructions = [
        {
            "path": "AGENTS.md",
            "content": "Run tests using pytest."
        },
        {
            "path": "CLAUDE.md",
            "content": "Run tests using unittest."
        }
    ]

    conflicts = detect_conflicts(instructions)

    assert len(conflicts) == 1


def test_evidence_verification():

    zip_bytes = create_zip({
        "sample/requirements.txt": "pytest==8.3.0"
    })

    evidence = extract_evidence(zip_bytes)

    conflicts = [
        {
            "conflict_id": "C001",
            "category": "test_command",
            "status": "potential_conflict"
        }
    ]

    verified = verify_conflicts(conflicts, evidence)

    assert len(verified) == 1

    assert verified[0]["verification_status"] == "partially_supported"

    assert len(verified[0]["evidence"]) == 1


def test_missing_evidence():

    zip_bytes = create_zip({
        "sample/main.py": "print('Hello')"
    })

    evidence = extract_evidence(zip_bytes)

    conflicts = [
        {
            "conflict_id": "C001",
            "category": "test_command",
            "status": "potential_conflict"
        }
    ]

    verified = verify_conflicts(conflicts, evidence)

    assert verified[0]["verification_status"] == "insufficient_evidence"