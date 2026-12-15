from app.llm_config import llm

response = llm.call(
    "Reply with: Gemini connection successful!"
)

print("\nGemini response:")
print(response)