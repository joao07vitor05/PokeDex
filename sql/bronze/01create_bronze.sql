-- =====================================================
-- POKEDAX | BRONZE LAYER
-- Criação do schema e tabelas de controle e armazenamento
-- =====================================================

-- 1. Criação do schema
CREATE SCHEMA IF NOT EXISTS bronze;


-- 2. Controle das execuções de extração
CREATE TABLE IF NOT EXISTS bronze.ingestion_runs (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    source VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL
        CHECK (status IN ('running', 'success', 'partial', 'failed')),

    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at TIMESTAMPTZ,

    total_requests INTEGER NOT NULL DEFAULT 0,
    successful_requests INTEGER NOT NULL DEFAULT 0,
    failed_requests INTEGER NOT NULL DEFAULT 0,

    error_message TEXT,

    CONSTRAINT chk_ingestion_counts CHECK (
        total_requests >= 0
        AND successful_requests >= 0
        AND failed_requests >= 0
        AND total_requests = successful_requests + failed_requests
    )
);


-- 3. Armazenamento das respostas brutas das APIs
CREATE TABLE IF NOT EXISTS bronze.api_responses (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    ingestion_run_id BIGINT NOT NULL
        REFERENCES bronze.ingestion_runs(id),

    source VARCHAR(100) NOT NULL,
    resource VARCHAR(100) NOT NULL,
    resource_id VARCHAR(255),

    response_kind VARCHAR(20) NOT NULL
        CHECK (response_kind IN ('list', 'detail', 'other')),

    request_url TEXT NOT NULL,
    http_status SMALLINT,

    payload JSONB,
    payload_hash VARCHAR(64),

    fetched_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    error_message TEXT
);


-- 4. Índices para consultas e rastreabilidade
CREATE INDEX IF NOT EXISTS idx_api_responses_run
    ON bronze.api_responses (ingestion_run_id);

CREATE INDEX IF NOT EXISTS idx_api_responses_resource
    ON bronze.api_responses (source, resource, resource_id);

CREATE INDEX IF NOT EXISTS idx_api_responses_fetched_at
    ON bronze.api_responses (fetched_at);

CREATE INDEX IF NOT EXISTS idx_api_responses_payload_hash
    ON bronze.api_responses (payload_hash);
