def generate_roadmap(missing_skills):

    if not missing_skills:
        return [
            "You already satisfy all required skills",
            "Start applying for internships",
            "Build portfolio projects",
            "Practice interview questions"
        ]

    roadmap = []

    for skill in missing_skills:

        roadmap.append(
            f"Learn {skill}"
        )

        roadmap.append(
            f"Build a project using {skill}"
        )

    return roadmap