
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

from config import VECTOR_DB_DIR, TOP_K_CHUNKS, EMBEDDING_MODEL_NAME
from utils.logger import get_logger

logger = get_logger(__name__)

_embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
_stores: dict[str, Chroma] = {}


def _get_store(doc_id: str) -> Chroma:
    """Each uploaded document gets its own Chroma collection."""
    if doc_id not in _stores:
        _stores[doc_id] = Chroma(
            collection_name=doc_id,
            embedding_function=_embeddings,
            persist_directory=VECTOR_DB_DIR,
        )
    return _stores[doc_id]


def index_chunks(doc_id: str, chunks: list[dict]) -> None:
    """
    Embeds and stores chunks for a document.
    chunks: [{"chunk_id": str, "page": int, "text": str}, ...]
    """
    store = _get_store(doc_id)
    documents = [
        Document(page_content=c["text"], metadata={"page": c["page"]})
        for c in chunks
    ]
    ids = [c["chunk_id"] for c in chunks]
    store.add_documents(documents=documents, ids=ids)
    logger.info(f"Indexed {len(chunks)} chunks into collection '{doc_id}'.")


def retrieve_relevant_chunks(doc_id: str, query: str, top_k: int = TOP_K_CHUNKS) -> list[dict]:
    """Returns top-k most relevant chunks for a query, for use as RAG context."""
    store = _get_store(doc_id)
    results = store.similarity_search(query, k=top_k)
    return [{"text": doc.page_content, "page": doc.metadata.get("page")} for doc in results]


def get_all_chunks(doc_id: str) -> list[dict]:
    """Returns every chunk for a document (used for whole-document summaries/quizzes)."""
    store = _get_store(doc_id)
    raw = store.get()
    return [
        {"text": text, "page": meta.get("page")}
        for text, meta in zip(raw["documents"], raw["metadatas"])
    ]