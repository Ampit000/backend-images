import base64
import mimetypes
from io import BytesIO
from typing import Iterator, Any
from minio import Minio
from minio.datatypes import Object
from fastapi import UploadFile
from urllib3 import BaseHTTPResponse
from logs.log import LogCheck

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

    def delete_minio_object(self,bucket_name: str,name: str,) -> bool:
        try:
            objects = self.minio_client.list_objects(bucket_name, prefix=name)
            matching_names = [
                obj.object_name
                for obj in objects
                if obj.object_name == name or obj.object_name.startswith(name)
            ]
            if not matching_names:
                return False
            for object_name in matching_names:
                self.minio_client.remove_object(bucket_name=bucket_name, object_name=object_name)
            return True
        except Exception as e:
            print(f"Ошибка: {e}")
            return False


    def get_all_minio_object(self,bucket_name: str) -> list[Any]:
        list_objs = list(self.minio_client.list_objects(bucket_name))
        final_list = []
        for name in list_objs:
            final_dict = {}
            response = self.minio_client.get_object(bucket_name, name.object_name)
            with response:
                img_bytes = response.read()
                img_b64 = base64.b64encode(img_bytes).decode('utf-8')
                content_type = (
                    response.headers.get('Content-Type')
                    or mimetypes.guess_type(name.object_name)[0]
                    or 'application/octet-stream'
                )
                final_dict = {
                    "name": name.object_name,
                    "img": img_b64,
                    "bucket": bucket_name,
                    "content_type": content_type,
                }
                final_list.append(final_dict)
        return final_list
