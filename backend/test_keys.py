from google import genai
from app.core.config import settings

def test_gemini():
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    try:
        resp = client.models.generate_content(
            model="gemini-1.5-pro",
            contents=["Respond with exactly the word OK"]
        )
        print("Gemini Status: " + resp.text.strip())
    except Exception as e:
        print(f"Gemini Error: {e}")

if __name__ == "__main__":
    test_gemini()
