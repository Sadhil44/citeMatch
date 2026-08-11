CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS papers (
    paper_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    abstract TEXT,
    authors TEXT[] NOT NULL DEFAULT '{}',
    year INTEGER,
    venue TEXT,
    doi TEXT,
    external_ids JSONB NOT NULL DEFAULT '{}',
    source_provenance TEXT NOT NULL,
    embedding VECTOR(384),
    search_vector TSVECTOR GENERATED ALWAYS AS (
        to_tsvector('english', coalesce(title, '') || ' ' || coalesce(abstract, ''))
    ) STORED,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS papers_search_vector_idx ON papers USING GIN (search_vector);
CREATE INDEX IF NOT EXISTS papers_embedding_hnsw_idx ON papers USING hnsw (embedding vector_cosine_ops);
