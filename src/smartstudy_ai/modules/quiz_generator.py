"""
Generates multiple-choice quizzes from the whole document or a
specific topic, requesting strict JSON so the UI can render it reliably.

The LLM doesn't always follow the requested schema exactly (e.g. it may
return options as plain strings instead of {"id","text"} objects, or
correct_answer instead of correct_option_id). normalize_quiz() below
fixes the response into one guaranteed shape no matter what variant
comes back, so pages/3_Quiz.py never has to guess.
"""
from modules.vector_store import get_all_chunks, retrieve_relevant_chunks
from modules.llm_client import call_llm_json
from config import DEFAULT_QUIZ_LENGTH
from utils.logger import get_logger

logger = get_logger(__name__)

LETTERS = ["A", "B", "C", "D", "E", "F"]

QUIZ_PROMPT_TEMPLATE = """Generate a {n}-question multiple-choice quiz based ONLY on the
content below. Each question must have exactly 4 options and one correct answer.

CONTENT:
{content}

Return ONLY valid JSON in this exact structure, no extra text. Follow the id/text
pairing exactly as shown -- "correct_option_id" MUST be one of "A", "B", "C", "D"
and MUST match the "id" of the correct entry in "options":
{{
  "topic": "short topic label",
  "questions": [
    {{
      "question": "the question text",
      "options": [
        {{"id": "A", "text": "first option text"}},
        {{"id": "B", "text": "second option text"}},
        {{"id": "C", "text": "third option text"}},
        {{"id": "D", "text": "fourth option text"}}
      ],
      "correct_option_id": "A",
      "explanation": "short reason why this is correct"
    }}
  ]
}}
"""


def _normalize_options(raw_options: list) -> list[dict]:
    """Converts options into [{"id": "A", "text": "..."}] no matter what
    shape the LLM actually returned (dicts, or plain strings)."""
    normalized = []
    for idx, opt in enumerate(raw_options):
        letter = LETTERS[idx] if idx < len(LETTERS) else str(idx)
        if isinstance(opt, dict):
            option_id = str(opt.get("id") or letter).strip()
            text = str(opt.get("text", "")).strip()
        else:
            option_id = letter
            text = str(opt).strip()
        normalized.append({"id": option_id, "text": text})
    return normalized


def _resolve_correct_id(question: dict, options: list[dict]) -> str:
    """Figures out which option is correct, whether the LLM gave us
    correct_option_id, the older correct_answer field, a bare letter,
    or the full option text."""
    raw = question.get("correct_option_id") or question.get("correct_answer")
    raw = str(raw).strip() if raw is not None else ""

    for opt in options:
        if opt["id"].upper() == raw.upper():
            return opt["id"]

    for opt in options:
        if opt["text"].strip().lower() == raw.strip().lower():
            return opt["id"]

    if raw and raw[0].upper() in LETTERS:
        for opt in options:
            if opt["id"].upper() == raw[0].upper():
                return opt["id"]

    logger.warning(f"Could not resolve correct answer for question: {question.get('question', '')[:50]}")
    return options[0]["id"] if options else ""


def _normalize_quiz(raw_quiz: dict) -> dict:
    questions = []
    for q in raw_quiz.get("questions", []):
        options = _normalize_options(q.get("options", []))
        correct_id = _resolve_correct_id(q, options)
        questions.append({
            "question": q.get("question", ""),
            "options": options,
            "correct_option_id": correct_id,
            "explanation": q.get("explanation", ""),
        })
    return {
        "topic": raw_quiz.get("topic", "General"),
        "questions": questions,
    }


def generate_quiz(doc_id: str, topic: str | None = None, n: int = DEFAULT_QUIZ_LENGTH) -> dict:
    """
    If topic is provided, retrieves topic-relevant chunks (RAG).
    If topic is None, uses the whole document.
    Always returns a normalized quiz: options as [{"id","text"}], and
    correct_option_id guaranteed to match one of those ids.
    """
    if topic:
        chunks = retrieve_relevant_chunks(doc_id, topic, top_k=8)
    else:
        chunks = get_all_chunks(doc_id)

    if not chunks:
        raise ValueError("No content available to generate a quiz from.")

    content = "\n\n".join(c["text"] for c in chunks)
    prompt = QUIZ_PROMPT_TEMPLATE.format(n=n, content=content)

    raw_quiz = call_llm_json(prompt)
    quiz = _normalize_quiz(raw_quiz)
    logger.info(f"Generated {n}-question quiz for doc '{doc_id}' (topic={topic}).")
    return quiz