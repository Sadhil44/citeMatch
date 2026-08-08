from pydantic import BaseModel


class Paper(BaseModel):
    paper_id: str
    title: str
    abstract: str | None = None
    authors: list[str] = []
    year: int | None = None
    venue: str | None = None
    doi: str | None = None
    external_ids: dict[str, str] = {}
    source_provenance: str
