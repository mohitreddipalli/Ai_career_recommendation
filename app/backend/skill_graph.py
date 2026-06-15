from .config_loader import get_skill_graph


def generate_learning_path(missing_skills):
    """Generate learning path for missing skills using dynamic skill graph"""
    skill_graph = get_skill_graph()
    path = []

    for skill in missing_skills:
        next_steps = skill_graph.get(skill.lower(), ["practice projects"])

        path.append({
            "skill": skill,
            "next_to_learn": next_steps
        })

    return path