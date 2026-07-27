from jobs.linkedin import (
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
        "\nSTEP 1: SCRAPING JOBS\n"
    )

    search_jobs()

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