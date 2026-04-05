import re

# -----------------------------
# Rule-based name extraction
# -----------------------------
def extract_name_rule_based(text: str):
    """
    Heuristic:
    - First non-empty lines
    - Alphabetic words only
    - No email / phone
    """
    lines = [l.strip() for l in text.splitlines() if l.strip()]

    for line in lines[:5]:
        if (
            len(line.split()) <= 4
            and re.match(r"^[A-Za-z .'-]+$", line)
            and not re.search(r"\d|@", line)
        ):
            return line.strip(), "rule"

    return None, None


def validate_name(name: str):
    if not name:
        return False

    return (
        len(name.split()) >= 2
        and len(name) <= 50
        and name.replace(" ", "").isalpha()
    )


# -----------------------------
# Public API (used by views)
# -----------------------------
def extract_candidate_name(resume_text: str):
    # 1️⃣ Rule-based first
    name, source = extract_name_rule_based(resume_text)

    print("🧠 Rule-based name:", name)
    print("🧠 Rule-based source:", source)

    if name and validate_name(name) and name.lower() not in ["profile", "resume", "summary"]:

        return name, source

    # 2️⃣ AI fallback (Gemini)
    try:
        from parserapp.ai_utils import extract_name_with_gemini
        print("🤖 Trying Gemini fallback...")

        ai_name = extract_name_with_gemini(resume_text)

        if ai_name and validate_name(ai_name):
            print("✅ Gemini extracted name:", ai_name)
            return ai_name, "ai"

    except Exception as e:
        print("🔥 Gemini fallback failed:", e)

    # 3️⃣ Final fallback
    return "Unknown", "unknown"
