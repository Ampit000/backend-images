import json
from confluent_kafka import Producer
conf ={
    "bootstrap.servers": "kafka_service:29092",
}

producer = Producer(conf)

def send_img_data(name: str, bucket_name: str, created_at: str | None = None):
    try:
        data = {
                "name":name,
                "bucket_name": bucket_name,
                "created_at": created_at
                }
        value_bytes = json.dumps(data).encode("utf-8")
        producer.produce(
            topic="kafka_service",
            value=value_bytes,
        )
        producer.poll(0)
        producer.flush()
    except Exception as e:
        print(str(e))


