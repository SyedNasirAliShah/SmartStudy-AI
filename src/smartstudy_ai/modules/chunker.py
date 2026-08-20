
from config import CHUNK_SIZE, CHUNK_OVERLAP
from utils.logger import get_logger

logger = get_logger(__name__)


def chunk_pages(pages: list[dict]) -> list[dict]:
    """
    Input: [{"page": 1, "text": "..."}, ...]
    Output: [{"chunk_id": "p1_c0", "page": 1, "text": "..."}, ...]
    """
    chunks = []
    for page_data in pages:
        page_num = page_data["page"]
        text = page_data["text"]
        start = 0
        chunk_index = 0
        while start < len(text):
            end = start + CHUNK_SIZE
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append({
                    "chunk_id": f"p{page_num}_c{chunk_index}",
                    "page": page_num,
                    "text": chunk_text,
                })
                chunk_index += 1
            start += CHUNK_SIZE - CHUNK_OVERLAP

    logger.info(f"Created {len(chunks)} chunks from {len(pages)} pages.")
    return chunks
