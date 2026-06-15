# Technical Requirements And Current Compliance

## Mandatory Pipeline

The project implements the required sequence:

1. User Profile: Streamlit captures name, interests, career goal, consent, and resume upload.
2. Resume Processing: `app/backend/resume_parser.py` extracts PDF text and profile fields.
3. Profile Analysis: profile data is combined with user inputs in `app/main.py`.
4. Embedding Generation: `app/backend/embeddings.py` uses `all-MiniLM-L6-v2`.
5. Vector Search: `app/backend/vector_db.py` stores and queries ChromaDB records.
6. Recommendation Engine: `app/backend/recommender.py` ranks records with weighted scoring.
7. Skill Gap Analysis: `app/backend/skill_gap.py` compares current and required skills.
8. LLM Explanation Layer: Gemini is optional and used only for explanations/guidance.
9. Final Output: Streamlit displays recommendations, confidence, gaps, roadmap, domains, and interview prep.

## Dataset Requirements

| Dataset | Required | Current |
|---|---:|---:|
| Internship Listings | 200 | 200 |
| Career Path Records | 30 | 30 |
| Learning Resources | 80 | 80 |

The included datasets are synthetic sample data for offline evaluation. Replace them with licensed real data before public production use.

## Confidence Score

Every recommendation includes:

- Skill Match: 40%
- Domain / Interest Match: 25%
- Career Goal Alignment: 20%
- Learning Resource Availability: 15%

The UI shows a warning when confidence is below 60%.

## Security Requirements

- API keys must live only in `.env`
- `.env.example` contains placeholders only
- `.env` is ignored by Git
- Hardcoded Adzuna keys were removed
- Gemini key logging was removed
- Resume processing requires user consent
- Uploaded resumes are processed in memory
- CORS is controlled with `ALLOWED_ORIGINS`

## Validation Commands

```bash
python scripts/validate_project.py
pytest
```

## Still Required For Public Production

- Rotate any API keys that were ever exposed
- Initialize a clean Git repository after removing generated artifacts
- Add authentication before storing user-specific data
- Add CI/CD, monitoring, rate limiting, and vulnerability scanning
- Replace synthetic datasets with licensed real-world data
