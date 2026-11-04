import asyncio
from datetime import datetime
import json
import clickhouse_connect
from aiokafka import AIOKafkaConsumer

import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
class Logger():
    def __init__(self):
        self.logger = logging.getLogger('my_app')

l = Logger()

async def input_watch(data: list,client):
    try:
        await client.insert(
            table="stats",
            data=data,
            column_names=["name_img", "bucket_name", "created_at"],
            settings={
                'async_insert': 1,
                'wait_for_async_insert': 0,
                      }
        )
    except Exception as e:
        l.logger.error(e)
        raise e

async def consumer():
    kafka_consumer = AIOKafkaConsumer(
        'kafka_service',
        bootstrap_servers=['kafka_service:29092'],
    )

    client = None
    try:
        client = await clickhouse_connect.get_async_client(
            host="ch-server",
            port=8123,
            username="default",
            password="",
            database='default'
        )
        await client.command("""
            CREATE TABLE IF NOT EXISTS default.stats (
                name_img LowCardinality(String),
                bucket_name LowCardinality(String),
                created_at DateTime DEFAULT now()
            ) ENGINE = MergeTree
            ORDER BY (bucket_name, name_img, created_at)
        """)
        data = []
        await kafka_consumer.start()
        l.logger.info("consumer start")
        async for message in kafka_consumer:
            try:
                data_dict = json.loads(message.value.decode('utf-8'))

                created_at = datetime.fromisoformat(data_dict.get('created_at'))
                name = data_dict.get("name")
                bucket_name = data_dict.get("bucket_name")
                data.append([name, bucket_name, created_at])
                l.logger.info("Отправляю запрос в clickhouse")
                await input_watch(data,client)
                data = []

            except Exception as e:
                l.logger.error("Ошибка запроса в clickhouse")
                continue
    finally:
        l.logger.info("consumer end")
        await kafka_consumer.stop()
        if client is not None:
            await client.close()
if __name__ == "__main__":
    asyncio.run(consumer())
