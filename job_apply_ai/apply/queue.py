from database.job_repository import get_top_jobs


def build_queue():

    jobs = get_top_jobs(20)

    print("\n===== APPLY QUEUE =====\n")

    for job in jobs:

        print(
            f"{job[4]}% | "
            f"{job[1]} | "
            f"{job[2]}"
        )

    return jobs


if __name__ == "__main__":
    build_queue()