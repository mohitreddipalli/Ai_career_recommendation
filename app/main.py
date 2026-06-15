import streamlit as st
from urllib.parse import quote_plus

from backend.ats_analyzer import analyze_resume
from backend.career_chatbot import build_context
from backend.career_predictor import predict_domains
from backend.career_roadmap import generate_career_roadmap
from backend.config import get_settings
from backend.data_loader import (
    ensure_catalog_loaded,
    load_learning_resources,
)
from backend.embeddings import build_user_profile_text, get_user_embedding
from backend.interview_prep import generate_questions
from backend.job_recommender_by_domain import (
    organize_jobs_by_domain,
    get_domain_recommendations,
    get_recommended_domains,
    categorize_job_by_domain,
    is_internship,
)
from backend.real_job_fetcher import get_real_job_fetcher
from backend.llm_career_bot import get_ai_response
from backend.market_intelligence import compute_market_demand, rank_with_market_score
from backend.profile_analyzer import generate_profile_summary
from backend.profile_enricher import build_enriched_profile, get_profile_summary
from backend.recommender import rank_recommendations
from backend.resume_parser import parse_resume
from backend.skill_extractor import extract_skills, extract_skill_categories, infer_specialization
from backend.skill_gap import get_missing_skills
from backend.vector_db import list_records, search_jobs, store_jobs


st.set_page_config(page_title="AI Career Assistant", layout="wide")
settings = get_settings()

st.warning(
    "AI-generated content notice: summaries, roadmap text, and interview guidance may use AI. "
    "Recommendation ranking is calculated locally from retrieved records. Verify guidance before acting."
)


def init_state():
    defaults = {
        "ready": False,
        "name": "",
        "goal": "",
        "interests": "",
        "resume_text": "",
        "skills": [],
        "enriched_profile": {},
        "profile_summary_text": "",
        "ats": {},
        "jobs": [],
        "live_internships": [],
        "recommendations": [],
        "domains": [],
        "roadmap": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_state()


def split_interests(interests_text):
    """Convert comma/newline separated interests into a clean list."""
    if isinstance(interests_text, list):
        return [item.strip() for item in interests_text if item and item.strip()]

    if not interests_text:
        return []

    return [
        item.strip()
        for item in interests_text.replace("\n", ",").split(",")
        if item.strip()
    ]


def validate_name_locally(extracted_name, user_provided_name=None):
    user_name = str(user_provided_name or "").strip()
    resume_name = str(extracted_name or "").strip()

    if user_name:
        return {
            "name": user_name,
            "confidence": 0.95,
            "source": "user_provided",
            "match": bool(resume_name and resume_name.lower() == user_name.lower()),
        }

    if resume_name and resume_name.lower() != "not found":
        return {
            "name": resume_name,
            "confidence": 0.80,
            "source": "resume_extracted",
            "match": None,
        }

    return {
        "name": "Not Found",
        "confidence": 0.0,
        "source": "not_found",
        "match": None,
    }


def clean_opportunity_record(record, default_type="job", default_domain=""):
    record_type = record.get("record_type") or default_type
    source_type = str(record.get("type", record_type)).lower()
    title = record.get("title", "N/A")
    url = record.get("url", "")

    if "intern" in source_type or is_internship(record):
        record_type = "internship"
    elif record_type == "career":
        record_type = "job"

    return {
        "id": record.get("id") or url or title,
        "record_type": record_type,
        "title": title,
        "company": record.get("company", "Unknown"),
        "location": record.get("location", "N/A"),
        "stipend": record.get("stipend") or record.get("salary", "N/A"),
        "average_salary": record.get("average_salary") or record.get("salary", ""),
        "growth_rate": record.get("growth_rate", ""),
        "duration": record.get("duration", ""),
        "domain": record.get("domain") or default_domain,
        "description": record.get("description", ""),
        "url": url,
        "source": record.get("source", "Catalog"),
        "status": record.get("status", "Active"),
        "skills_required": record.get("skills_required", []),
    }


def get_opportunity_url(item):
    url = str(item.get("url", "")).strip()
    return url if url.startswith("http") else ""


def get_search_url(item):
    query = " ".join(
        str(part).strip()
        for part in [
            item.get("title", ""),
            item.get("company", ""),
            item.get("location", ""),
            "apply",
        ]
        if str(part).strip() and str(part).strip() != "N/A"
    )
    return f"https://www.google.com/search?q={quote_plus(query)}"


def render_apply_button(item, label="Apply", search_label="Search Online"):
    url = get_opportunity_url(item)
    if url:
        st.link_button(label, url, use_container_width=True)
    else:
        st.link_button(search_label, get_search_url(item), use_container_width=True)
        st.caption("No direct apply link in this source.")


def paginate_items(items, key, page_size=10):
    total = len(items)
    if total <= page_size:
        return items, 1, 1

    total_pages = (total + page_size - 1) // page_size
    page = st.number_input(
        "Page",
        min_value=1,
        max_value=total_pages,
        value=min(st.session_state.get(key, 1), total_pages),
        step=1,
        key=key,
    )
    start = (page - 1) * page_size
    end = start + page_size
    st.caption(f"Showing {start + 1}-{min(end, total)} of {total}")
    return items[start:end], page, total_pages


st.title("AI Career Assistant")
st.caption("Resume analysis, vector search, ranked recommendations, skill gaps, roadmap, and interview prep.")

with st.sidebar:
    st.header("Profile Input")
    name = st.text_input("Name")
    goal = st.text_area("Career Goal")
    interests = st.text_input("Interests / Domains", placeholder="AI, backend, data science")
    resume = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
    consent = st.checkbox("I consent to process this resume for recommendations and AI explanations.")

    st.subheader("Career AI Assistant")
    user_question = st.text_input("Ask anything")
    generate = st.button("Generate Analysis", type="primary")


if generate:
    if not resume:
        st.error("Please upload a PDF resume.")
        st.stop()

    if not consent:
        st.error("Please provide consent before processing resume data.")
        st.stop()

    max_bytes = settings.max_resume_mb * 1024 * 1024
    if getattr(resume, "size", 0) > max_bytes:
        st.error(f"Resume is too large. Maximum allowed size is {settings.max_resume_mb} MB.")
        st.stop()

    # Parse resume
    parsed = parse_resume(resume)
    if "error" in parsed:
        st.error(parsed["error"])
        st.stop()

    # Extract skills from resume
    resume_text = parsed.get("cleaned_text", "")
    skills = extract_skills(resume_text)
    
    # Build enriched profile
    enriched_profile = build_enriched_profile(parsed, skills)

    # Validate resume/user name locally and merge form inputs back into the profile.
    name_validation = validate_name_locally(
        parsed.get("name", "Not Found"),
        name,
    )
    validated_name = str(name_validation.get("name", "")).strip()
    if not validated_name or validated_name.lower() == "not found":
        validated_name = name.strip() or enriched_profile.get("name", "Not Found")
    final_name = validated_name
    final_goal = goal.strip() or enriched_profile.get("inferred_career_goal", "Not provided")
    final_interests_list = split_interests(interests) or enriched_profile.get("inferred_interests", [])
    final_interests = ", ".join(final_interests_list)

    enriched_profile.update({
        "name": final_name,
        "name_validation": name_validation,
        "inferred_career_goal": final_goal,
        "inferred_interests": final_interests_list,
    })
    parsed["name"] = final_name
    profile_summary_text = get_profile_summary(enriched_profile)
    
    # Generate additional analysis
    ats = analyze_resume(resume_text, skills)
    roadmap = generate_career_roadmap(skills, final_goal)

    # Build profile text for embedding
    profile_text = build_user_profile_text(
        final_name,
        skills,
        f"{final_goal}. Interests: {final_interests}",
    )
    embedding = get_user_embedding(profile_text)

    # Get live jobs when API keys are configured, with the local catalog as a stable fallback.
    fetcher = get_real_job_fetcher()
    top_skill = skills[0] if skills else "developer"
    live_jobs = fetcher.get_jobs_for_role(top_skill, location="India", domain=final_goal)

    if not live_jobs:
        live_jobs = fetcher.fetch_live_jobs_from_adzuna(top_skill, pages=1)

    clean_jobs = {}
    for job in live_jobs:
        job_key = job.get("url") or job.get("title", "Unknown")
        clean_jobs[job_key] = clean_opportunity_record(
            job,
            default_type="internship" if is_internship(job) else "job",
            default_domain=final_goal,
        )

    if clean_jobs:
        store_jobs(list(clean_jobs.values()))

    catalog_jobs = ensure_catalog_loaded()
    jobs = list_records() or catalog_jobs
    search_results = search_jobs(embedding, n_results=30)

    resources = load_learning_resources()
    profile = {"skills": skills, "embedding": embedding, "goal": final_goal}
    recs = rank_recommendations(profile, jobs, search_results, resources)
    recs = rank_with_market_score(recs, compute_market_demand(jobs))
    
    # Add record_type to each recommendation based on the job's record_type
    for rec in recs:
        job_obj = rec.get("job", {})
        rec["record_type"] = job_obj.get("record_type", "job")

    # Store in session state
    st.session_state.profile = parsed
    st.session_state.enriched_profile = enriched_profile
    st.session_state.profile_summary_text = profile_summary_text
    st.session_state.name = final_name
    st.session_state.goal = final_goal
    st.session_state.interests = final_interests
    st.session_state.resume_text = resume_text
    st.session_state.skills = skills
    st.session_state.ats = ats
    st.session_state.roadmap = roadmap
    st.session_state.jobs = jobs
    st.session_state.recommendations = recs
    st.session_state.domains = predict_domains(recs)
    st.session_state.ready = True


if not st.session_state.ready:
    st.info("Upload a resume, enter your goal, consent to processing, and click Generate Analysis.")
    st.stop()


if user_question:
    context = build_context(
        st.session_state.skills,
        st.session_state.recommendations[:5],
        st.session_state.domains,
    )
    st.sidebar.success(get_ai_response(user_question, context))


tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    ["Profile", "Roadmap", "Jobs", "Internships", "Domains", "Interview"]
)

with tab1:
    profile = st.session_state.profile
    enriched = st.session_state.enriched_profile
    st.subheader("Candidate Profile - Comprehensive Analysis")

    # Display enriched profile info
    if enriched:
        col1, col2 = st.columns(2)
        with col1:
            st.write("### Personal Information")
            st.write(f"**Name:** {enriched.get('name', 'N/A')}")
            name_validation = enriched.get("name_validation", {})
            if name_validation:
                try:
                    confidence = float(name_validation.get("confidence", 0))
                except (TypeError, ValueError):
                    confidence = 0
                source = name_validation.get("source", "validated")
                st.caption(f"Name source: {source} ({confidence:.0%} confidence)")
            st.write(f"**Email:** {enriched.get('email', 'N/A')}")
            st.write(f"**Phone:** {enriched.get('phone', 'N/A')}")
            if enriched.get('linkedin') != 'Not Found':
                st.write(f"**LinkedIn:** {enriched.get('linkedin', 'N/A')}")
            if enriched.get('github') != 'Not Found':
                st.write(f"**GitHub:** {enriched.get('github', 'N/A')}")
        
        with col2:
            st.write("### Professional Profile")
            st.write(f"**Current Role:** {enriched.get('job_title', 'N/A')}")
            st.write(f"**Years of Experience:** {enriched.get('years_of_experience', 0)} years")
            st.write(f"**Specialization:** {enriched.get('specialization', 'Not determined')}")

        st.divider()
        
        # Career Information
        st.write("### Career Information")
        st.info(enriched.get('inferred_career_goal', 'Career goal not inferred'))
        
        col1, col2 = st.columns(2)
        with col1:
            st.write("**Interests:**")
            interests_list = enriched.get('inferred_interests', [])
            for interest in interests_list:
                st.write(f"• {interest}")
        
        with col2:
            st.write("**Professional Summary:**")
            summary = enriched.get('summary', 'Not Found')
            if summary != 'Not Found':
                st.write(summary)
        
        st.divider()
        
        # Skills Analysis
        st.write("### Skills Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Top Skills:**")
            top_skills = enriched.get('top_skills', [])
            for i, skill in enumerate(top_skills[:8], 1):
                st.write(f"{i}. {skill}")
        
        with col2:
            st.write("**Skills by Category:**")
            skill_cats = enriched.get('skill_categories', {})
            for category, skills in list(skill_cats.items())[:5]:
                st.write(f"**{category}:** {', '.join(skills[:3])}")
        
        st.divider()
        
        # Education & Certifications
        col1, col2 = st.columns(2)
        with col1:
            st.write("### Education")
            education = enriched.get('education', [])
            if education:
                for edu in education[:5]:
                    st.write(f"• {edu}")
            else:
                st.write("No education details found")
        
        with col2:
            st.write("### Certifications & Credentials")
            certs = enriched.get('certifications', [])
            if certs:
                for cert in certs[:5]:
                    st.write(f"• {cert}")
            else:
                st.write("No certifications found")
        
        st.divider()
        
        # Languages
        if enriched.get('languages'):
            st.write("### Languages Known")
            st.write(", ".join(enriched.get('languages', [])))
        
        st.divider()
        
        # Experience & Projects
        col1, col2 = st.columns(2)
        with col1:
            st.write("### Professional Experience")
            experience = enriched.get('experience', [])
            st.write(f"Found **{len(experience)}** experience entries")
            for exp in experience[:3]:
                st.write(f"• {exp}")
        
        with col2:
            st.write("### Projects")
            projects = enriched.get('projects', [])
            st.write(f"Found **{len(projects)}** projects")
            for proj in projects[:3]:
                st.write(f"• {proj}")
        
        st.divider()
        
        # ATS Analysis
        st.write("### ATS Analysis")
        ats = st.session_state.ats
        c1, c2, c3 = st.columns(3)
        c1.metric("ATS Score", ats.get("ats_score", 0))
        c2.metric("Keyword Match", ats.get("keyword_match", 0))
        c3.metric("Skill Score", ats.get("skill_score", 0))
    else:
        st.info("Profile information will appear here after resume analysis.")

with tab2:
    st.subheader("Career Roadmap")
    for phase in st.session_state.roadmap:
        st.markdown(f"### {phase['phase']}")
        for task in phase["tasks"]:
            st.write("-", task)

with tab3:
    st.subheader("💼 Job Opportunities")
    
    if not st.session_state.recommendations:
        st.info("Complete profile analysis first to see job opportunities")
    else:
        # Create sub-tabs within Jobs tab
        job_tab1, job_tab2 = st.tabs(["⭐ AI Recommendations", "🔴 Live Online"])
        
        # ============================================
        # TAB 1: AI-RECOMMENDED JOBS
        # ============================================
        with job_tab1:
            st.write("### AI-Recommended Jobs (Top Matches)")
            st.caption("Jobs tailored to your profile, skills, and career goals")
            
            # Filter recommendations for jobs only
            job_recommendations = [r for r in st.session_state.recommendations if r.get("record_type") == "job"]
            
            if job_recommendations:
                st.success(f"✅ Found {len(job_recommendations)} AI-recommended jobs!")
                direct_link_count = sum(
                    1 for rec in job_recommendations if get_opportunity_url(rec.get("job", {}))
                )
                st.caption(f"{direct_link_count} have direct apply links. Others open a web search for that role.")
                visible_recommendations, page, _ = paginate_items(
                    job_recommendations,
                    "ai_jobs_page",
                    page_size=10,
                )
                
                for idx, rec in enumerate(visible_recommendations, ((page - 1) * 10) + 1):
                    job = rec.get("job", {})
                    col1, col2, col3 = st.columns([3, 1, 1.2])
                    
                    with col1:
                        st.markdown(f"**{idx}. {job.get('title', 'N/A')}**")
                        st.caption(f"🏢 {job.get('company', 'Unknown')} • 📍 {job.get('location', 'N/A')}")
                        
                        # Show salary
                        salary = job.get('average_salary') or job.get('salary')
                        if salary and salary != 'N/A':
                            st.caption(f"💰 {salary}")
                        
                        # Show match reasoning - use actual fields from recommendation
                        skill_match = rec.get('skill_match', 0)
                        st.caption(f"🎯 Skill Match: {skill_match:.0f}%")
                        
                        # Extract matched skills from job's required skills
                        job_skills = job.get('skills_required', [])
                        user_skills = st.session_state.skills
                        matched = [s for s in job_skills if s.lower() in [u.lower() for u in user_skills]]
                        
                        if matched:
                            skills_text = ", ".join(matched[:4])
                            if len(matched) > 4:
                                skills_text += f", +{len(matched)-4} more"
                            st.caption(f"✅ Your Skills: {skills_text}")
                        
                        # Show missing skills
                        missing = [s for s in job_skills if s.lower() not in [u.lower() for u in user_skills]]
                        if missing:
                            missing_text = ", ".join(missing[:3])
                            st.caption(f"📚 Learn: {missing_text}")
                    
                    with col2:
                        # Overall match score
                        confidence = rec.get('confidence', 0)
                        if confidence >= 75:
                            st.markdown(f"🟢\n**{confidence:.0f}%**\nExcellent")
                        elif confidence >= 60:
                            st.markdown(f"🟡\n**{confidence:.0f}%**\nGood")
                        else:
                            st.markdown(f"🟠\n**{confidence:.0f}%**\nModerate")
                    
                    with col3:
                        render_apply_button(job, label="🔗 Apply")
                    
                    st.divider()
            else:
                st.info("No jobs matched your profile yet. Check the Live Online tab for opportunities.")
        
        # ============================================
        # TAB 2: LIVE ONLINE JOBS
        # ============================================
        with job_tab2:
            st.write("### Live Online Jobs (All Platforms)")
            st.caption("🔗 Real, ongoing job opportunities from LinkedIn, Indeed, Naukri, and other job boards")
            
            # Display real jobs from our AI search
            jobs = st.session_state.jobs

            if not jobs:
                st.info("No job opportunities found. Please try again.")
            else:
                # Filter for only active jobs
                active_jobs = [
                    j for j in jobs
                    if j.get("status", "Active").lower() == "active"
                    and j.get("record_type", "job") != "internship"
                ]

                if not active_jobs:
                    st.warning("No active job listings available right now.")
                else:
                    st.success(f"✅ Found {len(active_jobs)} active job opportunities!")
                    direct_link_count = sum(1 for job in active_jobs if get_opportunity_url(job))
                    st.caption(f"{direct_link_count} have direct apply links. Others open a web search for that role.")
                    visible_jobs, page, _ = paginate_items(
                        active_jobs,
                        "live_jobs_page",
                        page_size=15,
                    )

                    for idx, job in enumerate(visible_jobs, ((page - 1) * 15) + 1):
                        # Create job card
                        col1, col2, col3 = st.columns([3, 1, 1.2])

                        with col1:
                            st.markdown(f"**{idx}. {job.get('title', 'N/A')}**")
                            st.caption(f"🏢 {job.get('company', 'Company')} • 📍 {job.get('location', 'Location')}")

                            # Show source
                            source = job.get('source', 'Online')
                            st.caption(f"📌 Source: {source}")

                            # Show salary if available
                            salary = job.get('average_salary') or job.get('stipend')
                            if salary and salary != 'N/A':
                                st.caption(f"💰 {salary}")

                            # Show description snippet
                            desc = job.get('description', '')
                            if desc:
                                snippet = desc[:120] + "..." if len(desc) > 120 else desc
                                st.caption(f"📝 {snippet}")

                            # Show required skills
                            skills = job.get('skills_required', [])
                            if skills:
                                skills_text = ", ".join(skills[:5])
                                if len(skills) > 5:
                                    skills_text += f", +{len(skills)-5} more"
                                st.caption(f"🛠️ Skills: {skills_text}")

                        with col2:
                            # Match score
                            match_score = "N/A"
                            for rec in st.session_state.recommendations:
                                if rec.get("job", {}).get("title") == job.get("title"):
                                    match_score = f"{rec.get('final_score', 0):.0f}%"
                                    break

                            if match_score != "N/A":
                                score = int(match_score.rstrip('%'))
                                if score >= 75:
                                    st.markdown(f"🟢 **{match_score}**")
                                elif score >= 50:
                                    st.markdown(f"🟡 **{match_score}**")
                                else:
                                    st.markdown(f"🔴 **{match_score}**")
                            else:
                                st.markdown("Match%")

                        with col3:
                            render_apply_button(job, label="🔗 Apply Now")

                        st.divider()
        st.write("---")
with tab4:
    st.subheader("🎓 Internship Opportunities")
    
    if not st.session_state.recommendations:
        st.info("Complete profile analysis first to see internship opportunities")
    else:
        # Create sub-tabs within Internships tab
        intern_tab1, intern_tab2 = st.tabs(["⭐ AI Recommendations", "🔴 Live Online"])
        
        # ============================================
        # TAB 1: AI-RECOMMENDED INTERNSHIPS
        # ============================================
        with intern_tab1:
            st.write("### AI-Recommended Internships (Top Matches)")
            st.caption("Internships tailored to your profile, skills, and career goals")
            
            # Filter recommendations for internships only
            internship_recommendations = [r for r in st.session_state.recommendations if r.get("record_type") == "internship"]
            
            if internship_recommendations:
                st.success(f"✅ Found {len(internship_recommendations)} AI-recommended internships!")
                direct_link_count = sum(
                    1 for rec in internship_recommendations if get_opportunity_url(rec.get("job", {}))
                )
                st.caption(f"{direct_link_count} have direct apply links. Others open a web search for that role.")
                visible_internship_recommendations, page, _ = paginate_items(
                    internship_recommendations,
                    "ai_internships_page",
                    page_size=10,
                )
                
                for idx, rec in enumerate(visible_internship_recommendations, ((page - 1) * 10) + 1):
                    intern = rec.get("job", {})  # Note: recommendations use "job" key for both jobs and internships
                    col1, col2, col3 = st.columns([3, 1, 1.2])
                    
                    with col1:
                        st.markdown(f"**{idx}. {intern.get('title', 'N/A')}**")
                        st.caption(f"🏢 {intern.get('company', 'Unknown')} • 📍 {intern.get('location', 'N/A')}")
                        
                        # Show stipend
                        stipend = intern.get('stipend') or intern.get('salary')
                        if stipend and stipend != 'N/A':
                            st.caption(f"💵 {stipend}")
                        
                        # Show duration
                        duration = intern.get('duration', 'Flexible')
                        if duration and duration != 'N/A':
                            st.caption(f"⏱️ Duration: {duration}")
                        
                        # Show match reasoning
                        skill_match = rec.get('skill_match', 0)
                        st.caption(f"🎯 Skill Match: {skill_match:.0f}%")
                        
                        # Extract matched skills from job's required skills
                        job_skills = intern.get('skills_required', [])
                        user_skills = st.session_state.skills
                        matched = [s for s in job_skills if s.lower() in [u.lower() for u in user_skills]]
                        
                        if matched:
                            skills_text = ", ".join(matched[:4])
                            if len(matched) > 4:
                                skills_text += f", +{len(matched)-4} more"
                            st.caption(f"✅ Your Skills: {skills_text}")
                        
                        # Show missing skills
                        missing = [s for s in job_skills if s.lower() not in [u.lower() for u in user_skills]]
                        if missing:
                            missing_text = ", ".join(missing[:3])
                            st.caption(f"📚 Learn: {missing_text}")
                    
                    with col2:
                        # Overall match score
                        confidence = rec.get('confidence', 0)
                        if confidence >= 75:
                            st.markdown(f"🟢\n**{confidence:.0f}%**\nExcellent")
                        elif confidence >= 60:
                            st.markdown(f"🟡\n**{confidence:.0f}%**\nGood")
                        else:
                            st.markdown(f"🟠\n**{confidence:.0f}%**\nModerate")
                    
                    with col3:
                        render_apply_button(intern, label="🔗 Apply")
                    
                    st.divider()
            else:
                st.info("No internships matched your profile yet. Check the Live Online tab for opportunities.")
        
        # ============================================
        # TAB 2: LIVE ONLINE INTERNSHIPS
        # ============================================
        with intern_tab2:
            st.write("### Live Online Internships (All Platforms)")
            st.caption("🔗 Real, ongoing internship opportunities from LinkedIn, Internshala, Indeed, AngelList, and other platforms")
            
            if st.button("🔍 Find Internships", key="find_internships"):
                with st.spinner("Searching online for active internships..."):
                    fetcher = get_real_job_fetcher()
                    top_skill = st.session_state.skills[0] if st.session_state.skills else "python"
                    
                    # Fetch real internships
                    st.session_state.live_internships = fetcher.get_internships_for_skill(top_skill, count=10)

            internships = st.session_state.live_internships
            if internships:
                st.success(f"✅ Found {len(internships)} active internship opportunities!")
                direct_link_count = sum(1 for intern in internships if get_opportunity_url(intern))
                st.caption(f"{direct_link_count} have direct apply links. Others open a web search for that role.")
                visible_internships, page, _ = paginate_items(
                    internships,
                    "live_internships_page",
                    page_size=10,
                )

                for idx, intern in enumerate(visible_internships, ((page - 1) * 10) + 1):
                    col1, col2, col3 = st.columns([3, 1, 1.2])

                    with col1:
                        st.markdown(f"**{idx}. {intern.get('title', 'N/A')}**")
                        st.caption(f"🏢 {intern.get('company', 'Company')} • 📍 {intern.get('location', 'Location')}")

                        # Show source platform
                        source = intern.get('source', 'Online Platform')
                        st.caption(f"📌 Platform: {source}")

                        # Show stipend/compensation
                        stipend = intern.get('stipend', 'Not Specified')
                        if stipend and stipend != 'N/A':
                            st.caption(f"💵 {stipend}")

                        # Show duration
                        duration = intern.get('duration', 'Flexible')
                        st.caption(f"⏱️ Duration: {duration}")

                        # Show description
                        desc = intern.get('description', '')
                        if desc:
                            snippet = desc[:120] + "..." if len(desc) > 120 else desc
                            st.caption(f"📝 {snippet}")

                    with col2:
                        # Status indicator
                        status = intern.get('status', 'Active')
                        if status.lower() == 'active' or status.lower() == 'ongoing':
                            st.markdown("🟢 **Active**")
                        else:
                            st.markdown("⚪ Check")

                    with col3:
                        render_apply_button(intern, label="🔗 Apply")

                    st.divider()
            elif st.session_state.get("find_internships"):
                st.info("No active internships found. Try searching different skills or check back later.")
            else:
                st.caption("💬 Click the button above to search for live internship opportunities from all platforms")

with tab5:
    st.subheader("Career Domains - Personalized Recommendations")
    
    if not st.session_state.skills:
        st.info("Complete profile analysis to see domain recommendations.")
    else:
        from backend.config_loader import get_all_domains
        
        # Get all domains and calculate experience percentage
        all_domains = get_all_domains()
        user_skills_lower = [skill.lower() for skill in st.session_state.skills]
        
        # Calculate experience for each domain
        domain_experience = []
        
        for domain_name, domain_config in all_domains.items():
            required_skills = domain_config.get("required_skills", [])
            matched_skills = [skill for skill in required_skills if skill.lower() in user_skills_lower]
            
            if required_skills:
                experience_pct = (len(matched_skills) / len(required_skills)) * 100
            else:
                experience_pct = 0
            
            domain_experience.append({
                "name": domain_name,
                "icon": domain_config.get("icon", "📌"),
                "required_skills": required_skills,
                "matched_skills": matched_skills,
                "missing_skills": [s for s in required_skills if s.lower() not in user_skills_lower],
                "experience_pct": experience_pct
            })
        
        # Sort by experience percentage (descending)
        domain_experience.sort(key=lambda x: x["experience_pct"], reverse=True)
        
        st.markdown("### 📚 All Career Domains - Tools & Your Experience")
        st.caption("Shows required tools for each domain and your experience level based on resume")
        
        # Display all domains with tools and experience percentage
        for domain in domain_experience:
            col1, col2, col3 = st.columns([2, 3, 1])
            
            with col1:
                st.markdown(f"**{domain['icon']} {domain['name']}**")
            
            with col2:
                # Show matched and required skills
                if domain["matched_skills"]:
                    matched_text = ", ".join(domain["matched_skills"][:5])
                    if len(domain["matched_skills"]) > 5:
                        matched_text += f", +{len(domain['matched_skills'])-5} more"
                    st.caption(f"✅ Have: {matched_text}")
                
                if domain["missing_skills"]:
                    missing_text = ", ".join(domain["missing_skills"][:4])
                    if len(domain["missing_skills"]) > 4:
                        missing_text += f", +{len(domain['missing_skills'])-4} more"
                    st.caption(f"📚 Learn: {missing_text}")
            
            with col3:
                # Experience percentage indicator
                exp_pct = domain["experience_pct"]
                if exp_pct >= 80:
                    st.markdown(f"🟢 {exp_pct:.0f}%")
                elif exp_pct >= 50:
                    st.markdown(f"🟡 {exp_pct:.0f}%")
                elif exp_pct >= 25:
                    st.markdown(f"🟠 {exp_pct:.0f}%")
                else:
                    st.markdown(f"🔴 {exp_pct:.0f}%")
            
            st.divider()
        
        st.markdown("### 📊 Experience Level Legend")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.caption("🟢 80%+ Expert")
        with col2:
            st.caption("🟡 50-79% Intermediate")
        with col3:
            st.caption("🟠 25-49% Beginner")
        with col4:
            st.caption("🔴 <25% Novice")

with tab6:
    st.subheader("Interview Prep")
    top_job = st.session_state.recommendations[0]["job"] if st.session_state.recommendations else {}
    target_role = top_job.get("title", "")
    missing = get_missing_skills(st.session_state.skills, top_job.get("skills_required", []))
    questions = generate_questions(st.session_state.skills, target_role, missing, get_ai_response)

    if isinstance(questions, list):
        for question in questions:
            st.write("-", question)
    else:
        st.write(questions)


st.info(
    "Resume files are processed in memory for this session. AI-generated content is guidance only; "
    "recommendation ranking is calculated by the local scoring engine."
)
