# AI Career Assistant

AI Career Assistant helps students discover suitable career paths and internships, identify skill gaps, generate a learning roadmap, and prepare for interviews.

The recommendation ranking is deterministic and data-driven. The LLM is used only for explanations, summaries, roadmap text, and interview preparation. It does not choose which recommendations are returned.

## Features

- Resume PDF parsing with profile extraction
- Skill extraction and ATS-style resume analysis
- Sentence-transformer embeddings
- ChromaDB vector search over internship and career records
- Weighted confidence score for each recommendation
- Skill-gap analysis with learning-resource coverage
- Optional Adzuna live job enrichment when API keys are configured
- Optional Gemini explanations when `GEMINI_API_KEY` is configured
- Streamlit UI and FastAPI JSON endpoints

## Architecture

The system follows a 9-step retrieval-augmented generation (RAG) pipeline:

1. **User Profile**: name, interests, career goal, resume upload
2. **Resume Processing**: extract text, skills, education, experience
3. **Profile Analysis**: combine form input and resume data
4. **Embedding Generation**: create dense vector from profile text using `sentence-transformers`
5. **Vector Search**: query ChromaDB for similar internship/career records
6. **Recommendation Engine**: rank candidates using weighted 4-component scoring formula
7. **Skill-Gap Analysis**: compare current skills against required skills
8. **LLM Explanation Layer**: Gemini API generates explanations, roadmaps, and interview tips
9. **Final Output**: role, confidence score, reasons, gaps, roadmap, interview prep

**See detailed architecture diagrams in [docs/architecture_diagram.md](docs/architecture_diagram.md)**

## Confidence Score

```text
score = skill_match * 0.40
      + domain_similarity * 0.25
      + goal_alignment * 0.20
      + learning_resource_coverage * 0.15
```

A warning is shown when confidence is below 60%.

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Fill `.env` with your own keys if you want optional external services:

```env
GEMINI_API_KEY=
ADZUNA_APP_ID=
ADZUNA_APP_KEY=
CHROMA_PERSIST_DIR=./chroma_db
DATASETS_DIR=./datasets
MAX_RESUME_MB=5
ALLOWED_ORIGINS=http://localhost:8501
```

## Run

Streamlit app:

```bash
streamlit run app/main.py
```

FastAPI backend:

```bash
uvicorn backend.app:app --reload
```

## Validate

```bash
python scripts/validate_project.py
pytest
```

The validation script checks for known exposed sample secrets and verifies the dataset minimums from the brief.

## Dataset Status

The repository includes synthetic sample datasets for offline evaluation:

| Dataset | Records | Source | Synthetic | License |
|---|---:|---|---|---|
| `datasets/internships.csv` | 200 | Generated sample data | Yes | Project sample data |
| `datasets/careers.csv` | 30 | Generated sample data | Yes | Project sample data |
| `datasets/learning_resources.csv` | 80 | Generated sample data | Yes | Project sample data |

For real production use, replace these CSVs with licensed, current datasets or configure a live job provider.

## Security And Privacy

- No API keys are stored in code or `.env.example`
- Resume files are processed in memory during the session
- Upload size is limited by `MAX_RESUME_MB`
- The app asks for consent before processing a resume
- Gemini is optional; when configured, it is used for explanation only
- CORS is restricted by `ALLOWED_ORIGINS`

## Production Notes

This project is now structured to run end-to-end locally. For a real public deployment, add authentication, persistent user/session storage, monitoring, rate limits, CI/CD, dependency vulnerability scanning, and a real licensed dataset source.

## Deployment (Optional — Extra Credit)

### Deploy Frontend to Streamlit Cloud

```bash
git push origin main
# Go to https://streamlit.io/cloud and connect your GitHub repo
# Select app/main.py as the entry point
```

### Deploy Backend to Render

```bash
# 1. Create account at https://render.com
# 2. Create new Web Service
# 3. Connect GitHub repo
# 4. Build command: pip install -r requirements.txt
# 5. Start command: uvicorn backend.app:app --host 0.0.0.0 --port 8000
# 6. Add environment variables from .env.example
# 7. Deploy
```

**Live Application** (when deployed):
- Frontend: `https://your-app.streamlit.app`
- Backend API: `https://your-api.onrender.com`

## Demo Video

[Add YouTube/Google Drive link to 3-5 minute demo video here]

**Demo should show:**
- ✅ Streamlit UI loading
- ✅ Profile form filled
- ✅ Resume uploaded (sample_resume.pdf)
- ✅ Recommendations displayed with confidence scores
- ✅ Skill gaps shown
- ✅ Learning roadmap generated
- ✅ Interview tips displayed
