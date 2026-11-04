CREATE TABLE IF NOT EXISTS stats (
    name_img LowCardinality(String),
    bucket_name LowCardinality(String),
    created_at DateTime DEFAULT now()
)
ENGINE = MergeTree
ORDER BY (bucket_name, name_img, created_at)
