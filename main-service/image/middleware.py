from datetime import datetime, timedelta, timezone
from pathlib import Path

from django.urls import resolve
import requests
from django.http import HttpResponse
from rest_framework import status
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path="/home/ampit/Desktop/img_web/main-service/main_service/.env")
FASTAPI_CLICK = os.getenv('FASTAPI_CLICK','http://fastapi_app_click:8081')
FASTAPI_APP = os.getenv('FASTAPI_APP','http://fastapi_app:8080')

class ShareCheak:
    def __init__(self,get_response):
        self.get_response = get_response

    def __call__(self, request):
        url = resolve(request.path_info)
        if url.url_name == "share-file":
            try:
                key = url.kwargs.get("key")
                bucket = url.kwargs.get("bucket")
                data = {
                    'key': key,
                    'bucket_name': bucket
                }
                has_limit = request.GET.get('has_limit')
                has_time_limit = request.GET.get("has_time_limit")

                if has_time_limit == "true":
                    created_at_str = request.GET.get('created_at')
                    created_at = datetime.fromisoformat(created_at_str.replace("Z", "+00:00"))
                    time_limit = request.GET.get('time_limit')

                    if datetime.now(timezone.utc) > created_at + timedelta(minutes=int(time_limit)):
                        data = {
                            'bucket_name': bucket,
                            'img_name': key
                        }
                        response = requests.delete(FASTAPI_APP + '/delete_image', params=data)
                        return HttpResponse(status=status.HTTP_404_NOT_FOUND)

                if has_limit == "true":
                    views_limit = int(request.GET.get("views_limit"))
                    response = requests.get(FASTAPI_CLICK + '/count_img', params=data)
                    count = response.json()['count']
                    if int(views_limit) <= int(count):
                        data = {
                            'bucket_name': bucket,
                            'img_name': key
                        }
                        response = requests.delete(FASTAPI_APP + '/delete_image', params=data)
                        return HttpResponse(status=status.HTTP_404_NOT_FOUND)
            except Exception as e:
                print(str(e))
        return self.get_response(request)
