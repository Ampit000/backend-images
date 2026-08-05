from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ForwardImageView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api-auth/', include('rest_framework.urls')),
    # 1. Прямой путь к вашему APIView
    path('api/upload/', ForwardImageView.as_view(), name='forward-image'),

]