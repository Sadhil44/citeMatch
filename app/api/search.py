import uuid

from fastapi import APIRouter, HTTPException

from app.clients.openalex import OpenAlexError, normalize_openalex_work, search_works
from app.retrieval.dedupe import dedupe_candidates
from app.schemas.candidate import PaperCandidate, SearchResponse
from app.schemas.claim import ClaimRequest

router = APIRouter()


@router.post("/v1/search", response_model=SearchResponse)
async def search(request: ClaimRequest) -> SearchResponse:
    year_min = request.filters.year_min if request.filters else None
    open_access = request.filters.open_access if request.filters else None

    try:
        raw_results = await search_works(
            query=request.claim,
            per_page=request.top_k,
            year_min=year_min,
            open_access=open_access,
        )
    except OpenAlexError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    candidates = [
        PaperCandidate(
            paper=normalize_openalex_work(raw),
            source="openalex",
            baseline_score=raw.get("relevance_score"),
        )
        for raw in raw_results
    ]

    deduped = dedupe_candidates(candidates)
    deduped.sort(key=lambda c: c.baseline_score or 0.0, reverse=True)

    return SearchResponse(claim_id=str(uuid.uuid4()), results=deduped)
