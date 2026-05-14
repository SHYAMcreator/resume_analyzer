import re
from io import BytesIO

import fitz
import pdfplumber
from docx import Document
from rapidfuzz import fuzz


# =========================================================
# ROLE KEYWORDS
# =========================================================

ROLE_KEYWORDS = {

    "Software Engineer": [
        "python",
        "java",
        "javascript",
        "react",
        "node",
        "nodejs",
        "express",
        "mongodb",
        "sql",
        "mysql",
        "postgresql",
        "aws",
        "docker",
        "git",
        "rest api",
        "fastapi",
        "flask",
        "django",
        "html",
        "css",
        "typescript",
        "machine learning"
    ],

    "Data Scientist": [
        "python",
        "pandas",
        "numpy",
        "tensorflow",
        "machine learning",
        "deep learning",
        "statistics",
        "data analysis",
        "sql",
        "tableau",
        "power bi",
        "data visualization"
    ],

    "Product Manager": [
        "product strategy",
        "roadmap",
        "agile",
        "scrum",
        "jira",
        "stakeholder management",
        "analytics",
        "market research",
        "leadership",
        "user stories"
    ],

    "DevOps Engineer": [
        "docker",
        "kubernetes",
        "jenkins",
        "aws",
        "terraform",
        "linux",
        "ci cd",
        "ansible",
        "nginx",
        "monitoring"
    ],

    "UI/UX Designer": [
        "figma",
        "wireframing",
        "prototyping",
        "user research",
        "adobe xd",
        "design systems",
        "responsive design",
        "ui design",
        "ux design"
    ]
}


# =========================================================
# PDF EXTRACTION
# =========================================================

def extract_pdf_text(file_bytes):

    text = ""

    # METHOD 1 — PyMuPDF
    try:

        pdf = fitz.open(
            stream=file_bytes,
            filetype="pdf"
        )

        for page in pdf:
            text += page.get_text()

    except Exception as e:
        print("PyMuPDF Error:", e)

    # METHOD 2 — pdfplumber fallback
    if len(text.strip()) < 100:

        try:

            with pdfplumber.open(
                BytesIO(file_bytes)
            ) as pdf:

                for page in pdf.pages:

                    extracted = page.extract_text()

                    if extracted:
                        text += extracted

        except Exception as e:
            print("pdfplumber Error:", e)

    return text


# =========================================================
# DOCX EXTRACTION
# =========================================================

def extract_docx_text(file_bytes):

    try:

        doc = Document(BytesIO(file_bytes))

        text = "\n".join(
            para.text
            for para in doc.paragraphs
        )

        return text

    except Exception as e:

        print("DOCX Error:", e)

        return ""


# =========================================================
# GENERIC TEXT EXTRACTOR
# =========================================================

def extract_text(filename, file_bytes):

    filename = filename.lower()

    if filename.endswith(".pdf"):
        return extract_pdf_text(file_bytes)

    elif filename.endswith(".docx"):
        return extract_docx_text(file_bytes)

    elif filename.endswith(".txt"):

        try:
            return file_bytes.decode(
                "utf-8",
                errors="ignore"
            )

        except:
            return ""

    return ""


# =========================================================
# CLEAN TEXT
# =========================================================

def clean_text(text):

    text = text.lower()

    text = re.sub(
        r"[^a-z0-9+#.\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# =========================================================
# SECTION DETECTION
# =========================================================

SECTIONS = [
    "summary",
    "experience",
    "education",
    "skills",
    "projects",
    "certifications",
    "internships"
]


def detect_sections(text):

    found = []
    missing = []

    lower = text.lower()

    for section in SECTIONS:

        if section in lower:
            found.append(section.title())

        else:
            missing.append(section.title())

    return found, missing


# =========================================================
# KEYWORD MATCHING
# =========================================================

def keyword_match_score(
    resume_text,
    keywords
):

    # Prevent crash
    if not keywords:
        return [], 0

    matched = []

    words = resume_text.split()

    for keyword in keywords:

        keyword = keyword.lower()

        # Exact match
        if keyword in resume_text:

            matched.append(keyword)

            continue

        # Fuzzy match
        for word in words:

            similarity = fuzz.ratio(
                keyword,
                word
            )

            if similarity > 85:

                matched.append(keyword)

                break

    matched = list(set(matched))

    percentage = int(
        (len(matched) / len(keywords)) * 100
    )

    return matched, percentage


# =========================================================
# ATS SCORE
# =========================================================

def calculate_ats(
    keyword_percent,
    sections_found,
    resume_length
):

    section_score = min(
        20,
        len(sections_found) * 3
    )

    length_score = 10 if resume_length > 300 else 5

    final = (
        keyword_percent * 0.7
        + section_score
        + length_score
    )

    return min(100, int(final))


# =========================================================
# MAIN ANALYZER
# =========================================================

def analyze_resume_file(
    filename,
    file_bytes,
    role
):

    # ---------------------------------
    # EXTRACT TEXT
    # ---------------------------------

    raw_text = extract_text(
        filename,
        file_bytes
    )

    print("\n========== EXTRACTED TEXT ==========\n")
    print(raw_text[:3000])
    print("\n====================================\n")

    # ---------------------------------
    # EMPTY CHECK
    # ---------------------------------

    if not raw_text.strip():

        return {
            "score": 0,
            "fitRating": "Unreadable Resume",
            "fitPercentage": 0,
            "matchedKeywords": [],
            "missingSections": [],
            "suggestions": [
                "Resume text could not be extracted.",
                "Try uploading DOCX instead of PDF."
            ],
            "role": role,
            "summary": "Unable to parse resume."
        }

    # ---------------------------------
    # CLEAN TEXT
    # ---------------------------------

    cleaned = clean_text(raw_text)

    # ---------------------------------
    # GET KEYWORDS
    # ---------------------------------

    if role in ROLE_KEYWORDS:

        keywords = ROLE_KEYWORDS[role]

    else:
        # Custom role
        keywords = role.lower().split()

    # ---------------------------------
    # KEYWORD MATCH
    # ---------------------------------

    matched, match_percent = keyword_match_score(
        cleaned,
        keywords
    )

    # ---------------------------------
    # SECTION ANALYSIS
    # ---------------------------------

    found_sections, missing_sections = detect_sections(
        raw_text
    )

    # ---------------------------------
    # ATS SCORE
    # ---------------------------------

    ats_score = calculate_ats(
        match_percent,
        found_sections,
        len(cleaned)
    )

    # ---------------------------------
    # FIT LABEL
    # ---------------------------------

    if ats_score >= 85:
        fit = "Excellent"

    elif ats_score >= 70:
        fit = "Good"

    elif ats_score >= 50:
        fit = "Average"

    else:
        fit = "Needs Improvement"

    # ---------------------------------
    # SUGGESTIONS
    # ---------------------------------

    suggestions = []

    if match_percent < 60:

        suggestions.append(
            "Add more role-specific technical keywords."
        )

    if "Projects" in missing_sections:

        suggestions.append(
            "Include strong project descriptions."
        )

    if "Skills" in missing_sections:

        suggestions.append(
            "Add a dedicated technical skills section."
        )

    if len(cleaned) < 400:

        suggestions.append(
            "Resume content is too short."
        )

    # ---------------------------------
    # FINAL RESPONSE
    # ---------------------------------

    return {

        "score": ats_score,

        "fitRating": fit,

        "fitPercentage": match_percent,

        "matchedKeywords": matched,

        "missingSections": missing_sections,

        "suggestions": suggestions,

        "role": role,

        "summary": (
            f"{len(matched)} keywords matched "
            f"for {role}."
        )
    }