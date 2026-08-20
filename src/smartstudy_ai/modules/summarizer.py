"""
Generates a document-level OR topic-specific summary.
- No topic: summarizes every chunk in the document (whole-document view).
- Topic given: retrieves only the most relevant chunks for that topic (RAG)
  and summarizes just those, so the summary stays focused.
"""
from modules.vector_store import get_all_chunks, retrieve_relevant_chunks
from modules.llm_client import call_llm
from utils.logger import get_logger

logger = get_logger(__name__)

WHOLE_DOC_PROMPT_TEMPLATE = """You are an academic assistant helping a student revise.
Summarize the following document content into clear, well-organized study notes.
Use headings and bullet points. Keep it concise but cover every major topic.

DOCUMENT CONTENT:
{content}

Return only the summary, no preamble.
"""

TOPIC_PROMPT_TEMPLATE = """You are an academic assistant helping a student revise.
Summarize ONLY what the content below says about the topic: "{topic}".
Use headings and bullet points. If the content only partially covers this topic,
summarize what is available and note that briefly at the end.

CONTENT:
{content}

Return only the summary, no preamble.
"""


def summarize_document(doc_id: str, topic: str | None = None) -> str:
    if topic:
        chunks = retrieve_relevant_chunks(doc_id, topic, top_k=8)
    else:
        chunks = get_all_chunks(doc_id)

    if not chunks:
        return "No content found for this document." if not topic else \
               f"No content related to '{topic}' was found in this document."

    combined_text = "\n\n".join(c["text"] for c in chunks)

    if topic:
        prompt = TOPIC_PROMPT_TEMPLATE.format(topic=topic, content=combined_text)
    else:
        prompt = WHOLE_DOC_PROMPT_TEMPLATE.format(content=combined_text)

    summary = call_llm(prompt)
    logger.info(f"Generated summary for document '{doc_id}' (topic={topic}).")
    return summary