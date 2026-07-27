def extract_skills(text):

    skills = [
        "Python",
        "Java",
        "SQL",
        "MySQL",
        "FastAPI",
        "Django",
        "Flask",
        "Streamlit",
        "LangChain",
        "LangGraph",
        "FAISS",
        "Pandas",
        "NumPy",
        "Git",
        "GitHub",
        "Docker",
        "Kubernetes",
        "AWS",
        "Azure",
        "GCP"
    ]

    found = []

    text = text.lower()

    for skill in skills:

        if skill.lower() in text:

            found.append(skill)

    return list(set(found))


def calculate_match(
    resume_skills,
    job_skills
):

    if not job_skills:
        return 0

    matched = set(resume_skills) & set(job_skills)

    score = (
        len(matched)
        /
        len(job_skills)
    ) * 100

    return round(score, 2)