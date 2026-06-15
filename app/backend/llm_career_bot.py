import requests

from .config import get_settings


def get_ai_response(
    user_question,
    context
):
    settings = get_settings()

    if not settings.has_groq:
        return (
            "AI explanation service is not configured. "
            "Set GROQ_API_KEY in .env to enable generated summaries. "
            "Recommendations and scores are still produced by the local ranking engine."
        )

    prompt = f"""
You are an expert AI Career Coach.

Candidate Profile:

{context}

User Question:

{user_question}

Instructions:

1. Use recommendation scores.
2. Use skill gaps.
3. Use market demand.
4. Suggest roadmap.
5. Suggest job roles.
6. Give concise professional answer.

Answer:
"""

    try:

        url = "https://api.groq.com/openai/v1/chat/completions"

        headers = {
            "Authorization": f"Bearer {settings.groq_api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1024
        }

        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=60
        )

        if response.status_code != 200:

            return (
                "Unable to contact AI service."
            )

        data = response.json()

        return data["choices"][0]["message"]["content"]

    except requests.RequestException:

        return (
            "AI service is temporarily unavailable."
        )
    except (KeyError, IndexError, TypeError):
        return "AI service returned an unexpected response."
