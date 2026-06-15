"""
AI Learning & Career Assistant — Streamlit Frontend
Run: streamlit run frontend/streamlit_app.py
"""
import streamlit as st

st.set_page_config(page_title="AI Career Assistant", layout="wide")

st.title("🎓 AI Learning & Career Assistant")
st.caption("Upload your resume and get personalised career recommendations powered by AI.")

st.sidebar.title("Navigation")
st.sidebar.info("Use the pages in the sidebar to navigate through the app.")

# --- User Profile Form ---
st.header("1. Your Profile")

col1, col2 = st.columns(2)
with col1:
    name = st.text_input("Full Name")
    career_goal = st.text_area("Career Goal", placeholder="e.g. Become an ML Engineer specialising in NLP")
with col2:
    skills = st.multiselect(
        "Your Current Skills",
        options=["Python", "SQL", "Machine Learning", "Deep Learning", "NLP",
                 "Docker", "JavaScript", "React", "FastAPI", "Pandas", "NumPy"],
        default=[]
    )
    interests = st.multiselect(
        "Your Interests / Domains",
        options=["AI/ML", "Data Science", "NLP", "Computer Vision", "Backend", "DevOps"],
        default=[]
    )

# --- Resume Upload ---
st.header("2. Upload Your Resume")
resume_file = st.file_uploader("Upload PDF Resume", type=["pdf"])
st.caption("🔒 Your resume is processed locally and not stored.")

# --- Submit ---
if st.button("🚀 Get Recommendations", type="primary"):
    if not name or not career_goal or not resume_file:
        st.warning("Please fill in all fields and upload your resume.")
    else:
        with st.spinner("Analysing your profile..."):
            # TODO: Call FastAPI backend
            st.info("Backend integration coming soon — implement in api/routes.py")

        # TODO: Display results with confidence scores, skill gaps, roadmap
        st.success("Recommendations will appear here once the backend is connected.")
