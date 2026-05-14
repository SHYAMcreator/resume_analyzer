import re
from io import BytesIO

from pypdf import PdfReader
from docx import Document

JOB_KEYWORDS = {
    "Software Engineer": [
        "python", "java", "javascript", "react", "docker", "aws", "sql", "git", "api", "microservices", "cloud",
        "software development", "backend", "frontend", "rest", "architecture",
    ],
    "Data Scientist": [
        "python", "machine learning", "data analysis", "statistics", "pandas", "numpy", "modeling", "sql",
        "visualization", "deep learning", "regression", "tensorflow", "scikit-learn",
    ],
    "Product Manager": [
        "roadmap", "stakeholder", "product strategy", "agile", "scrum", "user research", "market research",
        "prioritization", "feature definition", "go-to-market", "product launch",
    ],
    "DevOps Engineer": [
        "docker", "kubernetes", "ci/cd", "aws", "azure", "terraform", "ansible", "monitoring", "linux",
        "bash", "scripting", "infrastructure", "automation", "deployment",
    ],
    "UI/UX Designer": [
        "design", "ux", "ui", "figma", "sketch", "wireframes", "prototyping", "user experience",
        "visual design", "interaction design", "usability", "research",
    ],
}

SECTION_PATTERNS = {
    "Summary": [r"summary", r"professional summary", r"profile", r"about me", r"overview"],
    "Experience": [r"experience", r"professional experience", r"work history", r"career history"],
    "Education": [r"education", r"academic", r"degree", r"qualifications"],
    "Skills": [r"skills", r"technical skills", r"programming skills", r"core competencies"],
}


def _extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(file_bytes))
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)
    return "\n".join(pages)


def _extract_text_from_docx(file_bytes: bytes) -> str:
    document = Document(BytesIO(file_bytes))
    paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
    return "\n".join(paragraphs)


def _extract_text_from_text(file_bytes: bytes) -> str:
    try:
        return file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return file_bytes.decode("latin-1", errors="ignore")


def extract_resume_text(filename: str, file_bytes: bytes) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return _extract_text_from_pdf(file_bytes)
    if lower.endswith(".docx"):
        return _extract_text_from_docx(file_bytes)
    if lower.endswith(".txt"):
        return _extract_text_from_text(file_bytes)
    return ""


def _normalize_text(text: str) -> str:
    return re.sub(r"[^a-z0-9\s]", " ", text.lower())


def _find_sections(text: str) -> tuple[list[str], list[str]]:
    found = []
    missing = []
    for section, patterns in SECTION_PATTERNS.items():
        if any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns):
            found.append(section)
        else:
            missing.append(section)
    return found, missing


def _build_keywords(job_role: str) -> list[str]:
    if job_role in JOB_KEYWORDS:
        return JOB_KEYWORDS[job_role]
    fallback = [token.strip() for token in re.split(r"[\s,-]+", job_role.lower()) if token.strip()]
    return list(dict.fromkeys(fallback))[:12]


def _score_resume(text: str, role_keywords: list[str], sections_found: list[str]) -> tuple[int, int, list[str]]:
    normalized = _normalize_text(text)
    matched_keywords = [kw for kw in role_keywords if kw in normalized]
    match_count = len(matched_keywords)
    section_points = len(sections_found) * 10
    length_points = min(30, max(0, len(normalized.split()) - 120)) // 2
    raw_score = match_count * 8 + section_points + length_points
    score = min(100, max(15, raw_score))
    keyword_factor = int((match_count / max(1, len(role_keywords))) * 100)
    fit_percentage = min(100, max(10, keyword_factor + len(sections_found) * 6))
    return score, fit_percentage, matched_keywords


def _build_suggestions(text: str, job_role: str, missing_sections: list[str], matched_keywords: list[str]) -> list[str]:
    suggestions: list[str] = []
    if missing_sections:
        suggestions.append(f"Add or expand these sections: {', '.join(missing_sections)}.")
    if len(text.split()) < 250:
        suggestions.append("Your resume is concise; include more detailed achievements and results.")
    if len(matched_keywords) < 3:
        suggestions.append(f"Include stronger {job_role} terminology and keywords to increase ATS relevancy.")
    if "skills" not in [section.lower() for section in missing_sections] and len(matched_keywords) >= 3:
        suggestions.append("Highlight the most relevant skills and technologies near the top of the resume.")
    return suggestions


def analyze_resume_file(filename: str, file_bytes: bytes, job_role: str) -> dict | None:
    text = extract_resume_text(filename, file_bytes)
    if not text.strip():
        return None

    normalized_text = _normalize_text(text)
    sections_found, missing_sections = _find_sections(text)
    role_keywords = _build_keywords(job_role)
    score, fit_percentage, matched_keywords = _score_resume(normalized_text, role_keywords, sections_found)

    if fit_percentage >= 80:
        fit_rating = "Strong fit"
    elif fit_percentage >= 60:
        fit_rating = "Good fit"
    elif fit_percentage >= 40:
        fit_rating = "Fair fit"
    else:
        fit_rating = "Needs improvement"

    suggestions = _build_suggestions(text, job_role, missing_sections, matched_keywords)
    summary = (
        f"Your resume shows {len(sections_found)} of {len(SECTION_PATTERNS)} enterprise sections and matches {len(matched_keywords)} "
        f"keywords for a {job_role} role."
    )

    return {
        "score": score,
        "fitRating": fit_rating,
        "fitPercentage": fit_percentage,
        "suggestions": suggestions,
        "missingSections": missing_sections,
        "matchedKeywords": matched_keywords,
        "role": job_role,
        "summary": summary,
    }
