from django.urls import path

from cookie_app.views import CookieTokenObtainPairView, CookieLogoutView

urlpatterns = [

    path('login/', CookieTokenObtainPairView.as_view(), name='token_login'),


    path('logout/', CookieLogoutView.as_view(), name='token_logout'),
]