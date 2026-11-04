import clickhouse_connect
from fastapi import FastAPI, Query

app = FastAPI()

client = clickhouse_connect.get_client(
            host="ch-server",
            port=8123,
            username="default",
            password="",
            database='default'
        )


def ensure_stats_table():
    client.command("""
        CREATE TABLE IF NOT EXISTS default.stats (
            name_img LowCardinality(String),
            bucket_name LowCardinality(String),
            created_at DateTime DEFAULT now()
        ) ENGINE = MergeTree
        ORDER BY (bucket_name, name_img, created_at)
    """)


@app.on_event("startup")
def initialize_stats_table():
    ensure_stats_table()

@app.get("/get_stats_img")
def get_data(key: str):
    query = """
            SELECT countIf(created_at >= today()) AS day,
                countIf(created_at >= today() - INTERVAL 7 DAY) AS week,
                countIf(created_at >= today() - INTERVAL 1 MONTH) AS month,
                count() AS year
            FROM default.stats
            WHERE (created_at >= today() - INTERVAL 1 YEAR)
            AND (name_img = {name:String})
            """

    response = client.query(query, parameters={'name': key})
    row = response.result_rows[0]
    return {
        "watch_day": row[0],
        "watch_week": row[1],
        "watch_month": row[2],
        "watch_year": row[3],
    }
@app.get("/get_all_stats_img")
def get_data(bucket_name: str):
    query = """
                SELECT countIf(created_at >= today()) AS day,
                    countIf(created_at >= today() - INTERVAL 7 DAY) AS week,
                    countIf(created_at >= today() - INTERVAL 1 MONTH) AS month,
                    count() AS year
                FROM default.stats
                WHERE (created_at >= today() - INTERVAL 1 YEAR)
                AND (bucket_name = {bucket:String})
                """
    response = client.query(query, parameters={'bucket': bucket_name})
    row = response.result_rows[0]
    return {
        "watch_day": row[0],
        "watch_week": row[1],
        "watch_month": row[2],
        "watch_year": row[3],
    }
@app.get("/count_img")
def get_data(bucket_name: str = Query(...),
             key: str = Query(...)):
    query = """
                SELECT count(*) FROM default.stats
                WHERE (name_img = {key:String})
                AND (bucket_name = {bucket:String})
                """
    response = client.query(query, parameters={
        'bucket': bucket_name,
        'key': key

                                               })
    row = response.result_rows[0]
    return {
        "count": row[0],
    }


@app.get("/graphic_day")
def get_data(
        bucket_name: str = Query(...),
        key: str = Query(default=None)
):
    key_filter = "AND name_img = {key:String}" if key else ""
    query = f"""
            SELECT h.hour AS hour,
        countIf(s.created_at > toDateTime(0)) AS count
            FROM
                (
                SELECT number AS hour
                FROM numbers(24)
                ) AS h
                LEFT JOIN
                (
                SELECT
                toHour(created_at) AS hour, created_at
                FROM default.stats
                WHERE created_at >= today() AND created_at < today() + INTERVAL 1 DAY
                AND bucket_name = {{bucket:String}}
                {key_filter}
                ) AS s \
            ON h.hour = s.hour
            GROUP BY h.hour
            ORDER BY h.hour ASC; \
            """
    parameters = {
        'bucket': bucket_name,
    }
    if key:
        parameters['key'] = key
    response = client.query(
        query,
        parameters=parameters
    )


    return {
        "hours": [row[0] for row in response.result_rows],
        "counts": [row[1] for row in response.result_rows]
    }
@app.get("/graphic_week")
def get_data(
        bucket_name: str = Query(...),
        key: str = Query(default=None)
):
    key_filter = "AND name_img = {key:String}" if key else ""
    query = f"""
                 SELECT d.date AS day,
        countIf(s.created_at > toDateTime(0)) AS count
                 FROM
                     (
                     SELECT today() - INTERVAL number DAY AS date
                     FROM numbers(7)
                     ) AS d
                     LEFT JOIN
                     (
                     SELECT
                     toDate(created_at) AS date, created_at
                     FROM default.stats
                     WHERE created_at >= today() - INTERVAL 6 DAY AND created_at < today() + INTERVAL 1 DAY
                     AND bucket_name = {{bucket:String}}
                     {key_filter}
                     ) AS s \
                 ON d.date = s.date
                 GROUP BY d.date
                 ORDER BY d.date ASC; \
                 """
    parameters = {
        'bucket': bucket_name,
    }
    if key:
        parameters['key'] = key
    response = client.query(
        query,
        parameters=parameters
    )


    return {
        "hours": [row[0] for row in response.result_rows],
        "counts": [row[1] for row in response.result_rows]
    }
@app.get("/graphic_month")
def get_data(
        bucket_name: str = Query(...),
        key: str = Query(default=None)
):
    key_filter = "AND name_img = {key:String}" if key else ""
    query = f"""
            SELECT formatDateTime(d.date, '%d.%m') AS day, 
        countIf(s.created_at > toDateTime(0)) AS count
            FROM
                (
                SELECT today() - INTERVAL number DAY AS date
                FROM numbers(30)
                ) AS d
                LEFT JOIN
                (
                SELECT toDate(created_at) AS date, created_at
                FROM default.stats
                WHERE created_at >= today() - INTERVAL 29 DAY
                AND created_at < today() + INTERVAL 1 DAY
                AND bucket_name = {{bucket:String}}
                {key_filter}
                ) AS s
            ON d.date = s.date
            GROUP BY d.date
            ORDER BY d.date ASC; \
            """

    parameters = {
        'bucket': bucket_name,
    }
    if key:
        parameters['key'] = key
    response = client.query(
        query,
        parameters=parameters
    )


    return {
        "hours": [row[0] for row in response.result_rows],
        "counts": [row[1] for row in response.result_rows]
    }
@app.get("/graphic_year")
def get_data(
        bucket_name: str = Query(...),
        key: str = Query(default=None)
):
    key_filter = "AND name_img = {key:String}" if key else ""
    query = f"""
                 SELECT formatDateTime(m.month_start, '%d-%m') AS month,
        countIf(s.created_at > toDateTime(0)) AS count
                 FROM
                     (
                     SELECT toStartOfMonth(today()) - INTERVAL number MONTH AS month_start
                     FROM numbers(12)
                     ) AS m
                     LEFT JOIN
                     (
                     SELECT
                     toStartOfMonth(created_at) AS month_start, created_at
                     FROM default.stats
                     WHERE created_at >= toStartOfMonth(today()) - INTERVAL 11 MONTH
                     AND bucket_name = {{bucket:String}}
                     {key_filter}
                     ) AS s \
                 ON m.month_start = s.month_start
                 GROUP BY m.month_start
                 ORDER BY m.month_start ASC; \
                 """

    parameters = {
        'bucket': bucket_name,
    }
    if key:
        parameters['key'] = key
    response = client.query(
        query,
        parameters=parameters
    )


    return {
        "hours": [row[0] for row in response.result_rows],
        "counts": [row[1] for row in response.result_rows]
    }
