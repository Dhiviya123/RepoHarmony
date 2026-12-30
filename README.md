# 🚀 RepoHarmony
### AI-Powered Conflict Detection and Repair for Coding-Agent Instructions

**Making AI coding instructions consistent, reliable, and verifiable.**

RepoHarmony is an AI-assisted software engineering platform that detects potentially conflicting instructions across AI coding assistants, verifies repository evidence, and generates reviewable correction suggestions.

The platform combines rule-based conflict detection, Google Gemini-powered repair suggestions, static patch validation, and developer approval into a unified workflow.

---

## 📌 Overview

Modern software development increasingly relies on AI coding assistants such as GitHub Copilot, Claude Code, and Cursor.

These assistants use repository-specific instruction files to understand project requirements, coding standards, dependencies, and testing procedures.

However, maintaining multiple instruction files can introduce contradictory rules, outdated commands, and inconsistent development conventions.

RepoHarmony addresses this challenge by analysing repository instructions, identifying potential conflicts, examining supporting evidence, and suggesting corrections for developer review.

### Supported Instruction Files

- `AGENTS.md`
- `CLAUDE.md`
- `.github/copilot-instructions.md`

---

## ❗ Problem Statement

AI coding assistants depend on accurate repository instructions to perform development tasks effectively.

When multiple instruction files contain inconsistent guidance, developers may encounter:

- Contradictory testing commands.
- Conflicting framework recommendations.
- Inconsistent file modification restrictions.
- Outdated repository instructions.
- Increased debugging and maintenance effort.

There is a need for a unified mechanism to identify these inconsistencies, validate instructions against actual repository evidence, and provide reliable correction suggestions.

---

## 💡 Proposed Solution

RepoHarmony provides an integrated workflow for analysing and reviewing AI coding-agent instructions.

### How It Works

1. **Repository Upload:** Developers upload their software repository as a ZIP file.
2. **Instruction Extraction:** The backend identifies and extracts supported AI instruction files.
3. **Conflict Detection:** The system compares related instructions and identifies potential inconsistencies.
4. **Evidence Verification:** Repository configurations and dependencies are inspected to gather supporting evidence.
5. **AI-Assisted Repair:** Google Gemini generates explanations and suggested instruction corrections.
6. **Static Patch Validation:** The backend checks whether proposed replacements can be applied to the intended instruction files.
7. **Developer Review:** Developers can inspect the proposed changes and approve or reject them.

### Application Workflow

```text
Repository Upload
       ↓
Instruction Extraction
       ↓
Conflict Detection
       ↓
Evidence Verification
       ↓
Gemini AI Repair
       ↓
Static Patch Validation
       ↓
Developer Approval / Rejection
```

---

## ✨ Key Features

### 1. Multi-Assistant Instruction Analysis
Analyses instruction files used by different AI coding assistants.

### 2. Three-Category Conflict Detection
Identifies potential conflicts involving:
- Testing commands (pytest vs unittest).
- Backend frameworks (Flask vs Django).
- File modification restrictions.

### 3. Repository-Grounded Evidence
Examines actual repository files and configurations to support detected findings.

### 4. Gemini-Powered AI Repair Suggestions
Uses Google Gemini to generate explanations and proposed instruction corrections.

### 5. Static Patch Validation
Checks proposed text replacements while preserving unrelated instructions.

### 6. Human-in-the-Loop Review
Allows developers to inspect, approve, or reject suggested modifications.

### 7. Interactive Dashboard
Provides a centralized interface for repository analysis, evidence inspection, repair suggestions, and validation results.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| AI Integration | Google Gemini |
| Conflict Detection | Rule-Based Analysis |
| Repository Processing | Python ZIP Libraries |
| Evidence Verification | Repository and Configuration Analysis |
| Patch Validation | Python |
| Automated Testing | Pytest |
| Version Control | Git and GitHub |
| Deployment | Render |

---

## 🏗️ Project Architecture

RepoHarmony consists of three primary components.

### 1. Frontend

Built using Streamlit.

Responsible for:
- Repository ZIP uploads.
- Analysis dashboard.
- Conflict visualization.
- Evidence display.
- AI repair interface.
- Developer approval and rejection.

### 2. Backend

Built using Python and FastAPI.

Responsible for:
- Repository instruction extraction.
- Conflict detection.
- Evidence verification.
- Static patch validation.
- Structured API responses.

### 3. AI Integration

Google Gemini assists with:
- Explaining detected conflicts.
- Generating correction suggestions.
- Supporting developer review.

---

## 📂 Project Structure

```text
RepoHarmony/
│
├── backend/
│   ├── __init__.py
│   ├── api.py
│   ├── extractor.py
│   ├── detector.py
│   ├── verifier.py
│   └── validator.py
│
├── frontend/
│   ├── assets/
│   ├── ai_repair.py
│   └── app.py
│
├── tests/
│   ├── test_backend.py
│   └── test_patch_cases.py
│
├── test_validator.py
├── requirements.txt
├── .gitignore
└── README.md
```

### Folder Description

| File / Folder | Description |
|---|---|
| `backend/` | Handles repository extraction, conflict detection, evidence verification and patch validation. |
| `frontend/` | Contains the Streamlit application and frontend resources. |
| `frontend/assets/` | Stores frontend assets used by the application. |
| `frontend/app.py` | Main application interface and dashboard. |
| `frontend/ai_repair.py` | Handles Gemini-powered AI repair suggestions. |
| `tests/` | Contains automated test cases. |
| `test_validator.py` | Contains additional patch validator tests. |
| `requirements.txt` | Lists the required Python dependencies. |
| `.gitignore` | Specifies files and directories excluded from Git tracking. |
| `README.md` | Contains project documentation and setup instructions. |

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3
- Git
- Google Gemini API key for AI-assisted repair functionality

### Step 1: Clone the Repository

```bash
git clone https://github.com/Dhiviya123/RepoHarmony.git
```

### Step 2: Navigate to the Project Directory

```bash
cd RepoHarmony
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5: Configure Gemini

Configure your Gemini API key using the environment variable or secrets configuration expected by the application.

**Important:** Never commit API keys or credential files to GitHub.

### Step 6: Start the Backend

```bash
python -m uvicorn backend.api:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

API Documentation:

`http://127.0.0.1:8000/docs`

### Step 7: Start the Frontend

Open another terminal:

```bash
python -m streamlit run frontend/app.py
```

Open the application:

`http://localhost:8501`

---

## 🧪 Testing and Validation

RepoHarmony includes automated tests for:

- Instruction extraction.
- Conflict detection.
- Repository evidence verification.
- Missing evidence handling.
- Valid patch replacements.
- Invalid or ambiguous replacements.
- Preservation of unrelated instructions.

Run the test suite using:

```bash
python -m pytest -q
```

### Validation Scope

RepoHarmony currently supports static patch validation.

A successful static validation indicates that a proposed text replacement satisfies the implemented structural checks.

It does not guarantee semantic correctness or that repository tests will pass.

---

## 🖥️ Application Screenshots

### 1. Homepage and Dashboard

<img width="958" height="491" alt="image" src="https://github.com/user-attachments/assets/722cafe0-2f34-44b7-8bc1-97e917428b57" />


### 2. Repository Analysis

<img width="949" height="497" alt="image" src="https://github.com/user-attachments/assets/16e48d22-b5f0-4112-9644-03f8f8c92127" />


### 3. Conflict Detection

RepoHarmony identifies potential conflicts across supported instruction categories.

<img width="950" height="497" alt="image" src="https://github.com/user-attachments/assets/2944dff5-2a4d-426e-af5d-478e52566e8d" />


### 4. Repository Evidence Verification

The system examines repository configurations and dependencies to identify evidence relevant to detected conflicts.

<img width="606" height="464" alt="image" src="https://github.com/user-attachments/assets/d144ed9d-6ef2-49a5-a728-b671dbcaef39" />


### 5. Gemini-Powered AI Repair

Google Gemini generates explanations and proposed corrections based on detected conflicts and available evidence.

<img width="959" height="479" alt="image" src="https://github.com/user-attachments/assets/636e9375-9613-4f9e-a8b0-d85e4500cd11" />


### 6. Patch Validation and Developer Approval

Developers can review proposed changes and their validation results before accepting or rejecting them.

<img width="920" height="448" alt="image" src="https://github.com/user-attachments/assets/8d145329-0650-48dd-8f7e-5a9ab159db53" />


---

## 🌐 Live Application

Explore RepoHarmony:

**https://repoharmony-1.onrender.com/**

---

## 🏆 Hackathon Recognition

### Top 25 Teams Out of 162 Participating Teams

RepoHarmony was selected among the Top 25 teams in our hackathon.

---

## 🚀 Future Enhancements

- Advanced semantic conflict detection.
- Support for additional AI coding-agent instruction formats.
- Support for more programming languages.
- Restricted Docker-based execution verification.
- More comprehensive repository evidence analysis.
- Automated GitHub repository integration.
- Evaluation of repair accuracy and false-positive rates.
- Continuous monitoring of instruction changes.
- Behaviour-based verification of AI coding-agent compliance.

---

## ⚠️ Current Limitations

- Conflict detection focuses on selected instruction categories.
- Different instructions are reported as potential conflicts rather than automatically verified contradictions.
- Repository evidence does not always establish which instruction is correct.
- Static patch validation does not replace execution-based verification.
- Developer review remains necessary before accepting proposed corrections.

---

## 💬 Conclusion

RepoHarmony aims to improve the reliability of AI-assisted software development by identifying potentially conflicting repository instructions, examining supporting evidence, and enabling reviewable AI-assisted corrections.

By combining conflict detection, repository analysis, Gemini-powered repair suggestions, and static patch validation, RepoHarmony provides a practical foundation for maintaining more consistent AI coding instructions.

**RepoHarmony — Harmonizing Instructions. Empowering AI Development.**
