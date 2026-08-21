import requests
from django.http import HttpResponse
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from cookie_app.views import set_jwt_cookies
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
        return Response( status=response.status_code)
class GetAllImages(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        user = UserBucket.objects.get(user=request.user,)
        data = {'bucket_name': user.bucket}
        response = requests.get('http://fastapi_app:8080/get_all_file',params=data)
        return Response(response.json(), status=response.status_code)

class ForwardTextView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, key):
        text = {'key': key}
        user, created = UserBucket.objects.get_or_create(
            user=request.user,
            defaults={'bucket': get_random_id_minio()}
        )
        data = {'bucket_name': user.bucket}
        response = requests.get('http://fastapi_app:8080/get_file',params=text,data=data)

        return HttpResponse(content=response.content, content_type="image/jpeg")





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



