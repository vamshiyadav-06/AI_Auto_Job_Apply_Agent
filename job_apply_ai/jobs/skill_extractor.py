SKILLS = [
    "Python",
    "SQL",
    "MySQL",
    "FastAPI",
    "Django",
    "Flask",
    "REST API",
    "Git",
    "GitHub",
    "Docker",
    "Kubernetes",
    "AWS",
    "Azure",
    "GCP",
    "LangChain",
    "LangGraph",
    "FAISS",
    "Streamlit",
    "Pandas",
    "NumPy",
    "LLM"
]


def extract_job_skills(text):

    found = []

    text = text.lower()

    for skill in SKILLS:

        if skill.lower() in text:

            found.append(skill)

    return sorted(list(set(found)))