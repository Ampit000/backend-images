from django.urls import path, include

from cookie_app.views import  CookieTokenRefreshView

urlpatterns = [
    path('refresh/', CookieTokenRefreshView.as_view(), name='token_refresh'),
]