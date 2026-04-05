def calculate_ats_score(text):
    keywords = ["python", "django", "sql", "api", "react"]
    score = sum(1 for k in keywords if k in text.lower())
    return score * 10
