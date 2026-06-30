from fastapi import FastAPI
from app.api.upload import router as upload_router
from app.schemas.vector_schema import SavePaperRequest, SearchRequest
from app.services.vector_store_service import (
    save_paper_to_chroma,
    search_similar_chunks,
)
from app.schemas.ask_schema import AskRequest
from app.services.llm_answer_service import answer_question_from_knowledge_base
from typing import Dict, Any
import chromadb
from fastapi.middleware.cors import CORSMiddleware
import json

app = FastAPI(
    title="PCOS Research Assistant API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CHROMA_PATH = "storage/chroma"
COLLECTION_NAME = "pcos_papers"

app.include_router(upload_router)


def get_pcos_collection():
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    return client.get_or_create_collection(name=COLLECTION_NAME)


def format_author_from_metadata(metadata: Dict[str, Any]) -> str:
    authors = (
        metadata.get("authors")
        or metadata.get("author")
        or metadata.get("first_author")
        or metadata.get("authors_list")
    )

    if not authors:
        return "Unknown author"

    if isinstance(authors, list):
        if len(authors) == 0:
            return "Unknown author"
        if len(authors) == 1:
            return str(authors[0])
        return f"{authors[0]} et al."

    authors_text = str(authors).strip()

    if not authors_text:
        return "Unknown author"

    # If authors are saved as a comma-separated string, show the first author only.
    if "," in authors_text:
        first_author = authors_text.split(",")[0].strip()
        return f"{first_author} et al."

    return authors_text


def get_unique_papers_from_collection() -> Dict[str, Dict[str, Any]]:
    collection = get_pcos_collection()

    results = collection.get(include=["metadatas"])

    papers: Dict[str, Dict[str, Any]] = {}

    for metadata in results.get("metadatas", []):
        if not metadata:
            continue

        filename = metadata.get("filename")
        paper_id = metadata.get("paper_id")
        title = metadata.get("title") or filename or "Untitled paper"
        year = metadata.get("year") or "Unknown year"
        author = format_author_from_metadata(metadata)

        unique_key = filename or paper_id or title or "unknown_paper"

        if unique_key not in papers:
            papers[unique_key] = {
                "paper_id": paper_id or unique_key,
                "filename": filename,
                "title": title,
                "author": author,
                "year": year,
            }

    return papers


@app.get("/")
def root():
    return {"message": "API running"}

@app.get("/debug/paper-audit")
def paper_audit():
    collection = get_pcos_collection()
    results = collection.get(include=["metadatas"])

    metadatas = results.get("metadatas", [])

    by_filename: Dict[str, Dict[str, Any]] = {}
    missing_filename_count = 0

    for metadata in metadatas:
        if not metadata:
            continue

        filename = metadata.get("filename")
        paper_id = metadata.get("paper_id")
        title = metadata.get("title") or "Untitled paper"
        year = metadata.get("year") or "Unknown year"

        if not filename:
            missing_filename_count += 1
            filename = f"missing_filename::{paper_id or title}"

        if filename not in by_filename:
            by_filename[filename] = {
                "filename": filename,
                "paper_id": paper_id,
                "title": title,
                "year": year,
                "chunk_count": 0,
            }

        by_filename[filename]["chunk_count"] += 1

    papers = list(by_filename.values())

    papers.sort(
        key=lambda paper: str(paper.get("filename", "")).lower()
    )

    return {
        "total_chunks": collection.count(),
        "unique_filenames": len(by_filename),
        "missing_filename_count": missing_filename_count,
        "papers": papers,
    }

@app.post("/save-paper")
async def save_paper(request: SavePaperRequest):
    result = save_paper_to_chroma(
        filename=request.filename,
        metadata=request.metadata,
        chunks=request.chunks,
        force_update=request.force_update
    )

    return result


@app.post("/search")
async def search_papers(request: SearchRequest):
    result = search_similar_chunks(
        query=request.query,
        n_results=request.n_results,
        where=request.where
    )

    return result


@app.get("/vector-stats")
def vector_stats():
    collection = get_pcos_collection()
    papers = get_unique_papers_from_collection()

    return {
        "collection_name": COLLECTION_NAME,
        "collection_count": collection.count(),
        "paper_count": len(papers),
        "embedding_model": "microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext",
        "chroma_path": CHROMA_PATH,
    }


@app.get("/papers")
def list_papers():
    papers = get_unique_papers_from_collection()

    paper_list = list(papers.values())

    paper_list.sort(
        key=lambda paper: (
            str(paper.get("year", "")),
            str(paper.get("title", "")).lower(),
        ),
        reverse=True,
    )

    return {
        "paper_count": len(paper_list),
        "papers": paper_list,
    }


@app.post("/ask")
async def ask_question(request: AskRequest):
    result = answer_question_from_knowledge_base(
        question=request.question,
        n_results=request.n_results,
        min_similarity_score=request.min_similarity_score,
        scope=request.scope,
        paper_id=request.paper_id
    )

    return result