
import json
from langchain_core.messages import HumanMessage
from config import (
    LLM_PROVIDER,
    GEMINI_API_KEY, GEMINI_MODEL,
    AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_KEY, AZURE_OPENAI_DEPLOYMENT,
)
from utils.logger import get_logger

logger = get_logger(__name__)


class LLMError(Exception):
    """Friendly, user-facing wrapper for any LLM call failure."""
    pass


if LLM_PROVIDER == "azure":
    from openai import OpenAI
    if not (AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_KEY):
        logger.warning("AZURE_OPENAI_ENDPOINT / AZURE_OPENAI_KEY not set. Add them to your .env file.")
    _azure_client = OpenAI(base_url=AZURE_OPENAI_ENDPOINT, api_key=AZURE_OPENAI_KEY)


def _call_gemini(prompt: str, expect_json: bool) -> str:
    from langchain_google_genai import ChatGoogleGenerativeAI
    kwargs = {"response_mime_type": "application/json"} if expect_json else {}
    model = ChatGoogleGenerativeAI(model=GEMINI_MODEL, google_api_key=GEMINI_API_KEY, **kwargs)
    response = model.invoke([HumanMessage(content=prompt)])
    return response.content


def _call_azure(prompt: str, expect_json: bool) -> str:
    kwargs = {"response_format": {"type": "json_object"}} if expect_json else {}
    response = _azure_client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT,
        messages=[{"role": "user", "content": prompt}],
        **kwargs,
    )
    return response.choices[0].message.content


def call_llm(prompt: str, expect_json: bool = False) -> str:
    try:
        if LLM_PROVIDER == "azure":
            return _call_azure(prompt, expect_json)
        else:
            return _call_gemini(prompt, expect_json)
    except Exception as e:
        logger.error(f"LLM call failed (provider={LLM_PROVIDER}): {e}")
        message = str(e)
        if "RESOURCE_EXHAUSTED" in message or "429" in message or "quota" in message.lower():
            raise LLMError(
                "The AI service has hit its free-tier rate limit for today. "
                "Please wait a minute and try again."
            ) from e
        if "401" in message or "invalid_api_key" in message.lower() or "PERMISSION_DENIED" in message:
            raise LLMError(
                "The AI service rejected the request (invalid or expired API key). "
                "Please check your .env configuration."
            ) from e
        raise LLMError(
            "Something went wrong while contacting the AI service. Please try again in a moment."
        ) from e


def call_llm_json(prompt: str) -> dict:
    raw = call_llm(prompt, expect_json=True)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        cleaned = raw.strip().removeprefix("```json").removesuffix("```").strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            raise LLMError("The AI returned an unexpected format. Please try generating again.") from e