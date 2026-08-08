from fastapi.testclient import TestClient

from app.clients.openalex import OpenAlexError
from app.main import app
from app.retrieval.dedupe import dedupe_candidates
from app.schemas.candidate import PaperCandidate, SearchResponse
from app.schemas.paper import Paper

client = TestClient(app)

VALID_CLAIM = "Urban tree canopy reduces land-surface temperature significantly."


def _raw_openalex_result(openalex_id: str, title: str, doi: str) -> dict:
    return {
        "id": f"https://openalex.org/{openalex_id}",
        "doi": f"https://doi.org/{doi}",
        "title": title,
        "display_name": title,
        "publication_year": 2020,
        "primary_location": {"source": {"display_name": "Test Journal"}},
        "authorships": [{"author": {"display_name": "Jane Doe"}}],
        "abstract_inverted_index": {"This": [0], "is": [1], "a": [2], "test": [3]},
        "relevance_score": 10.0,
    }


def test_empty_claim_returns_422():
    response = client.post("/v1/search", json={"claim": "too short"})
    assert response.status_code == 422


def test_openalex_error_returns_502(monkeypatch):
    async def fake_search_works(*args, **kwargs):
        raise OpenAlexError("boom")

    monkeypatch.setattr("app.api.search.search_works", fake_search_works)

    response = client.post("/v1/search", json={"claim": VALID_CLAIM})
    assert response.status_code == 502


def test_valid_response_schema(monkeypatch):
    async def fake_search_works(*args, **kwargs):
        return [_raw_openalex_result("W1", "Paper One", doi="10.1/one")]

    monkeypatch.setattr("app.api.search.search_works", fake_search_works)

    response = client.post("/v1/search", json={"claim": VALID_CLAIM})
    assert response.status_code == 200
    SearchResponse.model_validate(response.json())


def test_dedupe_removes_duplicate_papers():
    paper = Paper(paper_id="10.1/one", title="Paper One", source_provenance="openalex")
    duplicate = paper.model_copy()
    candidates = [
        PaperCandidate(paper=paper, source="openalex", baseline_score=5.0),
        PaperCandidate(paper=duplicate, source="openalex", baseline_score=3.0),
    ]

    deduped = dedupe_candidates(candidates)

    assert len(deduped) == 1
