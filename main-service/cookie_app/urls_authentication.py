from django.urls import path

from cookie_app.views import CookieTokenObtainPairView, CookieLogoutView, CurrentUserView

urlpatterns = [
    path('user/', CurrentUserView.as_view(), name='current-user'),

    path('login/', CookieTokenObtainPairView.as_view(), name='token_login'),


    path('logout/', CookieLogoutView.as_view(), name='token_logout'),
]
