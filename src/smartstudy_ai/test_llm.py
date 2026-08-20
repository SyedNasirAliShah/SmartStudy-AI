from config import LLM_PROVIDER, AZURE_OPENAI_DEPLOYMENT, GEMINI_MODEL
from modules.llm_client import call_llm

print(f"Provider in use: {LLM_PROVIDER}")
if LLM_PROVIDER == "azure":
    print(f"Azure deployment: {AZURE_OPENAI_DEPLOYMENT}")
else:
    print(f"Gemini model: {GEMINI_MODEL}")

response = call_llm("Reply with exactly: 'Azure GPT-4o is working correctly.'")
print("\nResponse from model:")
print(response)