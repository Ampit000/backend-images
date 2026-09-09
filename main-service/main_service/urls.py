from django.contrib import admin
from django.urls import path, include
from image.views import ShareFile



urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('main_service.api_urls')),
    path('s/<str:bucket>/<str:key>', ShareFile.as_view(), name='share-file'),
]
