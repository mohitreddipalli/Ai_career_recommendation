from .llm_career_bot import get_ai_response

def generate_profile_summary(profile):

    prompt = f"""
Create a professional profile summary.

Name: {profile.get('name','N/A')}
Education: {profile.get('education',[])}
Projects: {profile.get('projects',[])}
Experience: {profile.get('experience',[])}
Certifications: {profile.get('certifications',[])}

Return:
1. Professional Summary
2. Career Objective
3. Strengths
4. Suitable Career Roles

Use professional formatting.
"""

    return get_ai_response(prompt, {})
