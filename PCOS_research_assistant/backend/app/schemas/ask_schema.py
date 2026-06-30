# app/schemas/ask_schema.py

from typing import Literal, Optional

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str

    # "paper" means search only one paper.
    # "database" means search across all saved papers.
    scope: Literal["paper", "database"] = "database"

    # Required only when scope = "paper"
    paper_id: Optional[str] = None

    n_results: int = Field(default=4, ge=1, le=20)
    min_similarity_score: Optional[float] = Field(default=0.70, ge=0.0, le=1.0)