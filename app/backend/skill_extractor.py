import re
from collections import Counter
from .config_loader import (
    get_skill_categories,
    get_all_skills,
    get_specialization_mapping
)


def extract_skills(text):
    """Extract technical and soft skills from text with improved matching."""
    skill_categories = get_skill_categories()
    text_lower = text.lower()
    found_skills = {}  # skill -> category
    
    for category, config in skill_categories.items():
        skills = config.get("skills", [])
        for skill in skills:
            # Create word boundary pattern for better matching
            pattern = r"\b" + re.escape(skill.lower()) + r"\b"
            
            if re.search(pattern, text_lower):
                # Count occurrences
                matches = len(re.findall(pattern, text_lower))
                found_skills[skill] = {
                    "category": category,
                    "frequency": matches
                }
    
    # Sort by frequency of mention (more mentions = more confident)
    sorted_skills = sorted(
        found_skills.items(),
        key=lambda x: x[1]["frequency"],
        reverse=True
    )
    
    return [skill[0] for skill in sorted_skills]


def extract_skill_categories(skills):
    """Categorize extracted skills."""
    skill_categories = get_skill_categories()
    categorized = {}
    
    for skill in skills:
        for category, config in skill_categories.items():
            category_skills = config.get("skills", [])
            if skill.lower() in [s.lower() for s in category_skills]:
                if category not in categorized:
                    categorized[category] = []
                categorized[category].append(skill)
                break
    
    return categorized


def infer_specialization(skills):
    """Infer specialization from skills."""
    specialization_mapping = get_specialization_mapping()
    skills_lower = [s.lower() for s in skills]
    
    best_match = None
    best_score = 0
    
    for specialization, required_skills in specialization_mapping.items():
        required_lower = [s.lower() for s in required_skills]
        matches = sum(1 for skill in skills_lower if skill in required_lower)
        score = matches / len(required_skills) if required_skills else 0
        
        if score > best_score:
            best_score = score
            best_match = specialization
    
    return best_match if best_score >= 0.4 else "General Developer"


def skill_match_percentage(user_skills, required_skills):
    """Calculate skill match percentage."""
    if not required_skills:
        return 0
    
    user_set = {str(s).lower().strip() for s in user_skills}
    required_set = {str(s).lower().strip() for s in required_skills}
    
    if len(required_set) == 0:
        return 0
    
    matched = user_set.intersection(required_set)
    return round((len(matched) / len(required_set)) * 100, 2)


def get_missing_skill_categories(user_skills, required_skills):
    """Get missing skill categories for gap analysis."""
    categorized_required = extract_skill_categories(required_skills)
    categorized_user = extract_skill_categories(user_skills)
    
    missing_categories = {}
    
    for category, skills in categorized_required.items():
        user_category_skills = categorized_user.get(category, [])
        missing = [s for s in skills if s.lower() not in [u.lower() for u in user_category_skills]]
        
        if missing:
            missing_categories[category] = missing
    
    return missing_categories