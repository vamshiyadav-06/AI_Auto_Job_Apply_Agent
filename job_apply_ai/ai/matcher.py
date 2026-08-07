"""Deterministic, explainable resume-to-job matching."""

import re

from parser.resume_parser import TECHNOLOGIES


def extract_skills(text):
    text = (text or "").lower()
    return sorted({skill for skill in TECHNOLOGIES if skill.lower() in text})


def _required_years(value):
    numbers = [float(item) for item in re.findall(r"\d+(?:\.\d+)?", value or "")]
    return min(numbers) if numbers else 0.0


def _overlap_score(left, right):
    left, right = set(left), set(right)
    return len(left & right) / len(right) if right else 0.5


def match_job_to_resume(profile, job):
    job_text = " ".join(str(job.get(key, "")) for key in ("title", "description", "required_skills", "experience_required"))
    required_skills = job.get("required_skills") or extract_skills(job_text)
    resume_skills = profile.get("skills", [])
    matched_skills = sorted(set(resume_skills) & set(required_skills))
    missing_skills = sorted(set(required_skills) - set(resume_skills))

    skill_score = _overlap_score(resume_skills, required_skills)
    required_years = _required_years(job.get("experience_required"))
    candidate_years = profile.get("experience_years", 0.0)
    experience_score = min(candidate_years / required_years, 1.0) if required_years else 1.0
    title_score = _overlap_score(extract_skills(profile.get("job_title")), extract_skills(job.get("title")))
    project_score = _overlap_score(extract_skills(profile.get("projects")), required_skills)
    education_score = 1.0 if profile.get("education") else 0.5

    score = round(100 * (
        0.45 * skill_score + 0.20 * experience_score + 0.15 * title_score
        + 0.10 * project_score + 0.10 * education_score
    ))
    return {
        **job,
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_score": max(0, min(100, score)),
    }


def calculate_match(resume_skills, job_skills):
    """Backward-compatible skill-only score for older scripts."""
    return round(_overlap_score(resume_skills, job_skills) * 100, 2)
