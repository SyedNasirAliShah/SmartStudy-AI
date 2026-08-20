import json
from config import (
    LLM_PROVIDER,
    GEMINI_API_KEY, GEMINI_MODEL,
    AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_KEY, AZURE_OPENAI_DEPLOYMENT,
)
from utils.logger import get_logger

logger = get_logger(__name__)

# Gemini

if LLM_PROVIDER == "gemini":
    import google.generativeai as genai
    if not GEMINI_API_KEY:
        logger.warning("GEMINI_API_KEY is not set. Add it to your .env file.")
    else:
        genai.configure(api_key=GEMINI_API_KEY)

# Azure OpenAI
if LLM_PROVIDER == "azure":
    from openai import OpenAI
    if not (AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_KEY):
        logger.warning("AZURE_OPENAI_ENDPOINT / AZURE_OPENAI_KEY not set. Add them to your .env file.")
    _azure_client = OpenAI(
        base_url=AZURE_OPENAI_ENDPOINT,
        api_key=AZURE_OPENAI_KEY,
    )


def _call_gemini(prompt: str, expect_json: bool) -> str:
    model = genai.GenerativeModel(GEMINI_MODEL)
    generation_config = {}
    if expect_json:
        generation_config["response_mime_type"] = "application/json"
    response = model.generate_content(prompt, generation_config=generation_config)
    return response.text


def _call_azure(prompt: str, expect_json: bool) -> str:
    kwargs = {}
    if expect_json:
        # Standard chat-completions JSON mode — forces valid JSON back.
        kwargs["response_format"] = {"type": "json_object"}

    response = _azure_client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT,
        messages=[{"role": "user", "content": prompt}],
        **kwargs,
    )
    return response.choices[0].message.content


def call_llm(prompt: str, expect_json: bool = False) -> str:
    """
    Sends a prompt to whichever provider is configured (LLM_PROVIDER)
    and returns the text response. Set expect_json=True when we need
    strictly parseable JSON back (used by quiz generation).
    """
    try:
        if LLM_PROVIDER == "azure":
            return _call_azure(prompt, expect_json)
        else:
            return _call_gemini(prompt, expect_json)
    except Exception as e:
        logger.error(f"LLM call failed (provider={LLM_PROVIDER}): {e}")
        raise


def call_llm_json(prompt: str) -> dict:
    """Calls the LLM expecting JSON and parses it safely."""
    raw = call_llm(prompt, expect_json=True)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # fallback: strip markdown code fences if the model added them
        cleaned = raw.strip().removeprefix("```json").removesuffix("```").strip()
        return json.loads(cleaned)
