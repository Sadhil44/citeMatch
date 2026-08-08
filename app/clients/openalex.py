import httpx

from app.schemas.paper import Paper

OPENALEX_BASE_URL = "https://api.openalex.org/works"
REQUEST_TIMEOUT_SECONDS = 10.0


class OpenAlexError(Exception):
    pass


async def search_works(
    query: str,
    per_page: int = 10,
    year_min: int | None = None,
    open_access: bool | None = None,
) -> list[dict]:
    """Query OpenAlex /works and return the raw result records (unnormalized)."""
    filters = []
    if year_min is not None:
        filters.append(f"from_publication_date:{year_min}-01-01")
    if open_access is not None:
        filters.append(f"is_oa:{str(open_access).lower()}")

    params = {"search": query, "per_page": per_page}
    if filters:
        params["filter"] = ",".join(filters)

    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
            response = await client.get(OPENALEX_BASE_URL, params=params)
            response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise OpenAlexError(f"OpenAlex request timed out: {exc}") from exc
    except httpx.HTTPStatusError as exc:
        raise OpenAlexError(
            f"OpenAlex returned {exc.response.status_code}: {exc.response.text[:200]}"
        ) from exc
    except httpx.RequestError as exc:
        raise OpenAlexError(f"OpenAlex request failed: {exc}") from exc

    return response.json().get("results", [])


def _reconstruct_abstract(inverted_index: dict[str, list[int]] | None) -> str | None:
    """OpenAlex stores abstracts as {word: [positions]} instead of plain text."""
    if not inverted_index:
        return None
    positions: dict[int, str] = {}
    for word, word_positions in inverted_index.items():
        for pos in word_positions:
            positions[pos] = word
    ordered_words = [positions[i] for i in sorted(positions)]
    return " ".join(ordered_words)


def _clean_doi(raw_doi: str | None) -> str | None:
    if not raw_doi:
        return None
    return raw_doi.removeprefix("https://doi.org/")


def normalize_openalex_work(raw: dict) -> Paper:
    openalex_id = raw["id"].removeprefix("https://openalex.org/")
    doi = _clean_doi(raw.get("doi"))

    external_ids = {"openalex": openalex_id}
    if doi:
        external_ids["doi"] = doi

    venue = None
    primary_location = raw.get("primary_location") or {}
    source = primary_location.get("source") or {}
    venue = source.get("display_name")

    authors = [
        authorship["author"]["display_name"]
        for authorship in raw.get("authorships", [])
        if authorship.get("author", {}).get("display_name")
    ]

    return Paper(
        paper_id=doi if doi else f"openalex:{openalex_id}",
        title=raw.get("title") or raw.get("display_name") or "",
        abstract=_reconstruct_abstract(raw.get("abstract_inverted_index")),
        authors=authors,
        year=raw.get("publication_year"),
        venue=venue,
        doi=doi,
        external_ids=external_ids,
        source_provenance="openalex",
    )
