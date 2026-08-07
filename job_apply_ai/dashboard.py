import streamlit as st

from ai.matcher import extract_skills
from database.job_repository import get_all_jobs, mark_applied
from jobs.rank_jobs import rank_jobs
from parser.resume_parser import extract_resume_text


st.set_page_config(
    page_title="Job Match Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .block-container { max-width: 1200px; padding-top: 2.5rem; }
        .job-card { border: 1px solid #e6e8ef; border-radius: 14px; padding: 1rem 1.2rem; margin-bottom: .8rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def experience_is_suitable(title, experience_years):
    """Avoid recommending roles whose title clearly exceeds the selected level."""
    title = (title or "").lower()
    senior_terms = ("senior", "lead", "manager", "architect", "principal", "director", "staff")
    return not (experience_years < 3 and any(term in title for term in senior_terms))


st.title("AI Job Match Dashboard")
st.caption("Upload a resume, rank matching roles, then review and apply on LinkedIn.")

with st.sidebar:
    st.header("Candidate profile")
    uploaded_resume = st.file_uploader("Resume (PDF)", type=["pdf"])
    experience_years = st.selectbox("Years of experience", [0, 1, 2, 3, 4, 5, 7, 10])
    min_score = st.slider("Minimum match score", 0, 100, 40)

    if uploaded_resume:
        try:
            resume_text = extract_resume_text(uploaded_resume)
            st.session_state.resume_text = resume_text
            st.session_state.resume_name = uploaded_resume.name
            skills = extract_skills(resume_text)
            st.success(f"Resume loaded: {uploaded_resume.name}")
            st.caption("Detected skills: " + (", ".join(sorted(skills)) or "None"))
        except Exception:
            st.error("We could not read that PDF. Please upload a text-based PDF.")

    can_rank = bool(st.session_state.get("resume_text"))
    if st.button("Rank jobs", type="primary", disabled=not can_rank, use_container_width=True):
        with st.spinner("Matching your resume to saved job descriptions..."):
            rank_jobs(st.session_state.resume_text)
        st.success("Rankings updated.")

    st.divider()
    st.caption("Applications open for your review. Submit only after verifying each LinkedIn form.")

jobs = get_all_jobs()
visible_jobs = [
    job for job in jobs
    if job[6] >= min_score and experience_is_suitable(job[1], experience_years)
]
visible_jobs.sort(key=lambda job: job[6], reverse=True)

total, ranked, applied = st.columns(3)
total.metric("Saved jobs", len(jobs))
ranked.metric("Matching jobs", len(visible_jobs))
applied.metric("Applied", sum(job[7] for job in jobs))

st.divider()
if not st.session_state.get("resume_text"):
    st.info("Upload your resume in the sidebar to generate personalized rankings.")
if not visible_jobs:
    st.warning("No saved jobs meet these filters yet. Lower the minimum score or collect more jobs.")

for job in visible_jobs:
    status = "Applied" if job[7] else "Ready to review"
    st.markdown('<div class="job-card">', unsafe_allow_html=True)
    header, score = st.columns([5, 1])
    header.subheader(job[1] or "Untitled role")
    header.caption(f"{job[2] or 'Company not listed'} · {status}")
    score.metric("Match", f"{job[6]:.0f}%")
    if job[5]:
        st.caption("Job skills: " + job[5])

    review, update_status = st.columns([2, 1])
    if job[3]:
        review.link_button("Review on LinkedIn", job[3], use_container_width=True)
    else:
        review.button("Link unavailable", disabled=True, use_container_width=True)
    if not job[7] and update_status.button("Mark applied", key=f"applied-{job[0]}", use_container_width=True):
        mark_applied(job[0])
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
