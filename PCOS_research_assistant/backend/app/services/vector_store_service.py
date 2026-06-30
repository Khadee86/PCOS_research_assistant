# app/services/vector_store_service.py

import hashlib
import re
from typing import Any, Dict, List, Optional

import chromadb
from sentence_transformers import SentenceTransformer


# -----------------------------
# Configuration
# -----------------------------

CHROMA_PATH = "storage/chroma"
COLLECTION_NAME = "pcos_papers"

EMBEDDING_MODEL_NAME = (
    "microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext"
)


# -----------------------------
# ChromaDB setup
# -----------------------------

client = chromadb.PersistentClient(path=CHROMA_PATH)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)


# -----------------------------
# Embedding model setup
# -----------------------------

embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)


# -----------------------------
# Helper functions
# -----------------------------

def _safe_text(value: Any) -> str:
    """
    ChromaDB metadata values must be simple types.
    Lists and dictionaries should be converted to strings.
    """
    if value is None:
        return ""

    if isinstance(value, list):
        return ", ".join(str(item) for item in value)

    if isinstance(value, dict):
        return str(value)

    return str(value)


def _normalise_identifier(value: str) -> str:
    """
    Converts DOI/title/filename into a clean stable ID.
    """
    value = value.lower().strip()
    value = re.sub(r"https?://doi.org/", "", value)
    value = re.sub(r"[^a-z0-9]+", "_", value)
    value = value.strip("_")
    return value


def _make_content_hash(chunks: List[Dict[str, Any]]) -> str:
    """
    Creates a fallback ID from the paper content.
    This helps detect duplicate papers when DOI/title is missing.
    """
    combined_text = " ".join(
        str(chunk.get("text", "")) for chunk in chunks
    )

    cleaned_text = re.sub(r"\s+", " ", combined_text).strip().lower()

    if not cleaned_text:
        return hashlib.sha256("empty_paper".encode("utf-8")).hexdigest()[:16]

    return hashlib.sha256(cleaned_text.encode("utf-8")).hexdigest()[:16]


def make_paper_id(
    filename: str,
    metadata: Dict[str, Any],
    chunks: List[Dict[str, Any]]
) -> str:
    """
    Creates a stable paper ID.

    Priority:
    1. DOI
    2. Title
    3. Content hash
    """

    doi = _safe_text(metadata.get("doi")).strip()
    title = _safe_text(metadata.get("title")).strip()

    if doi:
        return _normalise_identifier(doi)[:120]

    if title:
        return _normalise_identifier(title)[:120]

    content_hash = _make_content_hash(chunks)
    filename_part = _normalise_identifier(filename)[:60]

    return f"{filename_part}_{content_hash}"[:120]


def paper_exists(paper_id: str) -> bool:
    """
    Checks whether a paper has already been saved in ChromaDB.
    Since each paper is stored as chunks, we check if any chunk exists
    with the same paper_id.
    """
    existing = collection.get(
        where={"paper_id": paper_id},
        limit=1
    )

    return len(existing.get("ids", [])) > 0


def delete_existing_paper(paper_id: str) -> int:
    """
    Deletes all chunks for a paper.
    Useful if force_update=True.
    """
    existing = collection.get(
        where={"paper_id": paper_id}
    )

    existing_ids = existing.get("ids", [])

    if existing_ids:
        collection.delete(ids=existing_ids)

    return len(existing_ids)


# -----------------------------
# Main functions
# -----------------------------

def save_paper_to_chroma(
    filename: str,
    metadata: Dict[str, Any],
    chunks: List[Dict[str, Any]],
    force_update: bool = False
) -> Dict[str, Any]:
    """
    Saves a paper's chunks into ChromaDB.

    Steps:
    1. Create paper_id
    2. Check for duplicates
    3. Embed chunks
    4. Save chunks + embeddings + metadata
    """

    paper_id = make_paper_id(
        filename=filename,
        metadata=metadata,
        chunks=chunks
    )

    if paper_exists(paper_id) and not force_update:
        return {
            "status": "already_exists",
            "message": "This paper has already been saved to the knowledge base.",
            "paper_id": paper_id,
            "filename": filename,
            "title": metadata.get("title"),
            "chunks_saved": 0,
            "collection_count": collection.count()
        }

    deleted_chunks = 0

    if force_update and paper_exists(paper_id):
        deleted_chunks = delete_existing_paper(paper_id)

    ids = []
    documents = []
    metadatas = []

    for chunk in chunks:
        chunk_id = chunk.get("chunk_id")
        chunk_text = chunk.get("text", "")

        if chunk_id is None:
            continue

        if not chunk_text or not chunk_text.strip():
            continue

        chroma_id = f"{paper_id}_chunk_{chunk_id}"

        chunk_metadata = {
            "paper_id": paper_id,
            "filename": filename,
            "chunk_id": int(chunk_id),
            "start_char": int(chunk.get("start_char", 0)),
            "end_char": int(chunk.get("end_char", 0)),

            "title": _safe_text(metadata.get("title")),
            "authors": _safe_text(metadata.get("authors")),
            "journal": _safe_text(metadata.get("journal")),
            "year": _safe_text(metadata.get("year")),
            "doi": _safe_text(metadata.get("doi")),
            "keywords": _safe_text(metadata.get("keywords")),
            "abstract": _safe_text(metadata.get("abstract")),
        }

        ids.append(chroma_id)
        documents.append(chunk_text)
        metadatas.append(chunk_metadata)

    if not documents:
        return {
            "status": "failed",
            "message": "No valid chunks found to save.",
            "paper_id": paper_id,
            "filename": filename,
            "chunks_saved": 0,
            "collection_count": collection.count()
        }

    embeddings = embedding_model.encode(
        documents,
        normalize_embeddings=True,
        show_progress_bar=True
    ).tolist()

    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return {
        "status": "saved",
        "message": "Paper saved successfully to the knowledge base.",
        "paper_id": paper_id,
        "filename": filename,
        "title": metadata.get("title"),
        "chunks_saved": len(documents),
        "deleted_old_chunks": deleted_chunks,
        "collection_count": collection.count()
    }


def search_similar_chunks(
    query: str,
    n_results: int = 5,
    where: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Searches for chunks that are semantically similar to the user's query.
    """

    query_embedding = embedding_model.encode(
        [query],
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=n_results,
        where=where,
        include=["documents", "metadatas", "distances"]
    )

    matches = []

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for document, metadata, distance in zip(documents, metadatas, distances):
        similarity_score = None

        if distance is not None:
            similarity_score = 1 - distance

        matches.append({
            "text": document,
            "metadata": metadata,
            "distance": distance,
            "similarity_score": similarity_score
        })

    return {
        "query": query,
        "n_results": n_results,
        "matches": matches
    }


def get_collection_stats() -> Dict[str, Any]:
    """
    Returns simple information about the ChromaDB collection.
    """

    return {
        "collection_name": COLLECTION_NAME,
        "collection_count": collection.count(),
        "embedding_model": EMBEDDING_MODEL_NAME,
        "chroma_path": CHROMA_PATH
    }