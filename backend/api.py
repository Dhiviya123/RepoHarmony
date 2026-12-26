from fastapi import FastAPI, UploadFile, File, HTTPException
from backend.detector import detect_conflicts
from backend.verifier import extract_evidence, verify_conflicts
from backend.extractor import extract_instructions

app = FastAPI(title="RepoHarmony API")


@app.get("/")
def home():
    return {
        "message": "RepoHarmony backend running"
    }


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a ZIP file"
        )

    try:
        data = await file.read(10 * 1024 * 1024 + 1)
        instructions = extract_instructions(data)
        conflicts = detect_conflicts(instructions)
        evidence = extract_evidence(data)
        verified_conflicts = verify_conflicts(conflicts, evidence)
        return {
    "instruction_count": len(instructions),
    "instructions": instructions,
    "conflict_count": len(conflicts),
    "conflicts": verified_conflicts
}


    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )