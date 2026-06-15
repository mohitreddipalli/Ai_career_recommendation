# System Architecture

## Overview

The AI Learning & Career Assistant uses a Retrieval-Augmented Generation (RAG) pipeline combined with a custom recommendation engine. The LLM is restricted to explanation and roadmap generation only.

## Pipeline (Mandatory Order)

```
┌─────────────────────────────────────────────────┐
│              STREAMLIT FRONTEND                 │
│  User fills profile form + uploads PDF resume   │
└───────────────────────┬─────────────────────────┘
                        │ HTTP POST /recommend
                        ▼
┌─────────────────────────────────────────────────┐
│                FASTAPI BACKEND                  │
│                                                 │
│  Step 1: Resume Processing                      │
│    → Extract text (PyMuPDF / pdfplumber)        │
│    → Parse skills, education, experience        │
│                                                 │
│  Step 2: Profile Analysis                       │
│    → Merge form inputs + resume data            │
│    → Build structured profile dict              │
│                                                 │
│  Step 3: Embedding Generation                   │
│    → sentence-transformers (all-MiniLM-L6-v2)   │
│    → Convert profile text → dense vector        │
│                                                 │
│  Step 4: Vector Search                          │
│    → Query ChromaDB internships collection      │
│    → Query ChromaDB careers collection          │
│    → Retrieve top-K similar records             │
│                                                 │
│  Step 5: Recommendation Engine                  │
│    → Score each record (4-component formula)    │
│    → Rank by confidence score                   │
│                                                 │
│  Step 6: Skill Gap Analysis                     │
│    → Required skills vs. student skills         │
│    → Output: list of missing skills             │
│                                                 │
│  Step 7: LLM Explanation (Gemini API)           │
│    → Generate explanation for each rec          │
│    → Generate learning roadmap                  │
│    → Generate interview tips                    │
│                                                 │
│  Step 8: Return JSON response                   │
└───────────────────────┬─────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────┐
│              STREAMLIT FRONTEND                 │
│  Display: Role, Score, Reasons, Gaps, Roadmap   │
└─────────────────────────────────────────────────┘
```

## Confidence Score Formula

```
score = (skill_match × 0.40)
      + (domain_match × 0.25)
      + (goal_alignment × 0.20)
      + (resource_availability × 0.15)
```

| Component | Weight | Calculation Method |
|---|---|---|
| Skill Match | 40% | % of required skills the student already has |
| Domain / Interest Match | 25% | Cosine similarity between embeddings |
| Career Goal Alignment | 20% | Text similarity (TF-IDF or embedding) |
| Resource Availability | 15% | Fraction of skill gaps with learning resources |

## Data Flow Diagram

```
datasets/
├── internships.csv  →  ChromaDB (internships collection)
├── careers.csv      →  ChromaDB (careers collection)
└── learning_resources.csv  →  In-memory DataFrame (for gap resolution)

User Resume (PDF)  →  Text Extraction  →  Profile Dict  →  Embedding  →  ChromaDB Query
```

## Architecture Diagram

> TODO: Replace this section with an actual diagram image (PNG/SVG).
> You can use draw.io, Mermaid, or Excalidraw.
> Save as `docs/architecture.png` and reference it in your README.
