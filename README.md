# Resume Analyzer

This repository contains a simple enterprise-style resume analyzer application with a FastAPI backend and a React frontend.

## Features

- User signup and login
- Resume file upload (.pdf, .docx, .txt)
- Resume analysis with ATS score, keyword matching, and section suggestions
- Enterprise dashboard-style UI

## Setup

### Backend

1. Open the terminal in the `resume_analyzer` folder.
2. Create a Python environment and activate it:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install backend dependencies:

```powershell
pip install -r backend\requirements.txt
```

4. Start the backend server:

```powershell
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

1. Open a new terminal and navigate to `frontend`:

```powershell
cd frontend
```

2. Install frontend dependencies:

```powershell
npm install
```

3. Start the React app:

```powershell
npm run dev
```

4. Open the app at `http://localhost:5173`.

## Notes

- The backend stores users in `backend/users.json` for this demo.
- The frontend sends requests to `http://localhost:8000` by default.
- Supported resume formats are PDF, DOCX, and plain text.
