from django.urls import include, path

urlpatterns = [
    path("", include("cookie_app.urls_authentication")),
    path("registration/", include("image.auth_urls")),
]

