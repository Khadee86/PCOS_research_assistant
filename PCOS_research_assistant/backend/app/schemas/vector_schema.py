# app/schemas/vector_schema.py

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class SavePaperRequest(BaseModel):
    filename: str
    metadata: Dict[str, Any]
    chunks: List[Dict[str, Any]]
    force_update: bool = False


class SearchRequest(BaseModel):
    query: str
    n_results: int = Field(default=5, ge=1, le=20)
    where: Optional[Dict[str, Any]] = None