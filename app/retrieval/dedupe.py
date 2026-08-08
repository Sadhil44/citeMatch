import re

from app.schemas.candidate import PaperCandidate

_NON_ALPHANUMERIC = re.compile(r"[^a-z0-9]+")


def _normalize_title(title: str) -> str:
    return _NON_ALPHANUMERIC.sub(" ", title.lower()).strip()


def dedupe_candidates(candidates: list[PaperCandidate]) -> list[PaperCandidate]:
    """Collapse duplicate candidates. paper_id already merges same-DOI records;
    this additionally catches same-title records that lack a DOI."""
    seen_ids: set[str] = set()
    seen_titles: set[str] = set()
    deduped: list[PaperCandidate] = []

    for candidate in candidates:
        normalized_title = _normalize_title(candidate.paper.title)
        if candidate.paper.paper_id in seen_ids or normalized_title in seen_titles:
            continue
        seen_ids.add(candidate.paper.paper_id)
        seen_titles.add(normalized_title)
        deduped.append(candidate)

    return deduped
