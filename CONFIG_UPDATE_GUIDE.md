# Configuration Update Guide

## Quick Reference for Common Changes

### Adding a New Programming Language/Skill

1. **Open** `config/skills.json`
2. **Find** the appropriate category (e.g., "Programming Languages")
3. **Add** the skill to the skills array:

```json
"Programming Languages": {
  "skills": [
    "python", "java", "rust", "zig"  // ← Add new skill here
  ]
}
```

4. **Save** the file
5. **Restart** the application (changes load automatically on next run)

---

### Adding a New Career Domain

1. **Open** `config/domains.json`
2. **Add** new domain to the "domains" section:

```json
"Blockchain Development": {
  "icon": "⛓️",
  "keywords": ["blockchain", "web3", "solidity", "ethereum"],
  "job_titles": ["Blockchain Developer", "Smart Contract Engineer"],
  "internship_titles": ["Blockchain Intern", "Web3 Intern"],
  "required_skills": ["solidity", "javascript", "ethereum", "cryptography"]
}
```

3. **Add** to specialization_mapping if needed:

```json
"Blockchain Developer": ["solidity", "javascript", "ethereum", "web3"]
```

4. **Save** the file

---

### Updating Specialization Skills

1. **Open** `config/domains.json`
2. **Find** the specialization in "specialization_mapping"
3. **Modify** the skills array:

```json
"Machine Learning Engineer": [
  "python", "tensorflow", "pytorch",  // Add/remove skills
  "scikit-learn", "nlp", "jax"        // ← Added jax
]
```

4. **Save** the file

---

### Adjusting Confidence Score Weights

1. **Open** `config/app_config.json`
2. **Find** the "scoring.confidence_score" section
3. **Modify** the weights (must sum to 1.0):

```json
"confidence_score": {
  "skill_match_weight": 0.45,        // ↑ Increased
  "domain_match_weight": 0.20,       // ↓ Decreased
  "goal_alignment_weight": 0.20,
  "resource_score_weight": 0.15
}
```

4. **Save** the file

---

### Adding a Skill Dependency

1. **Open** `config/skill_graph.json`
2. **Find** or **create** an entry for the base skill:

```json
{
  "skill_graph": {
    "rust": ["webassembly", "systems programming", "embedded systems"],
    "webassembly": ["javascript", "performance optimization"]  // ← New entry
  }
}
```

3. **Save** the file

---

### Changing API Configuration

1. **Open** `config/app_config.json`
2. **Find** the "api_config.adzuna" section:

```json
"adzuna": {
  "enabled": true,
  "pages": 10,              // ← Increase from 5 to 10
  "results_per_page": 100   // ← Increase from 50 to 100
}
```

3. **Save** the file
4. **Restart** for API changes to take effect

---

### Modifying UI Labels and Constraints

1. **Open** `config/app_config.json`
2. **Find** the relevant section:

```json
{
  "constraints": {
    "max_resume_mb": 10,              // ← Increase from 5 to 10
    "job_recommendations_limit": 100  // ← Increase from 50 to 100
  },
  "ui_config": {
    "page_title": "AI Career Assistant"  // ← Change title
  }
}
```

3. **Save** the file

---

## Bulk Updates

### Example: Add Multiple Skills at Once

Open `config/skills.json` and add to the appropriate category:

```json
"Data Science": {
  "skills": [
    "pandas", "numpy", "scipy",
    "polars",        // ← New
    "dask",          // ← New
    "duckdb"         // ← New
  ]
}
```

---

## Validation Checklist

After making changes:

- ✅ JSON syntax is valid (no trailing commas, proper quotes)
- ✅ Skills are lowercase for matching
- ✅ Confidence weights sum to 1.0
- ✅ All domain keywords are unique
- ✅ No duplicate entries

**Test JSON validity:**
```bash
python -m json.tool config/skills.json
```

---

## Common Mistakes to Avoid

❌ **Mistake**: Hardcoding values in Python files instead of config
✅ **Solution**: All values go in `config/` JSON files

❌ **Mistake**: Forgetting closing brackets or quotes in JSON
✅ **Solution**: Validate with `python -m json.tool config/file.json`

❌ **Mistake**: Using inconsistent skill names (Python vs python)
✅ **Solution**: Keep skills lowercase for consistent matching

❌ **Mistake**: Confidence weights not summing to 1.0
✅ **Solution**: Verify: 0.40 + 0.25 + 0.20 + 0.15 = 1.0

❌ **Mistake**: Missing "icon" field in domain
✅ **Solution**: Add emoji icons for better UI (e.g., "🤖", "💻", "📊")

---

## Reloading Configuration at Runtime

If you need to reload config without restarting:

```python
from app.backend.config_loader import get_config_loader

loader = get_config_loader()
loader.reload()

# Now all changes are loaded
skills = loader.get_all_skills()
```

---

## Configuration File Structure

```
config/
├── app_config.json          ← Main settings, UI, constraints
├── skills.json              ← Skill categories and skills
├── domains.json             ← Career domains and specializations
└── skill_graph.json         ← Skill dependency graph
```

---

## Emergency Rollback

If something goes wrong:

1. **Restore** the JSON file from backup/git
2. **Verify** JSON is valid
3. **Restart** the application

Git command to restore:
```bash
git checkout config/skills.json
```

---

## Adding Custom Skill Categories

1. **Open** `config/skills.json`
2. **Add** new category object:

```json
{
  "categories": {
    "Custom Category": {
      "icon": "🎯",
      "description": "Your description here",
      "skills": ["skill1", "skill2", "skill3"]
    }
  }
}
```

3. **Save** and **restart** application

---

## Support for Multiple Environments

Create environment-specific configs:
- `config/app_config.dev.json` - Development (more logging, lower limits)
- `config/app_config.prod.json` - Production (optimized, higher limits)

Then in `config_loader.py`, load based on `ENV` variable:

```python
env = os.getenv("ENV", "dev")
config_file = f"app_config.{env}.json"
```

---

**Last Updated**: 2026-06-12
