from typing import List

class SkillExtractor:
    SKILLS = {
        "python",
        "java",
        "c++",
        "c#",
        "javascript",
        "typescript",
        "sql",
        "mysql",
        "postgresql",
        "mongodb",
        "fastapi",
        "flask",
        "django",
        "spring",
        "react",
        "node.js",
        "git",
        "docker",
        "kubernetes",
        "aws",
        "azure",
        "gcp",
        "machine learning",
        "deep learning",
        "artificial intelligence",
        "nlp",
        "pandas",
        "numpy",
        "scikit-learn",
        "tensorflow",
        "pytorch",
        "langchain",
        "rest api",
        "graphql",
        "product management",
        "product manager",
        "roadmap",
        "market research",
        "customer discovery",
        "stakeholder management",
        "user stories",
        "agile",
        "scrum",
        "jira",
        "figma",
        "a/b testing",
        "analytics",
        "cybersecurity",
        "information security",
        "network security",
        "penetration testing",
        "vulnerability assessment",
        "ethical hacking",
        "siem",
        "incident response",
        "firewalls",
        "linux",
        "mobile development",
        "android",
        "ios",
        "kotlin",
        "swift",
        "flutter",
        "react native",
        "mobile app development",
        "sql",
    }

    def extract_skills(self, text: str) -> List[str]:
        if not text:
            return []

        text = text.lower()
        found_skills = []

        for skill in sorted(self.SKILLS, key=lambda item: len(item), reverse=True):
            if skill in text and skill not in found_skills:
                found_skills.append(skill)

        return sorted(found_skills)