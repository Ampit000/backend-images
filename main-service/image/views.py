import requests
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from .serializers import ImageUploadSerializer

class ForwardImageView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)
    serializer_class = ImageUploadSerializer

    def post(self, request):

        serializer = ImageUploadSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'error': 'Файл не передан'}, status=400)

        file_obj = serializer.validated_data['image']

        files = {'file': (file_obj.name, file_obj, file_obj.content_type)}
        response = requests.post('http://fastapi_app:8080/upload', files=files)

        return Response(response.json(), status=response.status_code)



