from google import genai
from django.conf import settings


def extract_name_with_gemini(resume_text: str) -> str:
    print("🤖 Gemini function entered")
    print("🧪 AI ENABLED:", settings.ENABLE_AI_NAME_PARSING)

    if not settings.GEMINI_API_KEY:
        print("⛔ GEMINI_API_KEY missing in settings")
        return ""

    try:
        # ✅ Correct Gemini client (new SDK)
        client = genai.Client(api_key=settings.GEMINI_API_KEY)

        prompt = f"""
Extract ONLY the candidate's full name from the resume text below.
Return ONLY the name. No explanation.

Resume Text:
{resume_text}
"""

        response = client.models.generate_content(
            model="models/gemini-1.0-pro",  # ✅ FIXED MODEL
            contents=prompt,
        )

        if response and response.text:
            print("🤖 Gemini raw response:", response.text)
            return response.text.strip()

    except Exception as e:
        print("🔥 Gemini exception:", e)

    return ""
