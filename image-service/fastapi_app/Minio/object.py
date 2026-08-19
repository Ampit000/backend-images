from io import BytesIO
from typing import Iterator, Any

from minio import Minio
from minio.datatypes import Object

from fastapi import UploadFile

from logs.log import LogCheck
from urllib3 import BaseHTTPResponse

l = LogCheck()

class MinioClient():
    def __init__(self):
        self.minio_client = Minio(
                'minio:9000',
                        secure=False,
                        access_key="root",
                        secret_key="rootpass123"
                    )


    def chek_minio_bucket(self,bucket_name: str) -> None:
        if not self.minio_client.bucket_exists(bucket_name):
            l.info_log(f"создал новый бакет: {bucket_name}")
            self.minio_client.make_bucket(bucket_name)


    def upload_minio_bucket(self,bucket_name: str,final_name: str,
                            file_data: bytes,file_size: int,
                            file: UploadFile) -> None:
        l.info_log("Ложу в минио")
        self.minio_client.put_object(
            bucket_name=bucket_name,
            object_name=final_name,
            data=BytesIO(file_data),
            length=file_size,
            content_type=file.content_type,
        )
        l.info_log("Положил в минио")

    def get_list_obj_minio_bucket(self,key,bucket_name: str) -> Iterator[Object]:
        list = self.minio_client.list_objects(bucket_name,prefix=key)
        return list

    def cheak_minio_object(self,key: str,list_obj: Iterator[Object],)-> BaseHTTPResponse | None:
        for obj in list_obj:
            if key in obj.object_name:
                return obj.object_name
        return None

    def get_minio_object(self,name: str,bucket_name: str) -> bytes:
        response =  self.minio_client.get_object(bucket_name,name)
        try:
            return response.read()
        finally:
            response.close()
            response.release_conn()

    def get_all_minio_object(self,bucket_name: str) -> list[Any]:
        list_objs = self.minio_client.list_objects(bucket_name)
        final_list = []
        for name in list_objs:
            response = self.minio_client.get_object(bucket_name, name)
            try:
                final_list.append(response.read())
            finally:
                response.close()
                response.release_conn()
        return final_list

