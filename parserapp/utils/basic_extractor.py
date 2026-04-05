import re

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_REGEX = re.compile(r"\+?\d[\d\s\-]{8,15}\d")

def extract_email(text: str):
    match = EMAIL_REGEX.search(text)
    return match.group(0) if match else None

def extract_phone(text: str):
    match = PHONE_REGEX.search(text)
    return match.group(0) if match else None

def extract_name(text):
    lines = text.splitlines()
    return lines[0].strip() if lines else None
