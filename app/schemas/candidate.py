from pydantic import BaseModel

from app.schemas.paper import Paper


class PaperCandidate(BaseModel):
    paper: Paper
    source: str
    baseline_score: float | None = None
    sparse_rank: int | None = None
    dense_rank: int | None = None
    fused_rank: int | None = None
    reranker_score: float | None = None


class SearchResponse(BaseModel):
    claim_id: str
    results: list[PaperCandidate]
