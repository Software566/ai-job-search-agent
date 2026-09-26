from typing import List, Dict


# --------------------------------------------------
# Demo Job Database
# --------------------------------------------------

DEMO_JOBS = [

    {
        "title": "Junior Software Engineer",
        "company": "TechNova",
        "location": "Remote",
        "skills": [
            "python",
            "java",
            "sql",
            "git"
        ],
        "description": (
            "Build backend services, write tests, "
            "work with APIs and databases."
        ),
        "url": "https://www.linkedin.com/jobs/"
    },

    {
        "title": "Python Developer",
        "company": "DataWorks",
        "location": "Remote",
        "skills": [
            "python",
            "sql",
            "pandas",
            "api",
            "git"
        ],
        "description": (
            "Develop Python applications and "
            "data-processing services."
        ),
        "url": "https://www.linkedin.com/jobs/"
    },

    {
        "title": "Java Backend Developer",
        "company": "CloudStack",
        "location": "Bengaluru, India",
        "skills": [
            "java",
            "spring",
            "sql",
            "rest",
            "git"
        ],
        "description": (
            "Create scalable Java backend services "
            "and REST APIs."
        ),
        "url": "https://www.linkedin.com/jobs/"
    },

    {
        "title": "Full Stack Developer",
        "company": "BuildLabs",
        "location": "Gurugram, India",
        "skills": [
            "java",
            "python",
            "javascript",
            "sql",
            "react"
        ],
        "description": (
            "Work across frontend and backend "
            "systems in a product team."
        ),
        "url": "https://www.linkedin.com/jobs/"
    }
]


# --------------------------------------------------
# Job Search Function
# --------------------------------------------------

def fetch_jobs(role: str, location: str) -> List[Dict]:
    """
    Search jobs using role and location.
    """

    role_words = set(
        role.lower().split()
    )

    location_words = set(
        location.lower().split()
    )

    matches = []

    for job in DEMO_JOBS:

        # Combine job information into searchable text
        searchable_text = " ".join([
            job["title"],
            job["company"],
            job["location"],
            job["description"],
            " ".join(job["skills"])
        ]).lower()

        # Check role
        role_match = (
            not role_words
            or any(
                word in searchable_text
                for word in role_words
            )
        )

        # Check location
        location_lower = location.lower().strip()

        location_match = (
            not location_lower
            or (
                location_lower == "remote"
                and "remote" in searchable_text
            )
            or any(
                word in job["location"].lower()
                for word in location_words
            )
        )

        # Add matching job
        if role_match and location_match:
            matches.append(job.copy())

    # If nothing matches, return all demo jobs
    if not matches:
        return [
            job.copy()
            for job in DEMO_JOBS
        ]

    return matches


# --------------------------------------------------
# Match Score Function
# --------------------------------------------------

def calculate_match_score(
    job: Dict,
    user_skills: List[str]
) -> int:
    """
    Calculate the percentage of user skills
    that match the job requirements.
    """

    # No skills provided
    if not user_skills:
        return 0

    # Convert job skills into a set
    job_skills = {
        skill.lower()
        for skill in job.get("skills", [])
    }

    # Count matching skills
    matched_skills = sum(
        1
        for skill in user_skills
        if skill.lower() in job_skills
    )

    # Calculate percentage
    score = (
        matched_skills
        / len(user_skills)
    ) * 100

    return round(score)