def generate_questions(
    skills,
    target_role,
    missing_skills,
    llm_function
):

    prompt = f"""
You are an expert technical interviewer.

Candidate Skills:
{', '.join(skills)}

Target Job Role:
{target_role}

Missing Skills:
{', '.join(missing_skills)}

Generate:

10 Technical Interview Questions

5 Behavioral Questions

5 Project Based Questions

Return only questions.
"""

    try:

        return llm_function(
            prompt,
            ""
        )

    except Exception:

        return [
            "Tell me about yourself",
            "Explain your latest project"
        ]