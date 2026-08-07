from parser.resume_parser import (
    extract_resume_text
)

from ai.matcher import (
    extract_skills,
    calculate_match
)

from database.job_repository import (
    get_all_jobs,
    update_score
)


def rank_jobs(resume_text=None):

    if resume_text is None:
        resume_text = extract_resume_text("resume.pdf")

    resume_skills = extract_skills(
        resume_text
    )

    jobs = get_all_jobs()

    results = []

    for job in jobs:

        job_id = job[0]
        title = job[1]
        company = job[2]

        description = job[4]

        if not description:
            continue

        job_skills = extract_skills(
            description
        )

        score = calculate_match(
            resume_skills,
            job_skills
        )

        update_score(
            job_id,
            score
        )

        results.append(
            (
                score,
                title,
                company
            )
        )

    results.sort(
        reverse=True
    )

    return results


if __name__ == "__main__":

    rank_jobs()
