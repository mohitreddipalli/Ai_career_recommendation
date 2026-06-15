def get_course_recommendations(missing_skills):

    course_map = {
        "python": [
            "https://www.coursera.org/learn/python",
            "https://www.youtube.com/results?search_query=python+tutorial"
        ],
        "machine learning": [
            "https://www.coursera.org/learn/machine-learning",
            "https://www.youtube.com/results?search_query=machine+learning+course"
        ],
        "sql": [
            "https://www.coursera.org/learn/sql-for-data-science",
            "https://www.youtube.com/results?search_query=sql+tutorial"
        ],
        "react": [
            "https://react.dev/learn",
            "https://www.youtube.com/results?search_query=react+js+tutorial"
        ],
        "docker": [
            "https://www.youtube.com/results?search_query=docker+tutorial",
            "https://docs.docker.com/get-started/"
        ],
        "aws": [
            "https://www.aws.training/",
            "https://www.youtube.com/results?search_query=aws+cloud+fundamentals"
        ]
    }

    recommendations = []

    for skill in missing_skills:
        skill_lower = skill.lower()

        if skill_lower in course_map:
            recommendations.append({
                "skill": skill,
                "courses": course_map[skill_lower]
            })

    return recommendations