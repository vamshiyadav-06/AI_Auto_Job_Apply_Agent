import streamlit as st
from database.job_repository import get_all_jobs

st.set_page_config(
    page_title="AI Job Dashboard",
    layout="wide"
)

st.title(
    "🤖 AI Auto Job Apply Dashboard"
)

jobs = get_all_jobs()

st.metric(
    "Total Jobs",
    len(jobs)
)

st.divider()

for job in jobs:

    st.write(
        f"**{job[1]}** | {job[2]}"
    )

    st.write(
        f"Score: {job[6]}"
    )

    st.write(
        f"Applied: {job[7]}"
    )

    st.write(
        job[3]
    )

    st.divider()