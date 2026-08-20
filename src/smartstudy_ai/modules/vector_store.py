import chromadb
from config import VECTOR_DB_DIR, TOP_K_CHUNKS
from modules.embedder import embed_texts, embed_query
from utils.logger import get_logger

logger = get_logger(__name__)

_client = chromadb.PersistentClient(path=VECTOR_DB_DIR)


def get_or_create_collection(doc_id: str):
    return _client.get_or_create_collection(name=doc_id)


def index_chunks(doc_id: str, chunks: list[dict]) -> None:
    collection = get_or_create_collection(doc_id)
    texts = [c["text"] for c in chunks]
    embeddings = embed_texts(texts)

    collection.add(
        ids=[c["chunk_id"] for c in chunks],
        embeddings=embeddings,
        documents=texts,
        metadatas=[{"page": c["page"]} for c in chunks],
    )
    logger.info(f"Indexed {len(chunks)} chunks into collection '{doc_id}'.")


def retrieve_relevant_chunks(doc_id: str, query: str, top_k: int = TOP_K_CHUNKS) -> list[dict]:
    collection = get_or_create_collection(doc_id)
    query_embedding = embed_query(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
    )

    chunks = []
    for text, meta in zip(results["documents"][0], results["metadatas"][0]):
        chunks.append({"text": text, "page": meta.get("page")})
    return chunks


def get_all_chunks(doc_id: str) -> list[dict]:
    collection = get_or_create_collection(doc_id)
    results = collection.get()
    chunks = []
    for text, meta in zip(results["documents"], results["metadatas"]):
        chunks.append({"text": text, "page": meta.get("page")})
    return chunks
