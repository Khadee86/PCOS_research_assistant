# scripts/batch_ingest_papers.py

import json
from pathlib import Path
from typing import Dict, Any, List

import requests


API_BASE_URL = "http://127.0.0.1:8000"

# Folder containing your 35 PCOS PDFs
PDF_FOLDER = Path("../data/papers")

# Set to True if you want to replace papers already saved in ChromaDB.
# Keep False for the first normal batch import.
FORCE_UPDATE = False

# Where to save the batch summary report
SUMMARY_OUTPUT_PATH = Path("data/batch_ingest_summary.json")


def upload_pdf(pdf_path: Path) -> Dict[str, Any]:
    """
    Sends one PDF to the existing /upload endpoint.
    This returns metadata, extracted text information, and chunks.
    """

    with pdf_path.open("rb") as file:
        response = requests.post(
            f"{API_BASE_URL}/upload",
            files={
                "file": (
                    pdf_path.name,
                    file,
                    "application/pdf"
                )
            },
            timeout=300
        )

    response.raise_for_status()
    return response.json()


def save_paper(upload_result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sends the uploaded paper result to /save-paper.
    This saves the chunks and metadata into ChromaDB.
    """

    payload = {
        "filename": upload_result["filename"],
        "metadata": upload_result["metadata"],
        "chunks": upload_result["chunks"],
        "force_update": FORCE_UPDATE
    }

    response = requests.post(
        f"{API_BASE_URL}/save-paper",
        json=payload,
        timeout=300
    )

    response.raise_for_status()
    return response.json()


def ingest_one_pdf(pdf_path: Path) -> Dict[str, Any]:
    """
    Uploads and saves one PDF.
    Returns a clean summary for that PDF.
    """

    print(f"\nProcessing: {pdf_path.name}")

    try:
        upload_result = upload_pdf(pdf_path)

        print(
            f"Uploaded: {pdf_path.name} | "
            f"chunks: {upload_result.get('chunk_count')}"
        )

        save_result = save_paper(upload_result)

        print(
            f"Save status: {save_result.get('status')} | "
            f"paper_id: {save_result.get('paper_id')} | "
            f"chunks_saved: {save_result.get('chunks_saved')}"
        )

        return {
            "filename": pdf_path.name,
            "status": save_result.get("status"),
            "paper_id": save_result.get("paper_id"),
            "title": save_result.get("title"),
            "chunks_from_upload": upload_result.get("chunk_count"),
            "chunks_saved": save_result.get("chunks_saved"),
            "collection_count": save_result.get("collection_count"),
            "message": save_result.get("message")
        }

    except Exception as error:
        print(f"Failed: {pdf_path.name}")
        print(f"Error: {error}")

        return {
            "filename": pdf_path.name,
            "status": "failed",
            "error": str(error)
        }


def main() -> None:
    if not PDF_FOLDER.exists():
        raise FileNotFoundError(
            f"PDF folder not found: {PDF_FOLDER.resolve()}"
        )

    pdf_files = sorted(PDF_FOLDER.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in: {PDF_FOLDER.resolve()}"
        )

    print(f"Found {len(pdf_files)} PDF files.")
    print(f"Force update: {FORCE_UPDATE}")

    results: List[Dict[str, Any]] = []

    for pdf_path in pdf_files:
        result = ingest_one_pdf(pdf_path)
        results.append(result)

    saved = [item for item in results if item.get("status") == "saved"]
    skipped = [item for item in results if item.get("status") == "already_exists"]
    failed = [item for item in results if item.get("status") == "failed"]

    summary = {
        "total_files": len(pdf_files),
        "saved_count": len(saved),
        "already_exists_count": len(skipped),
        "failed_count": len(failed),
        "results": results
    }

    SUMMARY_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with SUMMARY_OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2, ensure_ascii=False)

    print("\nBatch ingestion complete.")
    print(f"Total files: {summary['total_files']}")
    print(f"Saved: {summary['saved_count']}")
    print(f"Already exists: {summary['already_exists_count']}")
    print(f"Failed: {summary['failed_count']}")
    print(f"Summary saved to: {SUMMARY_OUTPUT_PATH.resolve()}")


if __name__ == "__main__":
    main()