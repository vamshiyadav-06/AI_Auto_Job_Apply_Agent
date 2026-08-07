from jobs.naukri import (
    search_jobs
)

from jobs.cache_descriptions import (
    cache_descriptions
)

from jobs.rank_jobs import (
    rank_jobs
)


def run():

    print(
        "\nSTEP 1: COLLECTING RECENT NAUKRI JOBS\n"
    )

    search_jobs("Python Developer", "Hyderabad")

    print(
        "\nSTEP 2: CACHING DESCRIPTIONS\n"
    )

    cache_descriptions()

    print(
        "\nSTEP 3: RANKING JOBS\n"
    )

    rank_jobs()

    print(
        "\nDONE\n"
    )


if __name__ == "__main__":

    run()
