from database.job_repository import (
    get_all_jobs,
    update_description
)

from jobs.job_description import (
    get_description
)


def cache_descriptions():

    jobs = get_all_jobs()

    for job in jobs:

        job_id = job[0]
        url = job[3]
        description = job[4]

        if description:
            continue

        try:

            print(
                f"Fetching description..."
            )

            desc = get_description(
                url
            )

            update_description(
                job_id,
                desc
            )

            print(
                "Saved"
            )

        except Exception as e:

            print(
                f"Error: {e}"
            )


if __name__ == "__main__":

    cache_descriptions()