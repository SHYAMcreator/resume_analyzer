from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form
)

from fastapi.middleware.cors import CORSMiddleware

from analyze import analyze_resume_file


app = FastAPI()


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# ROOT
# =========================================================

@app.get("/")
async def root():

    return {
        "message": "Resume Analyzer API Running"
    }


# =========================================================
# ANALYZE ROUTE
# =========================================================

@app.post("/analyze")
async def analyze_resume(

    file: UploadFile = File(...),

    role: str = Form(...)

):

    try:

        file_bytes = await file.read()

        result = analyze_resume_file(
            file.filename,
            file_bytes,
            role
        )

        return result

    except Exception as e:

        print("SERVER ERROR:", e)

        return {
            "score": 0,
            "fitRating": "Error",
            "fitPercentage": 0,
            "matchedKeywords": [],
            "missingSections": [],
            "suggestions": [
                "Server failed to analyze resume."
            ],
            "role": role,
            "summary": str(e)
        }