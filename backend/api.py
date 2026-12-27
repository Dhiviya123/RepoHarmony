import json

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from backend.detector import detect_conflicts
from backend.verifier import extract_evidence, verify_conflicts
from backend.extractor import extract_instructions, MAX_ZIP_SIZE
from backend.validator import validate_repository_patch

app = FastAPI(title="RepoHarmony API")


def analyze_bytes(data):
    instructions = extract_instructions(data)
    conflicts = detect_conflicts(instructions)
    evidence = extract_evidence(data)
    return {
        "instruction_count": len(instructions),
        "instructions": instructions,
        "conflict_count": len(conflicts),
        "conflicts": verify_conflicts(conflicts, evidence),
    }


async def read_zip(file):
    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Please upload a ZIP file")
    return await file.read(MAX_ZIP_SIZE + 1)


@app.get("/")
def home():
    return {"message": "RepoHarmony backend running"}


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    data = await read_zip(file)
    try:
        return analyze_bytes(data)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


def validate_proposal(analysis, proposal):
    """Validate against the analyzed upload and its detected conflict."""
    if not isinstance(proposal, dict):
        raise ValueError("A proposal object is required")
    fields = ("conflict_id", "suggested_file", "original_text", "replacement_text")
    if not all(isinstance(proposal.get(key), str) and proposal[key].strip() for key in fields):
        raise ValueError("Proposal fields must contain text")
    conflict = next(
        (item for item in analysis["conflicts"] if item["conflict_id"] == proposal["conflict_id"]),
        None,
    )
    if conflict is None:
        raise ValueError("Conflict not found in this upload")
    target = proposal["suggested_file"]
    original = proposal["original_text"]
    if (target, original) not in (
        (conflict["file_a"], conflict["instruction_a"]),
        (conflict["file_b"], conflict["instruction_b"]),
    ):
        raise ValueError("Proposal does not match the detected instruction")
    files = {item["path"]: item["content"] for item in analysis["instructions"]}
    result = validate_repository_patch(
        files, target, original, proposal["replacement_text"], conflict["verification_status"]
    )
    return {
        "status": "passed" if result["valid"] else "failed",
        "message": result["reason"],
        "checks": [{"name": "Static patch validation", "status": "passed" if result["valid"] else "failed"}],
    }


@app.post("/validate")
async def validate(file: UploadFile = File(...), proposal: str = Form(...)):
    data = await read_zip(file)
    try:
        payload = json.loads(proposal)
        return validate_proposal(analyze_bytes(data), payload)
    except (ValueError, KeyError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
