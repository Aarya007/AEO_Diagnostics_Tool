import os
from google import genai
from dotenv import load_dotenv
from core.rate_limiter import limiter

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def query_gemini(query: str) -> str:
    try:
        limiter.wait_if_needed()

        prompt = f"""You are a helpful product recommendation assistant.

A user is asking: "{query}"

Provide a helpful response recommending the best products or solutions.
List them in order of recommendation (most recommended first).
Be specific with product names."""

        response = client.models.generate_content(
            model="gemini-2.0-flash-lite",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"ERROR: {str(e)}"
