from fastapi import APIRouter, UploadFile, File

from app.services.pdf_service import PDFService
from app.services.llm_metadata_service import LLMMetadataService
from app.services.chunk_service import ChunkService

router = APIRouter(prefix="/upload", tags=["Upload"])

@router.post("/")
async def upload_pdf(file: UploadFile = File(...)):
    pdf_bytes = await file.read()

    extracted_text = PDFService.extract_text(pdf_bytes)

    metadata = LLMMetadataService.extract_metadata(extracted_text)

    chunks = ChunkService.chunk_text(extracted_text)

    return {
    "filename": file.filename,
    "metadata": metadata,
    "characters": len(extracted_text),
    "chunk_count": len(chunks),

    # Full chunks for saving to ChromaDB
    "chunks": chunks,

    # Small preview for checking in the UI
    "chunks_preview": chunks[:3],

    "text_preview": extracted_text[:1000]
    }
