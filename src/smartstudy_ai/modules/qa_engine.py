"""
Answers user questions about the document using RAG:
retrieve relevant chunks, then ask the LLM grounded in that context.

Supports two modes:
- Strict (default): answers ONLY from the document, refuses if not found.
- General Knowledge Fallback: if the document doesn't have the answer,
  the LLM may answer from its own training knowledge, but MUST clearly
  label that answer as such.
"""
from modules.vector_store import retrieve_relevant_chunks
from modules.llm_client import call_llm
from utils.logger import get_logger

logger = get_logger(__name__)

FALLBACK_LABEL = "Answered using general knowledge (not found in document)."

STRICT_PROMPT_TEMPLATE = """You are answering a student's question using ONLY the context below.
If the answer isn't in the context, say so honestly rather than guessing.

CONTEXT:
{context}

QUESTION: {question}

Answer clearly and concisely, and mention which page(s) support your answer if relevant.
"""

FALLBACK_PROMPT_TEMPLATE = """You are answering a student's question about their document.

First, try to answer using ONLY the context below, citing the page(s) that support it.
If the context does NOT contain the answer, you may answer using your own general
knowledge instead -- but in that case, your reply MUST start with exactly this line
on its own, before anything else:
{fallback_label}

CONTEXT:
{context}

QUESTION: {question}
"""


def answer_question(doc_id: str, question: str, allow_general_knowledge: bool = False) -> str:
    chunks = retrieve_relevant_chunks(doc_id, question)
    if not chunks and not allow_general_knowledge:
        return "I couldn't find relevant content in the document to answer that."

    context = "\n\n".join(f"[Page {c['page']}] {c['text']}" for c in chunks) if chunks else "(no relevant content found)"

    if allow_general_knowledge:
        prompt = FALLBACK_PROMPT_TEMPLATE.format(
            fallback_label=FALLBACK_LABEL, context=context, question=question
        )
    else:
        prompt = STRICT_PROMPT_TEMPLATE.format(context=context, question=question)

    answer = call_llm(prompt)
    logger.info(f"Answered question for document '{doc_id}' (fallback={allow_general_knowledge}): {question[:50]}...")
    return answer