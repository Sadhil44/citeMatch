from pydantic import BaseModel, Field


class ClaimFilters(BaseModel):
    year_min: int | None = None
    open_access: bool | None = None


class ClaimRequest(BaseModel):
    claim: str = Field(min_length=20, max_length=1500)
    filters: ClaimFilters | None = None
    top_k: int = Field(default=10, ge=1, le=100)
