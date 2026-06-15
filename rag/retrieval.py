"""
RAG Retrieval
Retrieves the most relevant documents from ChromaDB for a given query embedding,
then passes them to the LLM for explanation generation.
"""
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def retrieve_context(query_embedding: list, collection, top_k: int = 3) -> list:
    """Retrieve top_k relevant documents from a ChromaDB collection."""
    # TODO: Implement
    raise NotImplementedError

def generate_explanation(profile: dict, recommendation: dict, context_docs: list) -> str:
    """
    Use Gemini API to explain WHY this recommendation was made.
    LLM role: explanation ONLY — not selection.
    """
    prompt = f"""
    You are a career counsellor. A student has received the following career recommendation.
    Explain clearly WHY this role suits them based on their profile.

    Student Profile:
    - Skills: {profile.get('skills')}
    - Career Goal: {profile.get('career_goal')}
    - Interests: {profile.get('interests')}

    Recommended Role: {recommendation.get('role_title')}
    Confidence Score: {recommendation.get('confidence_score')}%
    Skill Gaps: {recommendation.get('skill_gaps')}

    Provide:
    1. A 2-3 sentence explanation of why this role fits.
    2. A 3-month personalised learning roadmap to close the skill gaps.
    3. Top 3 interview preparation tips for this role.

    Keep the tone encouraging and actionable.
    Add this disclaimer at the end: "These suggestions are AI-generated. Verify before acting on them."
    """
    # TODO: Call Gemini API and return response
    raise NotImplementedError
