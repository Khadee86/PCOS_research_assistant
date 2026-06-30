# app/services/llm_answer_service.py

import os
import re
from typing import Any, Dict, List

import requests

from app.services.vector_store_service import search_similar_chunks


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")

# Change this if your Ollama model has a different name.
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")


INSUFFICIENT_EVIDENCE_MESSAGE = (
    "The uploaded papers do not contain enough evidence to answer this question reliably."
)


STOPWORDS = {
    "what", "does", "do", "did", "the", "a", "an", "this", "that", "these",
    "those", "paper", "papers", "article", "study", "say", "says", "about",
    "for", "with", "and", "or", "of", "in", "on", "to", "from", "by",
    "is", "are", "was", "were", "be", "been", "being", "as", "at",
    "main", "discussed", "discuss", "explain", "explains", "pcos"
}


def _normalise_token(token: str) -> str:
    token = token.lower().strip()

    # Very small/simple stemming for demo purposes
    for suffix in ["ing", "ed", "es", "s"]:
        if len(token) > 5 and token.endswith(suffix):
            token = token[: -len(suffix)]
            break

    return token


def _extract_content_tokens(text: str) -> List[str]:
    tokens = re.findall(r"[a-zA-Z0-9\-]+", text.lower())

    cleaned = []

    for token in tokens:
        token = _normalise_token(token)

        if len(token) < 3:
            continue

        if token in STOPWORDS:
            continue

        cleaned.append(token)

    return list(set(cleaned))


def _keyword_overlap_score(question: str, chunk_text: str) -> int:
    question_tokens = set(_extract_content_tokens(question))
    chunk_tokens = set(_extract_content_tokens(chunk_text))

    if not question_tokens:
        return 0

    return len(question_tokens.intersection(chunk_tokens))


def _is_match_relevant(
    question: str,
    match: Dict[str, Any],
    min_similarity_score: float
) -> bool:
    similarity_score = match.get("similarity_score") or 0
    text = match.get("text") or ""

    if similarity_score < min_similarity_score:
        return False

    question_tokens = _extract_content_tokens(question)
    overlap = _keyword_overlap_score(question, text)

    # If the question has meaningful terms, require at least one overlap.
    # This avoids answering unrelated questions just because PCOS appears everywhere.
    if len(question_tokens) >= 2:
        return overlap >= 1

    # For very short questions, semantic similarity alone may be enough.
    return True


def _filter_relevant_matches(
    question: str,
    matches: List[Dict[str, Any]],
    min_similarity_score: float
) -> List[Dict[str, Any]]:
    relevant_matches = []

    for match in matches:
        if _is_match_relevant(
            question=question,
            match=match,
            min_similarity_score=min_similarity_score
        ):
            relevant_matches.append(match)

    return relevant_matches


def _build_context(matches: List[Dict[str, Any]]) -> str:
    context_blocks = []

    for index, match in enumerate(matches, start=1):
        metadata = match.get("metadata", {})
        text = match.get("text", "")

        title = metadata.get("title", "Unknown title")
        year = metadata.get("year", "Unknown year")
        doi = metadata.get("doi", "")
        chunk_id = metadata.get("chunk_id", "")

        block = f"""
SOURCE {index}
Title: {title}
Year: {year}
DOI: {doi}
Chunk ID: {chunk_id}

Excerpt:
{text}
""".strip()

        context_blocks.append(block)

    return "\n\n---\n\n".join(context_blocks)


def _build_prompt(question: str, context: str) -> str:
    return f"""
You are a PCOS research assistant.

You have already been given relevant excerpts from uploaded PCOS research papers.

Answer the user's question using ONLY the excerpts below.

Rules:
- Use only the retrieved excerpts.
- Do not use outside knowledge.
- Do not add facts that are not present in the excerpts.
- Give a clear, concise answer.
- Mention the chunk IDs that support the answer.
- If the excerpts mention uncertainty or need for further research, include that.
- Do not refuse to answer if the excerpts directly discuss the user's topic.
- Do not invent citations, numbers, mechanisms, or treatments that are not in the excerpts.

Retrieved excerpts:
{context}

User question:
{question}

Evidence-based answer:
""".strip()


def _call_ollama(prompt: str) -> str:
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1
                }
            },
            timeout=120
        )

        response.raise_for_status()

        data = response.json()
        answer = data.get("response", "").strip()

        if not answer:
            return INSUFFICIENT_EVIDENCE_MESSAGE

        return answer

    except requests.exceptions.ConnectionError:
        return (
            "LLM service is not available. Make sure Ollama is running locally "
            "with `ollama serve`."
        )

    except requests.exceptions.Timeout:
        return "The LLM request timed out. Try reducing n_results or using a smaller model."

    except Exception as error:
        return f"LLM error: {str(error)}"


def _format_sources(matches: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    sources = []

    for match in matches:
        metadata = match.get("metadata", {})

        sources.append({
            "title": metadata.get("title"),
            "year": metadata.get("year"),
            "journal": metadata.get("journal"),
            "doi": metadata.get("doi"),
            "filename": metadata.get("filename"),
            "paper_id": metadata.get("paper_id"),
            "chunk_id": metadata.get("chunk_id"),
            "similarity_score": match.get("similarity_score"),
            "distance": match.get("distance")
        })

    return sources


def answer_question_from_knowledge_base(
    question: str,
    n_results: int = 6,
    min_similarity_score: float = 0.70,
    scope: str = "database",
    paper_id: str | None = None
) -> Dict[str, Any]:
    """
    Main service for the /ask endpoint.

    Modes:
    - scope="database": search across all saved papers.
    - scope="paper": search only one selected paper using paper_id.
    """

    if scope == "paper" and not paper_id:
        return {
            "status": "missing_paper_id",
            "answer": "Please provide a paper_id when asking about a specific paper.",
            "question": question,
            "scope": scope,
            "paper_id": paper_id,
            "sources": []
        }

    where_filter = None

    if scope == "paper":
        where_filter = {"paper_id": paper_id}

    retrieval_result = search_similar_chunks(
        query=question,
        n_results=n_results,
        where=where_filter
    )

    matches = retrieval_result.get("matches", [])

    if not matches:
        return {
            "status": "insufficient_evidence",
            "answer": INSUFFICIENT_EVIDENCE_MESSAGE,
            "question": question,
            "scope": scope,
            "paper_id": paper_id,
            "sources": [],
            "retrieved_matches": 0
        }

    relevant_matches = _filter_relevant_matches(
        question=question,
        matches=matches,
        min_similarity_score=min_similarity_score
    )

    if len(relevant_matches) == 0:
        return {
            "status": "insufficient_evidence",
            "answer": INSUFFICIENT_EVIDENCE_MESSAGE,
            "question": question,
            "scope": scope,
            "paper_id": paper_id,
            "sources": [],
            "retrieved_matches": len(matches),
            "relevant_matches": 0,
            "top_similarity_score": matches[0].get("similarity_score")
        }

    evidence_matches = relevant_matches[:4]

    context = _build_context(evidence_matches)
    prompt = _build_prompt(question=question, context=context)

    answer = _call_ollama(prompt)

    if INSUFFICIENT_EVIDENCE_MESSAGE.lower() in answer.lower():
        return {
            "status": "llm_refused_despite_evidence",
            "answer": answer,
            "question": question,
            "scope": scope,
            "paper_id": paper_id,
            "sources": _format_sources(evidence_matches),
            "retrieved_matches": len(matches),
            "relevant_matches": len(relevant_matches),
            "note": (
                "Relevant evidence was retrieved, but the LLM still returned an "
                "insufficient-evidence response. This is likely a prompt/model issue, "
                "not a retrieval issue."
            )
        }

    if answer.startswith("LLM service is not available") or answer.startswith("LLM error"):
        return {
            "status": "llm_error",
            "answer": answer,
            "question": question,
            "scope": scope,
            "paper_id": paper_id,
            "sources": _format_sources(evidence_matches),
            "retrieved_matches": len(matches),
            "relevant_matches": len(relevant_matches)
        }

    return {
        "status": "answered",
        "answer": answer,
        "question": question,
        "scope": scope,
        "paper_id": paper_id,
        "sources": _format_sources(evidence_matches),
        "retrieved_matches": len(matches),
        "relevant_matches": len(relevant_matches)
    }