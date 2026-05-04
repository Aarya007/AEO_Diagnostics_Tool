from agents.gemini_agent import query_gemini
from agents.groq_agent import query_groq_llama, query_groq_mixtral

query = "best magnesium supplement for seniors"

print("=== GEMINI ===")
print(query_gemini(query))

print("\n=== LLAMA ===")
print(query_groq_llama(query))

print("\n=== MIXTRAL ===")
print(query_groq_mixtral(query))