# Dynamic Configuration System

## Overview
All hardcoding has been removed from the project. The system now uses JSON-based configuration files to manage:
- Skill categories and databases
- Career domains and specializations
- Scoring weights and thresholds
- Skill dependency graphs
- API configurations
- UI settings and constraints

## Configuration Files

### 1. `config/app_config.json`
Main application configuration including:
- **UI Config**: Page titles, tabs, form labels
- **Constraints**: Resume size limits, display limits, etc.
- **Scoring**: Confidence score weights and match thresholds
- **API Config**: Adzuna API settings
- **Embedding Model**: Model for generating embeddings
- **Text Processing**: Resume parsing and skill extraction settings

**Example:**
```json
{
  "constraints": {
    "max_resume_mb": 5,
    "job_recommendations_limit": 50
  },
  "scoring": {
    "confidence_score": {
      "skill_match_weight": 0.40,
      "domain_match_weight": 0.25
    }
  }
}
```

### 2. `config/skills.json`
Comprehensive skill database organized by categories:
- Programming Languages
- Web Development
- Databases
- Machine Learning & AI
- Data Science
- Cloud & DevOps
- Data Engineering
- Business Intelligence
- Mobile Development
- Frameworks & Libraries
- Soft Skills
- Specializations
- Additional Tools

**Example:**
```json
{
  "categories": {
    "Programming Languages": {
      "icon": "💻",
      "description": "Core programming languages",
      "skills": ["python", "java", "javascript", ...]
    }
  }
}
```

### 3. `config/domains.json`
Career domains and specialization mappings:
- Domain definitions with keywords, job titles, internship titles
- Specialization mapping (what skills define each specialization)
- Internship detection keywords

**Example:**
```json
{
  "domains": {
    "Full Stack Development": {
      "keywords": ["full stack", "mern", "mean"],
      "required_skills": ["javascript", "react", "nodejs"]
    }
  },
  "specialization_mapping": {
    "Full Stack Developer": ["python", "javascript", "react", ...]
  }
}
```

### 4. `config/skill_graph.json`
Skill dependency graph showing learning paths:
- Maps each skill to skills that should be learned next
- Used for generating learning recommendations

**Example:**
```json
{
  "skill_graph": {
    "python": ["numpy", "pandas", "django", "tensorflow"],
    "numpy": ["pandas", "data analysis", "scipy"]
  }
}
```

## Configuration Loader

### `app/backend/config_loader.py`
Central module for loading and accessing all configurations:

```python
from app.backend.config_loader import (
    get_all_skills,
    get_all_domains,
    get_skill_categories,
    get_confidence_weights,
    get_constraint,
    get_specialization_mapping,
    get_internship_keywords
)

# Get all skills
skills = get_all_skills()

# Get specific constraint
max_mb = get_constraint("max_resume_mb", 5)

# Get scoring weights
weights = get_confidence_weights()
```

## Making Changes to Configuration

### Adding a New Skill
Edit `config/skills.json`:
```json
{
  "categories": {
    "Programming Languages": {
      "skills": ["python", "java", "rust"]  // Add new skill here
    }
  }
}
```

### Adding a New Domain
Edit `config/domains.json`:
```json
{
  "domains": {
    "New Domain": {
      "keywords": ["keyword1", "keyword2"],
      "job_titles": ["Title 1", "Title 2"],
      "required_skills": ["skill1", "skill2"]
    }
  }
}
```

### Changing Scoring Weights
Edit `config/app_config.json`:
```json
{
  "scoring": {
    "confidence_score": {
      "skill_match_weight": 0.50,  // Changed from 0.40
      "domain_match_weight": 0.20
    }
  }
}
```

## Updated Modules

### `skill_extractor.py`
- Now loads skills from `config/skills.json`
- Dynamically builds skill database
- No hardcoded skill lists

### `job_recommender_by_domain.py`
- Loads domains from `config/domains.json`
- Dynamically categorizes jobs by domain
- No hardcoded domain mappings

### `confidence_score.py`
- Loads weights from `config/app_config.json`
- Dynamically calculates confidence scores
- Weights can be adjusted without code changes

### `skill_graph.py`
- Loads skill dependencies from `config/skill_graph.json`
- Generates learning paths dynamically

### `live_job_api.py`
- Loads API configuration from `config/app_config.json`
- Uses dynamic skill database for job skill extraction
- No hardcoded skill libraries

## Benefits of Dynamic Configuration

1. **Maintainability**: Update configurations without changing code
2. **Scalability**: Easily add new skills, domains, or specializations
3. **Flexibility**: Different configurations for different environments
4. **Version Control**: Configuration changes tracked separately
5. **No Redeployment**: Update configs and restart (no code compilation)

## Reloading Configuration

If configurations are updated at runtime:
```python
from app.backend.config_loader import get_config_loader

# Get loader instance
loader = get_config_loader()

# Reload all configurations
loader.reload()
```

## Configuration Validation

Ensure JSON files are valid:
```bash
python -m json.tool config/skills.json
python -m json.tool config/domains.json
python -m json.tool config/app_config.json
python -m json.tool config/skill_graph.json
```

## Environment-Specific Configuration

To support different environments, create:
- `config/app_config.dev.json` - Development settings
- `config/app_config.prod.json` - Production settings

Then update `config_loader.py` to select based on `ENV` variable.

---

**Last Updated**: 2026-06-12  
**Removed Hardcoding**: All hardcoded values moved to JSON configuration
