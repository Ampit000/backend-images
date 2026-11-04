import traceback
import requests
from django.http import HttpResponse
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from datetime import datetime, timezone, timedelta
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from cookie_app.views import set_jwt_cookies
from .kafka_producer import send_img_data
from .serializers import ImageUploadSerializer, RegisterSerializer
from .utils.random import get_random_id_minio
from .models import UserBucket
from rest_framework.permissions import AllowAny

class UserForm(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
            serializer = RegisterSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)

            response =  Response({
                'message': 'Регистрация прошла успешно',
                'username': user.username,
            }, status=status.HTTP_201_CREATED)

            set_jwt_cookies(
                response,
                access_token,
                refresh_token,
            )

            return response

class GraphicsView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        period = request.GET.get('period')
        key = request.GET.get('key')
        bucket_name = request.GET.get('bucket_name')
        match period:
            case 'day':
                url = 'http://fastapi_app_click:8081/graphic_day'
            case 'week':
                url = 'http://fastapi_app_click:8081/graphic_week'
            case 'month':
                url = 'http://fastapi_app_click:8081/graphic_month'
            case 'year':
                url = 'http://fastapi_app_click:8081/graphic_year'
        if key != "":
            params = {
                'bucket_name': bucket_name,
                'key': key
            }
        else:
            params = {
                'bucket_name': bucket_name,
            }
        try:
            response = requests.get(url, params=params)
            data = response.json()
            return Response(data,status=status.HTTP_200_OK)
        except Exception as e:
            print(str(e))

class DeleteImageView(APIView):
    permission_classes = [IsAuthenticated]
    def delete(self, request):
        user = UserBucket.objects.get(user=request.user)
        bucket = str(user.bucket)
        img_name = request.query_params.get('name')
        data = {
            'bucket_name': bucket,
            'img_name': img_name,
                }
        response = requests.delete('http://fastapi_app:8080/delete_image',params=data)
        return Response(status=response.status_code)

class GetAllImages(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        try:
            user, _ = UserBucket.objects.get_or_create(
                user=request.user,
                defaults={'bucket': get_random_id_minio()}
            )
            data = {'bucket_name': user.bucket}
            response = requests.get('http://fastapi_app:8080/get_all_file',params=data)
        except Exception as e:
            traceback.print_exc()
            raise e
        return Response(response.json(), status=response.status_code)

class ShareFile(APIView):
    permission_classes = [AllowAny]
    def get(self, request,bucket,key):
        data = {
            'key': key,
            'bucket_name': bucket
        }
        response = requests.get('http://fastapi_app:8080/get_file', params=data)
        if response.status_code == 200:
            created_at = str(datetime.now() + timedelta(hours=3))
            send_img_data(key, bucket, created_at)
        return HttpResponse(
            content=response.content,
            content_type=response.headers.get('Content-Type', 'application/octet-stream'),
            status=response.status_code,
        )

class ForwardTextView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, key):
        user, created = UserBucket.objects.get_or_create(
            user=request.user,
            defaults={'bucket': get_random_id_minio()}
        )
        data = {
            'key': key,
            'bucket_name': user.bucket
        }
        response = requests.get('http://fastapi_app:8080/get_file',params=data)

        return HttpResponse(
            content=response.content,
            content_type=response.headers.get('Content-Type', 'application/octet-stream'),
            status=response.status_code,
        )

class GetStats(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, key):
        try:
            data = {
                'key': key,
            }
            response = requests.get('http://fastapi_app_click:8081/get_stats_img',params=data)
            return HttpResponse(content=response.content, status=response.status_code)
        except Exception as e:
            raise e

class GetAllStats(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, bucket):
        try:
            data = {
                'bucket_name': bucket,
            }
            response = requests.get('http://fastapi_app_click:8081/get_all_stats_img',params=data)
            return HttpResponse(content=response.content, status=response.status_code)
        except Exception as e:
            raise e

class ForwardImageView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)
    serializer_class = ImageUploadSerializer

    def post(self, request):
        user, created = UserBucket.objects.get_or_create(
            user=request.user,
            defaults={'bucket': get_random_id_minio()}
        )
        serializer = ImageUploadSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'error': 'Файл не передан'}, status=400)

        file_obj = serializer.validated_data['image']

        files = {'file': (file_obj.name, file_obj, file_obj.content_type)}
        data = {'bucket_name': user.bucket}
        response = requests.post('http://fastapi_app:8080/upload', files=files,data=data)

        return Response(response.json(), status=response.status_code)


