import logging

import streamlit as st

from ai.matcher import match_job_to_resume
from database.job_repository import save_live_jobs
from jobs.scraper import LiveSearchError, collect_live_jobs
from parser.resume_parser import extract_resume_profile

logging.basicConfig(level=logging.INFO)

st.set_page_config(page_title="Naukri Live Job Match", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
    .block-container { max-width: 1220px; padding-top: 2.3rem; }
    .job-card { border: 1px solid #e7eaf0; border-radius: 14px; padding: 1rem 1.2rem; margin: .75rem 0; }
    .skill { background: #eef5ff; border-radius: 999px; padding: .15rem .5rem; margin-right: .25rem; font-size: .83rem; }
</style>
""", unsafe_allow_html=True)


def _run_live_search(keywords, location, experience_years, headless):
    profile = st.session_state.get("resume_profile")
    if not profile:
        st.error("Upload a readable resume before collecting live jobs.")
        return
    query_parts = [keywords.strip(), profile.get("job_title", ""), " ".join(profile.get("skills", [])[:4])]
    query = " ".join(dict.fromkeys(part for part in query_parts if part))
    if not query:
        st.error("Enter job keywords or add a job title/skills to your resume.")
        return
    try:
        with st.spinner("Launching browser and collecting live Naukri jobs..."):
            result = collect_live_jobs(query, location, experience_years, headless=headless)
        jobs = [match_job_to_resume(profile, job) for job in result.jobs]
        st.session_state.live_jobs = sorted(jobs, key=lambda job: job["match_score"], reverse=True)
        st.session_state.search_logs = result.logs
        st.success(f"Found and scored {len(jobs)} live jobs in {result.elapsed_seconds}s.")
    except LiveSearchError as error:
        st.session_state.live_jobs = []
        st.error(str(error))


st.title("Naukri Live Job Match")
st.caption("Search current Naukri listings, score them against your uploaded resume, then save only the results you want to keep.")

with st.sidebar:
    st.header("Candidate and search")
    uploaded_resume = st.file_uploader("Resume (PDF)", type=["pdf"])
    experience_years = st.selectbox("Years of experience", [0, 1, 2, 3, 4, 5, 7, 10])
    job_keywords = st.text_input("Keywords (optional)", value="Python Developer")
    job_location = st.text_input("Preferred location", value="Hyderabad")
    headless = st.checkbox("Run browser headless", value=False, help="Keep off while developing so you can see Naukri and any CAPTCHA.")

    if uploaded_resume:
        try:
            profile = extract_resume_profile(uploaded_resume)
            st.session_state.resume_profile = profile
            st.success(f"Resume loaded: {uploaded_resume.name}")
            st.caption("Skills: " + (", ".join(profile["skills"]) or "No supported skills detected"))
        except Exception as error:
            st.error(f"Could not read this resume: {error}")

    collect = st.button("Collect last 48-hour jobs", type="primary", use_container_width=True)
    refresh = st.button("Refresh Live Jobs", use_container_width=True)
    if collect or refresh:
        _run_live_search(job_keywords, job_location, experience_years, headless)

    if st.session_state.get("live_jobs"):
        if st.button("Save displayed jobs", use_container_width=True):
            count = save_live_jobs(st.session_state.live_jobs)
            st.session_state.search_logs.append(f"Number saved: {count}")
            st.success(f"Saved {count} extracted jobs to the database.")

    st.divider()
    st.caption("Live search logs")
    for entry in st.session_state.get("search_logs", []):
        st.caption(entry)

jobs = st.session_state.get("live_jobs", [])
total, best, fresh = st.columns(3)
total.metric("Live jobs", len(jobs))
best.metric("Top match", f"{jobs[0]['match_score']}%" if jobs else "—")
fresh.metric("Age filter", "Last 48 hours")

if not st.session_state.get("resume_profile"):
    st.info("Upload a resume, then collect fresh Naukri jobs. Live results appear here before anything is saved.")
elif not jobs:
    st.info("No live results yet. Click “Collect last 48-hour jobs” to start a search.")

for index, job in enumerate(jobs):
    st.markdown('<div class="job-card">', unsafe_allow_html=True)
    left, right = st.columns([5, 1])
    if job.get("company_logo"):
        logo, heading = left.columns([1, 8])
        logo.image(job["company_logo"], width=42)
    else:
        heading = left
    heading.subheader(job["title"])
    heading.caption(" · ".join(item for item in [job.get("company"), job.get("location"), job.get("posted_at")] if item))
    right.metric("Match", f"{job['match_score']}%")
    details, actions = st.columns([4, 1])
    details.write(f"**Experience:** {job.get('experience_required') or 'Not listed'}  |  **Salary:** {job.get('salary') or 'Not listed'}")
    if job.get("matched_skills"):
        details.write("**Matching skills:** " + ", ".join(job["matched_skills"]))
    if job.get("missing_skills"):
        details.write("**Missing skills:** " + ", ".join(job["missing_skills"]))
    if job.get("apply_url"):
        actions.link_button("Apply on Naukri", job["apply_url"], use_container_width=True)
    with st.expander("View description", expanded=False):
        st.write(job.get("description") or "No description was available from the listing.")
    st.markdown("</div>", unsafe_allow_html=True)
