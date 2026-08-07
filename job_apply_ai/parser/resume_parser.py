"""PDF resume extraction and lightweight candidate-profile parsing."""

import re

import pdfplumber


TECHNOLOGIES = (
    "Python", "Java", "JavaScript", "TypeScript", "SQL", "MySQL", "PostgreSQL",
    "MongoDB", "FastAPI", "Django", "Flask", "React", "Angular", "Node.js",
    "Spring Boot", "Streamlit", "LangChain", "LangGraph", "FAISS", "Pandas",
    "NumPy", "Scikit-learn", "TensorFlow", "PyTorch", "Machine Learning",
    "Deep Learning", "LLM", "Docker", "Kubernetes", "AWS", "Azure", "GCP",
    "Git", "GitHub", "Power BI", "Tableau", "Spark", "Kafka", "REST API",
)


def extract_resume_text(pdf_source):
    """Return text from a PDF path or Streamlit uploaded-file object."""
    with pdfplumber.open(pdf_source) as pdf:
        return "\n".join(page.extract_text() or "" for page in pdf.pages)


def _section(text, names):
    pattern = rf"(?is)(?:^|\n)\s*(?:{'|'.join(names)})\s*[:\n](.*?)(?=\n\s*(?:experience|education|projects?|certifications?|skills?|technical skills?)\s*[:\n]|\Z)"
    match = re.search(pattern, text)
    return match.group(1).strip() if match else ""


def _years_of_experience(text):
    matches = re.findall(r"(\d+(?:\.\d+)?)\s*(?:\+\s*)?(?:years?|yrs?)", text, re.IGNORECASE)
    return max((float(value) for value in matches), default=0.0)


def extract_resume_profile(pdf_source):
    """Extract profile fields used by the live Naukri matcher."""
    text = extract_resume_text(pdf_source)
    text_lower = text.lower()
    skills = sorted({skill for skill in TECHNOLOGIES if skill.lower() in text_lower})
    education = _section(text, ("education", "academic background", "qualification"))
    projects = _section(text, ("projects?", "personal projects?", "academic projects?"))
    certifications = _section(text, ("certifications?", "certificates?"))
    experience = _section(text, ("experience", "work experience", "professional experience"))

    title_match = re.search(r"(?im)^\s*(?:role|job title|headline|designation)\s*[:\-]\s*(.+)$", text)
    title = title_match.group(1).strip() if title_match else ""
    if not title:
        title = next((skill for skill in ("AI Engineer", "Data Scientist", "Python Developer", "Java Developer", "Full Stack Developer") if skill.lower() in text_lower), "")

    return {
        "text": text,
        "skills": skills,
        "technologies": skills,
        "education": education,
        "experience": experience,
        "experience_years": _years_of_experience(text),
        "projects": projects,
        "certifications": certifications,
        "job_title": title,
    }
