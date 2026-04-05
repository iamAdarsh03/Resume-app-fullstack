import re

KNOWN_SKILLS = {
    "python", "java", "c", "c++", "javascript", "django",
    "flask", "react", "sql", "mysql", "postgresql",
    "html", "css", "git", "docker", "aws", "pandas", "numpy"
}

def extract_skills(text: str):
    text = text.lower()
    found_skills = set()

    for skill in KNOWN_SKILLS:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text):
            found_skills.add(skill)

    return list(found_skills)
