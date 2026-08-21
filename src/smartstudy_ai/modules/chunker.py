
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import CHUNK_SIZE, CHUNK_OVERLAP
from utils.logger import get_logger

logger = get_logger(__name__)

_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=["\n\n", "\n", ". ", " ", ""],
)


def chunk_pages(pages: list[dict]) -> list[dict]:
    """
    Input: [{"page": 1, "text": "..."}, ...]
    Output: [{"chunk_id": "p1_c0", "page": 1, "text": "..."}, ...]
    """
    chunks = []
    for page_data in pages:
        page_num = page_data["page"]
        text_chunks = _splitter.split_text(page_data["text"])
        for i, chunk_text in enumerate(text_chunks):
            chunks.append({
                "chunk_id": f"p{page_num}_c{i}",
                "page": page_num,
                "text": chunk_text,
            })

    logger.info(f"Created {len(chunks)} chunks from {len(pages)} pages.")
    return chunks