CREATE TABLE IF NOT EXISTS stats (
    name_img LowCardinality(String),
    bucket_name LowCardinality(String),
    created_at DateTime DEFAULT now()
)
ENGINE = MergeTree()