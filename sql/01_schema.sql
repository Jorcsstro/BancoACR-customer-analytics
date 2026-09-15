CREATE TABLE IF NOT EXISTS pipeline_runs (
    run_id TEXT PRIMARY KEY,
    started_at TEXT NOT NULL,
    completed_at TEXT,
    source TEXT NOT NULL,
    row_count INTEGER,
    selected_k INTEGER,
    silhouette REAL,
    status TEXT NOT NULL
);
