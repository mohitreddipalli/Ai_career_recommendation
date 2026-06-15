def generate_career_roadmap(skills, goal):

    goal = str(goal).lower()

    roadmap = [

        {
            "phase": "Month 1 - Foundation",
            "tasks": [
                "Resume Optimization",
                "LinkedIn Branding",
                "DSA Practice",
                "Communication Skills"
            ]
        },

        {
            "phase": "Month 2 - Core Technologies",
            "tasks": [
                "Strengthen Domain Skills",
                "Build Mini Projects",
                "Git & GitHub",
                "Problem Solving"
            ]
        },

        {
            "phase": "Month 3 - Intermediate Projects",
            "tasks": [
                "Portfolio Project 1",
                "Portfolio Project 2",
                "Deploy Projects",
                "Documentation"
            ]
        },

        {
            "phase": "Month 4 - Advanced Skills",
            "tasks": [
                "System Design Basics",
                "Industry Tools",
                "Cloud Platforms",
                "Advanced Concepts"
            ]
        },

        {
            "phase": "Month 5 - Interview Preparation",
            "tasks": [
                "Mock Interviews",
                "Behavioral Questions",
                "Technical Questions",
                "Resume Review"
            ]
        },

        {
            "phase": "Month 6 - Job Readiness",
            "tasks": [
                "Daily Applications",
                "Networking",
                "Portfolio Polish",
                "Interview Tracking"
            ]
        }
    ]

    return roadmap