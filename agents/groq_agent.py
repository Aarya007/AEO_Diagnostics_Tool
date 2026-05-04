import os
from groq import Groq
from dotenv import load_dotenv
from core.rate_limiter import limiter

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

PROMPT_TEMPLATE = """You are a helpful product recommendation assistant.

A user is asking: "{query}"

Provide a helpful response recommending the best products or solutions.
List them in order of recommendation (most recommended first).
Be specific with product names."""

def query_groq_llama(query: str) -> str:
    try:
        limiter.wait_if_needed()
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": PROMPT_TEMPLATE.format(query=query)}],
            max_tokens=1000
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"ERROR: {str(e)}"

def query_groq_mixtral(query: str) -> str:
    try:
        limiter.wait_if_needed()
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": PROMPT_TEMPLATE.format(query=query)}],
            max_tokens=1000
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"ERROR: {str(e)}"
