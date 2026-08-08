import requests
from django.http import HttpResponse, Http404
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from .serializers import ImageUploadSerializer
from .utils.random import get_random_id, get_random_id_minio
from .models import UserBucket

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



