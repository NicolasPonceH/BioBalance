import google.generativeai as genai
from app.core.config import settings

def test_gemini():
    genai.configure(api_key=settings.GEMINI_API_KEY)
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        resp = model.generate_content("Respond with exactly the word OK")
        print("Gemini Status: " + resp.text.strip())
    except Exception as e:
        print(f"Gemini Error: {e}")

if __name__ == "__main__":
    test_gemini()
