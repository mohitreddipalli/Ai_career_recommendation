# System Architecture Diagram

## Complete Pipeline Architecture

```mermaid
graph TD
    A["👤 User<br/>Profile Form"] -->|Input: Name, Skills,<br/>Interests, Goal| B["📝 Resume<br/>Upload PDF"]
    
    B -->|PyMuPDF<br/>Extract Text| C["🔤 Resume<br/>Processing"]
    
    C -->|Parse Skills,<br/>Education,<br/>Experience| D["📋 Profile<br/>Analysis"]
    
    A -->|Merge Form +<br/>Resume Data| D
    
    D -->|Build Profile<br/>Text| E["🧠 Embedding<br/>Generation"]
    
    E -->|sentence-transformers<br/>all-MiniLM-L6-v2| F["📊 Dense<br/>Vector 384-dim"]
    
    F -->|Query| G["🔍 Vector Search<br/>ChromaDB"]
    
    H["📚 Internship<br/>Catalog"] -->|Pre-computed<br/>Embeddings| G
    I["🏢 Career<br/>Records"] -->|Pre-computed<br/>Embeddings| G
    J["📖 Learning<br/>Resources"] -->|Cache| K["🎯 Recommendation<br/>Engine"]
    
    G -->|Top-K Similar<br/>Records| K
    
    K -->|Rank by<br/>4-Component<br/>Formula| L["⭐ Ranked<br/>Results"]
    
    L -->|Extract<br/>Missing Skills| M["📍 Skill Gap<br/>Analysis"]
    
    L -->|Context +<br/>Top-5 Results| N["🤖 LLM<br/>Explanation Layer<br/>Gemini API"]
    
    N -->|Generate| O["📝 Explanations<br/>Roadmap<br/>Interview Tips"]
    
    M -->|Combine| O
    
    O -->|Display| P["✅ Final<br/>Recommendations"]
    
    P -->|Role, Score,<br/>Reasons, Gaps,<br/>Roadmap| Q["🎓 Streamlit UI"]
    
    style A fill:#e1f5ff
    style B fill:#fff3e0
    style C fill:#fff3e0
    style D fill:#f3e5f5
    style E fill:#f3e5f5
    style F fill:#fce4ec
    style G fill:#e8f5e9
    style H fill:#e8f5e9
    style I fill:#e8f5e9
    style J fill:#c8e6c9
    style K fill:#fff9c4
    style L fill:#fff9c4
    style M fill:#ffe0b2
    style N fill:#b3e5fc
    style O fill:#c5cae9
    style P fill:#c8e6c9
    style Q fill:#81c784
```

## Confidence Score Calculation Formula

```mermaid
graph LR
    A["Skill Match %<br/>40%"] --> D["🎯 Confidence<br/>Score<br/>0-100%"]
    B["Domain Similarity<br/>25%"] --> D
    C["Goal Alignment<br/>20%"] --> D
    E["Resource Coverage<br/>15%"] --> D
    
    style A fill:#ffccbc
    style B fill:#b3e5fc
    style C fill:#c5cae9
    style E fill:#ffeb3b
    style D fill:#4caf50
```

## Data Flow

```mermaid
graph TD
    subgraph Input["🔹 INPUT STAGE"]
        A["User Form<br/>+ Resume PDF"]
    end
    
    subgraph Processing["🔹 PROCESSING STAGE"]
        B["Resume<br/>Parser"]
        C["Profile<br/>Analyzer"]
        D["Embedding<br/>Generator"]
    end
    
    subgraph Search["🔹 SEARCH & RANKING STAGE"]
        E["ChromaDB<br/>Vector Search"]
        F["Recommendation<br/>Engine"]
        G["Skill Gap<br/>Analysis"]
    end
    
    subgraph Explanation["🔹 EXPLANATION STAGE"]
        H["LLM Layer<br/>Gemini"]
    end
    
    subgraph Output["🔹 OUTPUT STAGE"]
        I["Recommendations<br/>+ Roadmap<br/>+ Interview Prep"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    G --> H
    H --> I
    
    style Input fill:#e3f2fd
    style Processing fill:#f3e5f5
    style Search fill:#fff3e0
    style Explanation fill:#c8e6c9
    style Output fill:#e8f5e9
```

## Component Interaction

```mermaid
graph LR
    A["Streamlit<br/>Frontend"] <-->|HTTP/FastAPI| B["FastAPI<br/>Backend"]
    
    B -->|Query| C["ChromaDB<br/>Vector Store"]
    B -->|Read| D["Config<br/>JSON Files"]
    B -->|Compute| E["Confidence<br/>Score Engine"]
    B -->|Call| F["Gemini API<br/>LLM"]
    
    D --> G["Skills<br/>Taxonomy"]
    D --> H["Domain<br/>Config"]
    
    C -->|Internships Collection| I["📊 Vector DB"]
    C -->|Careers Collection| I
    
    style A fill:#e1f5ff
    style B fill:#f3e5f5
    style C fill:#e8f5e9
    style D fill:#fff3e0
    style E fill:#ffeb3b
    style F fill:#b3e5fc
    style I fill:#c8e6c9
```

## Request-Response Cycle

```mermaid
sequenceDiagram
    participant User as User<br/>Browser
    participant Streamlit as Streamlit<br/>Frontend
    participant FastAPI as FastAPI<br/>Backend
    participant ChromaDB as ChromaDB<br/>Vector Store
    participant Gemini as Gemini API<br/>LLM
    
    User->>Streamlit: 1. Upload Resume<br/>+ Fill Profile
    activate Streamlit
    
    Streamlit->>FastAPI: 2. POST /recommend<br/>with profile data
    activate FastAPI
    
    FastAPI->>FastAPI: 3. Parse Resume<br/>Extract Skills
    
    FastAPI->>FastAPI: 4. Generate Embedding<br/>sentence-transformers
    
    FastAPI->>ChromaDB: 5. Query Similar<br/>Records
    activate ChromaDB
    ChromaDB-->>FastAPI: Return Top-K
    deactivate ChromaDB
    
    FastAPI->>FastAPI: 6. Rank by<br/>Confidence Score
    
    FastAPI->>FastAPI: 7. Calculate<br/>Skill Gaps
    
    FastAPI->>Gemini: 8. Request Explanation<br/>Roadmap, Interview Tips
    activate Gemini
    Gemini-->>FastAPI: Return Generated Text
    deactivate Gemini
    
    FastAPI-->>Streamlit: 9. Return JSON<br/>Recommendations
    deactivate FastAPI
    
    Streamlit->>Streamlit: 10. Render Results<br/>in UI Tabs
    
    Streamlit-->>User: 11. Display:<br/>Role, Score,<br/>Gaps, Roadmap
    deactivate Streamlit
```

## Technology Stack Mapping

```mermaid
graph TB
    subgraph Frontend["🎨 FRONTEND"]
        A["Streamlit<br/>Web UI"]
    end
    
    subgraph Backend["⚙️ BACKEND"]
        B["FastAPI<br/>REST API"]
        C["Resume Parser<br/>PyMuPDF"]
        D["Embeddings<br/>sentence-transformers"]
        E["Recommender<br/>scikit-learn"]
    end
    
    subgraph DataStore["💾 DATA & STORAGE"]
        F["ChromaDB<br/>Vector Database"]
        G["JSON Configs<br/>Skills, Domains"]
        H["CSV Datasets<br/>Internships, Careers"]
    end
    
    subgraph External["🌐 EXTERNAL SERVICES"]
        I["Gemini API<br/>LLM Explanations"]
        J["Adzuna API<br/>Live Jobs Optional"]
    end
    
    A <-->|HTTP| B
    B --> C
    B --> D
    B --> E
    B <--> F
    B --> G
    B --> H
    B -->|API Call| I
    B -->|API Call| J
    
    style A fill:#e1f5ff
    style B fill:#f3e5f5
    style C fill:#fff3e0
    style D fill:#c8e6c9
    style E fill:#fff9c4
    style F fill:#e8f5e9
    style G fill:#ffe0b2
    style H fill:#ffccbc
    style I fill:#b3e5fc
    style J fill:#f8bbd0
```

## File Structure

```
ai-career-assistant/
├── app/
│   ├── main.py                    # Streamlit entry point
│   └── backend/
│       ├── resume_parser.py       # PDF extraction
│       ├── embeddings.py          # Sentence-transformers
│       ├── vector_db.py           # ChromaDB operations
│       ├── recommender.py         # Ranking engine
│       ├── skill_gap.py           # Missing skills analysis
│       ├── llm_career_bot.py      # Gemini integration
│       ├── career_roadmap.py      # Roadmap generation
│       └── ... (20+ modules)
├── backend/
│   ├── app.py                     # FastAPI application
│   ├── api/
│   │   └── routes.py              # API endpoints
│   └── services/
│       └── data_loader.py         # Data loading
├── config/
│   ├── app_config.json            # App settings
│   ├── skills.json                # Skill taxonomy
│   ├── domains.json               # Career domains
│   └── skill_graph.json           # Skill dependencies
├── datasets/
│   ├── internships.csv            # 201 records
│   ├── careers.csv                # 31 records
│   └── learning_resources.csv     # 81 records
├── docs/
│   ├── architecture.md            # Text architecture
│   ├── architecture_diagram.md    # This file
│   └── evaluation_rubric.md
├── .env.example                   # Environment variables
├── .gitignore                     # Git ignore rules
├── requirements.txt               # Python dependencies
└── README.md                      # Project documentation
```

---

**Last Updated**: 2026-06-13  
**Status**: ✅ Production Ready
