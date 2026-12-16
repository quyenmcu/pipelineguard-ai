CREATE TABLE IF NOT EXISTS pipeline_runs (
   -- TODO 1: Define run_id as the primary key.
    run_id VARCHAR(128) PRIMARY KEY,

    -- TODO 2: Add pipeline_name.
    pipeline_name VARCHAR(255) NOT NULL,

    -- TODO 3: Add started_at and finished_at.
    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at TIMESTAMPTZ,

    -- TODO 4: Add status.
    status VARCHAR(32) NOT NULL DEFAULT 'RUNNING'
        CHECK (status IN ('RUNNING', 'SUCCESS', 'FAILED' )),

    -- TODO 5: Add duration_seconds.
    duration_seconds NUMERIC(12, 3)
        CHECK (duration_seconds IS NULL OR duration_seconds >= 0),

    -- TODO 6: Add error_message.
    error_message TEXT
);

CREATE TABLE IF NOT EXISTS quality_metrics (
    -- TODO 7: Define metric_id as a BIGSERIAL
    -- primary key.
    metric_id BIGSERIAL PRIMARY KEY,
    -- TODO 8: Add run_id as a foreign key
    -- referencing pipeline_runs(run_id).
    run_id VARCHAR(128) NOT NULL
        REFERENCES pipeline_runs(run_id) ON DELETE CASCADE,
    -- TODO 9: Add all data quality metrics
    -- from the table design above.
    raw_count BIGINT NOT NULL
        CHECK (raw_count >= 0),

    clean_count BIGINT NOT NULL
        CHECK (clean_count >= 0),

    removed_count BIGINT NOT NULL
        CHECK (removed_count >= 0),

    removal_rate DOUBLE PRECISION NOT NULL
        CHECK (removal_rate BETWEEN 0 AND 1),

    duplicate_count BIGINT NOT NULL
        CHECK (duplicate_count >= 0),

    missing_timestamps BIGINT NOT NULL
        CHECK (missing_timestamps >= 0),

    invalid_duration BIGINT NOT NULL
        CHECK (invalid_duration >= 0),

    invalid_distance BIGINT NOT NULL
        CHECK (invalid_distance >= 0),
    -- TODO 10: Add quality_status.
    quality_status VARCHAR(32) NOT NULL 
        CHECK (quality_status IN ('PASS','FAIL')),
    -- TODO 11: Add created_at with
    -- DEFAULT CURRENT_TIMESTAMP.
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);