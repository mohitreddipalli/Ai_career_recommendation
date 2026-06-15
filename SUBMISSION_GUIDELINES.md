# Submission Guidelines

## What to Submit

| # | Deliverable | Required? | Notes |
|---|---|---|---|
| 1 | GitHub Repository (public) | ✅ Mandatory | Clean code, no API keys |
| 2 | README.md | ✅ Mandatory | All sections from brief must be present |
| 3 | Demo Video (3–5 min) | ✅ Mandatory | Screen recording of full working pipeline |
| 4 | Sample Dataset Files | ✅ Mandatory | At least one CSV/JSON per dataset type |
| 5 | Technical Documentation | ✅ Mandatory | Architecture diagram + confidence formula |
| 6 | Deployed Application URL | ⭐ Optional | Extra credit: +5 marks |

## README Must Include

- [ ] Project title and one-paragraph description
- [ ] Architecture diagram (drawn or Mermaid)
- [ ] Step-by-step setup instructions (tested on a fresh machine)
- [ ] `.env.example` file listing all environment variables
- [ ] Dataset sources and licenses
- [ ] Confidence score formula and component weights
- [ ] Known limitations and future improvements
- [ ] Demo video link

## Pre-Submission Checklist

- [ ] No API keys in code or git history
  ```bash
  git log --all -p | grep -i 'api_key'
  ```
- [ ] `.env` is listed in `.gitignore`
- [ ] `.env.example` is present with placeholder values
- [ ] All datasets are included in `datasets/` folder
- [ ] Confidence scores appear for every recommendation
- [ ] Skill gap analysis is working
- [ ] Demo video is recorded and link is in README
- [ ] Architecture diagram is in `docs/`
- [ ] No hardcoded recommendations anywhere

## 5-Day Timeline

| Day | Focus | Goal |
|---|---|---|
| Day 1 | Setup & Data | Environment + ChromaDB loaded |
| Day 2 | Core Pipeline | Resume parser → Vector search working |
| Day 3 | Recommendation Engine | Scoring, ranking, skill gap done |
| Day 4 | LLM Layer & UI | Gemini integration + Streamlit UI |
| Day 5 | Testing & Submission | Polish, security check, package, submit |

> ⚠️ Day 5 is for testing and documentation only. Core pipeline must be working by Day 4.

## Submission Format

Submit via the Google Form shared by your mentor. Include:
1. GitHub repository link
2. Demo video link (YouTube unlisted or Google Drive)
3. Deployed app URL (if applicable)

Use the `submission_template/` folder for your final report and checklist.
