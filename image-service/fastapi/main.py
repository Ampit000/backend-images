from io import BytesIO
from minio import Minio
import logging
from fastapi import FastAPI, File, UploadFile,Form
from pathlib import Path
from utils.random import get_random_id

app = FastAPI()

logger = logging.getLogger(__name__)

minio_client = Minio(
    "minio:9000",
    access_key="root",
    secret_key="rootpass123",
    secure=False
)

@app.get("/")
def read_root():
    return {"Hello": "World"}
@app.post("/upload")
def upload_photo(file: UploadFile = File(...)):
    key = get_random_id()

    original_name = file.filename
    suffix = Path(original_name).suffix
    final_name = f"{key}{suffix}"

    bucket_name = "test"
    try:
        if not minio_client.bucket_exists(bucket_name):
            minio_client.make_bucket(bucket_name)

        file_data = file.file.read()
        file_size = len(file_data)

        logger.info("Ложу в минио")

        minio_client.put_object(
        bucket_name=bucket_name,
        object_name=final_name,
        data=BytesIO(file_data),
        length=file_size,
        content_type=file.content_type,
    )
        logger.info("положил в минио")

        return {
            "content": final_name,
            "content_type": file.content_type
                }
    except Exception as e:
        logger.error(f"Ошибка: {e}")
        return {"error": str(e)}
