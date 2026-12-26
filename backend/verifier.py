import io
import zipfile


EVIDENCE_FILES = {
    "requirements.txt",
    "pyproject.toml",
    "pytest.ini",
    "setup.cfg"
}


def extract_evidence(zip_bytes):
    evidence = []

    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:

        for name in archive.namelist():

            normalized = name.replace("\\", "/")

            filename = normalized.split("/")[-1]

            if filename not in EVIDENCE_FILES:
                continue

            with archive.open(name) as file:
                content = file.read().decode(
                    "utf-8",
                    errors="replace"
                )

            evidence.append({
                "path": normalized,
                "content": content
            })

    return evidence


def verify_conflicts(conflicts, evidence):

    verified = []

    for conflict in conflicts:

        findings = []

        if conflict["category"] == "test_command":

            for item in evidence:

                content = item["content"].lower()

                if "pytest" in content:
                    findings.append({
                        "file": item["path"],
                        "finding": "pytest is referenced in repository configuration"
                    })

                if "unittest" in content:
                    findings.append({
                        "file": item["path"],
                        "finding": "unittest is referenced in repository configuration"
                    })

        verified.append({
            **conflict,
            "verification_status": (
                "partially_supported"
                if findings else "insufficient_evidence"
            ),
            "evidence": findings
        })

    return verified
