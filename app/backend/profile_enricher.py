"""
Profile Enricher Module
Infers career goals, interests, and enriches profile data from resume
"""

from .skill_extractor import extract_skill_categories, infer_specialization


def infer_career_interests(skills):
    """Infer career interests from extracted skills."""
    interests_mapping = {
        "AI/ML": [
            "python", "machine learning", "deep learning", "tensorflow", "pytorch",
            "nlp", "computer vision", "scikit-learn", "neural networks", "transformers"
        ],
        "Data Science": [
            "python", "pandas", "numpy", "data analysis", "jupyter", "matplotlib",
            "seaborn", "statistical analysis", "data visualization"
        ],
        "Backend Development": [
            "python", "java", "c#", "django", "fastapi", "spring boot", "nodejs",
            "sql", "postgresql", "mongodb", "rest api"
        ],
        "Frontend Development": [
            "javascript", "typescript", "react", "vue.js", "angular", "html",
            "css", "tailwind", "bootstrap", "webpack"
        ],
        "DevOps/Cloud": [
            "docker", "kubernetes", "aws", "azure", "gcp", "terraform",
            "ci/cd", "jenkins", "linux", "bash"
        ],
        "Mobile Development": [
            "react native", "flutter", "swift", "kotlin", "android", "ios"
        ],
        "Full Stack Development": [
            "react", "node.js", "fastapi", "django", "sql", "mongodb",
            "javascript", "python", "docker"
        ],
        "Data Engineering": [
            "apache spark", "hadoop", "etl", "data pipeline", "kafka",
            "sql", "python", "airflow", "dbt"
        ],
        "Business Intelligence": [
            "power bi", "tableau", "looker", "data analysis", "excel",
            "sql", "analytics"
        ]
    }
    
    skills_lower = [s.lower() for s in skills]
    interest_scores = {}
    
    for interest, required_skills in interests_mapping.items():
        required_lower = [s.lower() for s in required_skills]
        matches = sum(1 for skill in skills_lower if skill in required_lower)
        
        if matches > 0:
            score = matches / len(required_skills)
            interest_scores[interest] = score
    
    # Sort by score and return top interests
    sorted_interests = sorted(
        interest_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )
    
    return [interest for interest, score in sorted_interests[:5]]


def infer_career_goal(resume_data, skills):
    """Infer career goal from resume data and skills."""
    job_title = resume_data.get("job_title", "").lower()
    experience_years = resume_data.get("years_of_experience", 0)
    summary = resume_data.get("summary", "").lower()
    
    specialization = infer_specialization(skills)
    interests = infer_career_interests(skills)
    
    # Build career goal based on profile
    career_goal_templates = {
        "Data Scientist": f"Become a Data Scientist specializing in {', '.join(interests[:2]) if interests else 'AI/ML'}",
        "Machine Learning Engineer": f"Develop expertise in {', '.join(interests[:2]) if interests else 'AI/ML'} and build ML systems",
        "Backend Developer": f"Build scalable backend systems using {', '.join(interests[:2]) if interests else 'Python and Cloud'}",
        "Frontend Developer": f"Create engaging user interfaces with {', '.join(interests[:2]) if interests else 'React/Vue'}",
        "DevOps Engineer": f"Design and maintain cloud infrastructure using {', '.join(interests[:2]) if interests else 'AWS/Kubernetes'}",
        "Full Stack Developer": f"Build end-to-end applications with expertise in {', '.join(interests[:2]) if interests else 'Frontend and Backend'}",
        "Cloud Architect": f"Design enterprise cloud solutions on {', '.join(interests[:2]) if interests else 'AWS/Azure/GCP'}",
        "Data Engineer": f"Build robust data pipelines and systems using {', '.join(interests[:2]) if interests else 'Python and SQL'}",
        "General Developer": f"Grow expertise in {', '.join(interests[:2]) if interests else 'Software Development'}"
    }
    
    default_goal = career_goal_templates.get(
        specialization,
        f"Advance career in {specialization} with focus on {', '.join(interests[:2]) if interests else 'technology'}"
    )
    
    return default_goal


def build_enriched_profile(resume_data, extracted_skills):
    """Build a comprehensive enriched profile from resume data."""
    
    # Extract categorized skills
    skill_categories = extract_skill_categories(extracted_skills)
    
    # Infer specialization
    specialization = infer_specialization(extracted_skills)
    
    # Infer interests
    interests = infer_career_interests(extracted_skills)
    
    # Infer career goal
    career_goal = infer_career_goal(resume_data, extracted_skills)
    
    # Build enriched profile
    enriched_profile = {
        # Personal Information
        "name": resume_data.get("name", "Not Found"),
        "email": resume_data.get("email", "Not Found"),
        "phone": resume_data.get("phone", "Not Found"),
        "linkedin": resume_data.get("linkedin", "Not Found"),
        "github": resume_data.get("github", "Not Found"),
        
        # Professional Summary
        "job_title": resume_data.get("job_title", "Not Found"),
        "years_of_experience": resume_data.get("years_of_experience", 0),
        "summary": resume_data.get("summary", "Not Found"),
        "specialization": specialization,
        
        # Skills
        "skills": extracted_skills,
        "skill_categories": skill_categories,
        "top_skills": extracted_skills[:10],  # Top 10 most mentioned skills
        
        # Education
        "education": resume_data.get("education", []),
        "certifications": resume_data.get("certifications", []),
        "languages": resume_data.get("languages", []),
        
        # Experience & Projects
        "experience": resume_data.get("experience", []),
        "projects": resume_data.get("projects", []),
        
        # Inferred Information
        "inferred_interests": interests,
        "inferred_career_goal": career_goal,
        
        # Raw data
        "raw_text": resume_data.get("raw_text", ""),
        "cleaned_text": resume_data.get("cleaned_text", ""),
        "word_count": resume_data.get("word_count", 0)
    }
    
    return enriched_profile


def get_profile_summary(enriched_profile):
    """Generate a text summary of the enriched profile."""
    summary = f"""
Profile Summary for {enriched_profile.get('name', 'N/A')}:

Current Role: {enriched_profile.get('job_title', 'N/A')}
Experience: {enriched_profile.get('years_of_experience', 0)} years
Specialization: {enriched_profile.get('specialization', 'N/A')}

Top Skills:
{', '.join(enriched_profile.get('top_skills', [])[:8]) or 'Not detected'}

Career Interests:
{', '.join(enriched_profile.get('inferred_interests', [])[:5]) or 'Not inferred'}

Inferred Career Goal:
{enriched_profile.get('inferred_career_goal', 'Not inferred')}

Education:
{len(enriched_profile.get('education', []))} educational qualifications found

Certifications:
{len(enriched_profile.get('certifications', []))} certifications found

Languages Known:
{', '.join(enriched_profile.get('languages', [])) or 'Not detected'}

Projects:
{len(enriched_profile.get('projects', []))} projects mentioned

Professional Experience:
{len(enriched_profile.get('experience', []))} experience entries found
"""
    
    return summary.strip()
