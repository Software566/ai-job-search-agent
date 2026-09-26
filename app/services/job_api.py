import os
from typing import Dict, List

import requests


class JobAPI:
    """Fetch jobs from an external API."""


    def __init__(self):
        self.api_url = os.getenv("JOB_API_URL", "")
        self.api_key = os.getenv("JOB_API_KEY", "")


    def search_jobs(
        self,
        role: str,
        location: str = "Remote",
        limit: int = 10
    ) -> List[Dict]:
        """Search for jobs."""

        if not self.api_url:
            return self._demo_jobs(
                role,
                location
            )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        params = {
            "query": role,
            "location": location,
            "limit": limit
        }

        response = requests.get(
            self.api_url,
            headers=headers,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        return data.get("jobs", [])


    def _demo_jobs(
        self,
        role: str,
        location: str
    ) -> List[Dict]:
        """Temporary jobs for development."""

        jobs = [
            {
                "id": "demo-1",
                "title": "AI Engineer",
                "company": "Demo AI",
                "location": location,
                "skills": [
                    "python",
                    "machine learning",
                    "pytorch",
                    "fastapi"
                ],
                "description": (
                    "Build AI and machine learning "
                    "applications using Python, "
                    "PyTorch and FastAPI."
                ),
                "url": "https://example.com/job/1"
            },
            {
                "id": "demo-2",
                "title": "Machine Learning Engineer",
                "company": "Demo ML",
                "location": location,
                "skills": [
                    "python",
                    "machine learning",
                    "tensorflow",
                    "sql"
                ],
                "description": (
                    "Develop machine learning models "
                    "and production ML systems."
                ),
                "url": "https://example.com/job/2"
            },
            {
                "id": "demo-3",
                "title": "Java Backend Developer",
                "company": "Demo Backend",
                "location": location,
                "skills": [
                    "java",
                    "spring",
                    "sql",
                    "rest api",
                    "git",
                    "microservices"
                ],
                "description": (
                    "Design and build backend services, APIs, and "
                    "data access layers using Java and Spring."
                ),
                "url": "https://example.com/job/3"
            },
            {
                "id": "demo-4",
                "title": "Full Stack Developer",
                "company": "Demo Stack",
                "location": location,
                "skills": [
                    "java",
                    "javascript",
                    "typescript",
                    "react",
                    "node.js",
                    "sql",
                    "git"
                ],
                "description": (
                    "Build responsive web applications and backend services "
                    "across the product stack."
                ),
                "url": "https://example.com/job/4"
            },
            {
                "id": "demo-5",
                "title": "Product Manager",
                "company": "Demo Product",
                "location": location,
                "skills": [
                    "product management",
                    "roadmap",
                    "market research",
                    "analytics",
                    "sql",
                    "user stories",
                    "agile",
                    "stakeholder management"
                ],
                "description": (
                    "Define product strategy, own the roadmap, "
                    "prioritize features, and work closely with "
                    "engineering, design, and stakeholders."
                ),
                "url": "https://example.com/job/5"
            },
            {
                "id": "demo-6",
                "title": "Project Manager",
                "company": "Demo Ops",
                "location": location,
                "skills": [
                    "project management",
                    "stakeholder management",
                    "agile",
                    "jira",
                    "analytics",
                    "sql"
                ],
                "description": (
                    "Coordinate cross-functional teams, manage "
                    "delivery plans, and drive roadmap execution."
                ),
                "url": "https://example.com/job/6"
            },
            {
                "id": "demo-7",
                "title": "Cybersecurity Analyst",
                "company": "Demo Security",
                "location": location,
                "skills": [
                    "cybersecurity",
                    "information security",
                    "siem",
                    "incident response",
                    "vulnerability assessment",
                    "linux"
                ],
                "description": (
                    "Monitor security events, investigate incidents, "
                    "assess vulnerabilities, and improve security controls."
                ),
                "url": "https://example.com/job/7"
            },
            {
                "id": "demo-8",
                "title": "Security Engineer",
                "company": "Demo Defense",
                "location": location,
                "skills": [
                    "network security",
                    "penetration testing",
                    "ethical hacking",
                    "firewalls",
                    "linux",
                    "incident response"
                ],
                "description": (
                    "Design and test security controls, perform penetration "
                    "testing, and protect infrastructure and applications."
                ),
                "url": "https://example.com/job/8"
            },
            {
                "id": "demo-9",
                "title": "Mobile Developer",
                "company": "Demo Mobile",
                "location": location,
                "skills": [
                    "mobile development",
                    "android",
                    "kotlin",
                    "flutter",
                    "react native",
                    "git"
                ],
                "description": (
                    "Build and maintain mobile applications for Android "
                    "and iOS using modern mobile development frameworks."
                ),
                "url": "https://example.com/job/9"
            },
            {
                "id": "demo-10",
                "title": "iOS Developer",
                "company": "Demo Apps",
                "location": location,
                "skills": [
                    "ios",
                    "swift",
                    "mobile development",
                    "git",
                    "rest api"
                ],
                "description": (
                    "Develop reliable iOS applications with Swift, integrate "
                    "REST APIs, and improve mobile user experiences."
                ),
                "url": "https://example.com/job/10"
            }
        ]

        role_lower = (role or "").strip().lower()
        if not role_lower or role_lower in {"string", "none", "null"}:
            return jobs

        filtered_jobs = []
        for job in jobs:
            title = (job.get("title", "") or "").lower()
            searchable = " ".join([
                title,
                job.get("description", ""),
                " ".join(job.get("skills", []))
            ]).lower()

            if role_lower in searchable or any(word in searchable for word in role_lower.split()):
                filtered_jobs.append(job)

        return filtered_jobs or jobs