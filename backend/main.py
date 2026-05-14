from io import BytesIO
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr

from analyze import analyze_resume_file
from user_store import create_user, verify_user

app = FastAPI(
    title="Resume Analyzer API",
    description="FastAPI microservice for resume upload, analysis, ATS scoring, and user authentication.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AuthRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    message: str
    token: Optional[str] = None


class AnalyzeResponse(BaseModel):
    score: int
    fitRating: str
    fitPercentage: int
    suggestions: list[str]
    missingSections: list[str]
    matchedKeywords: list[str]
    role: str
    summary: str


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "message": "Resume Analyzer API is running."}


@app.post("/api/auth/signup", response_model=AuthResponse)
async def signup(request: AuthRequest):
    success = create_user(request.email, request.password)
    if not success:
        raise HTTPException(status_code=400, detail="A user with that email already exists.")
    token = request.email
    return {"message": "Signup successful.", "token": token}


@app.post("/api/auth/login", response_model=AuthResponse)
async def login(request: AuthRequest):
    verified = verify_user(request.email, request.password)
    if not verified:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    token = request.email
    return {"message": "Login successful.", "token": token}


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_resume(
    file: UploadFile = File(...),
    jobRole: str = Form(...),
    authToken: Optional[str] = Form(None),
):
    if not authToken:
        raise HTTPException(status_code=401, detail="Authentication token is required.")

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    result = analyze_resume_file(file.filename, file_bytes, jobRole)
    if result is None:
        raise HTTPException(status_code=400, detail="Unable to analyze this resume format.")

    return result
