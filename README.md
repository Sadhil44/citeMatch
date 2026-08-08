# CiteMatch

Find research papers that support, refute, or qualify a claim — with exact evidence and validated citations.

## Status: Baseline retrieval — no embeddings yet

This is Session 1 of the build (see `CiteMatch_PRD_RAG_Learning_Plan.pdf`): a claim goes in, an OpenAlex candidate
search runs, results are normalized into a stable internal `Paper` schema, deduplicated, and returned as
deterministic ranked JSON using OpenAlex's own relevance score. No embeddings, no vector search, no LLM calls
yet — this is the baseline every later retrieval stage (sparse, dense, hybrid, reranked) has to beat.

## Running it

```
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Then `POST` to `http://127.0.0.1:8000/v1/search`:

```json
{"claim": "Urban tree canopy reduces land-surface temperature.", "top_k": 10}
```

Interactive docs at `http://127.0.0.1:8000/docs`.

## Tests

```
.\.venv\Scripts\python.exe -m pytest -v
```

## What exists so far

- `app/schemas/` — `ClaimRequest`, `Paper`, `PaperCandidate`, `SearchResponse`
- `app/clients/openalex.py` — OpenAlex API client + normalization (raw JSON → `Paper`)
- `app/retrieval/dedupe.py` — DOI/title-fallback deduplication
- `app/api/search.py` — `POST /v1/search`
- `evaluation/cases.jsonl` — 10 representative benchmark claims
