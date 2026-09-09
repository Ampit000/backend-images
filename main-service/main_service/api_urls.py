from django.urls import include, path
from image.views import GraphicsView

urlpatterns = [
    path("auth/", include("main_service.auth_urls")),
    path("image/", include("image.urls")),
    path("token/", include("cookie_app.api_token")),
    path('g/', GraphicsView.as_view(), name='share-file'),
]

