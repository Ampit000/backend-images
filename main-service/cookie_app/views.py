from django.http import JsonResponse
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from main_service import settings


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({'id': request.user.id, 'username': request.user.username})

# ложу всю эту хуйню в set-cookie что бы на js нихуя небыло доступно
def set_jwt_cookies(response: Response, access_token: str = None, refresh_token: str = None) -> Response:
    cookie_kwargs = {
        'httponly': settings.SIMPLE_JWT.get('AUTH_COOKIE_HTTP_ONLY', True),
        'samesite': settings.SIMPLE_JWT.get('AUTH_COOKIE_SAMESITE', 'Lax'),
        'secure': settings.SIMPLE_JWT.get('AUTH_COOKIE_SECURE', not settings.DEBUG),
        'path': settings.SIMPLE_JWT.get('AUTH_COOKIE_PATH', '/'),
    }
    if access_token:
        response.set_cookie(
            key= settings.SIMPLE_JWT.get('AUTH_COOKIE', 'access_token'),
            value= access_token,
            max_age=int(settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].total_seconds()),
            **cookie_kwargs
        )

    if refresh_token:
        response.set_cookie(
            key=settings.SIMPLE_JWT.get('AUTH_COOKIE_REFRESH', 'refresh_token'),
            value=refresh_token,
            max_age=int(settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'].total_seconds()),
            **cookie_kwargs
        )
    return response

# /login
class CookieTokenObtainPairView(TokenObtainPairView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == status.HTTP_200_OK:
            access_token = response.data.get('access')
            refresh_token = response.data.get('refresh')
            response.data = {'detail': 'Login successful'}
            set_jwt_cookies(response, access_token=access_token, refresh_token=refresh_token)
        return response
# /refresh
class CookieTokenRefreshView(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        refresh_token = request.COOKIES.get(settings.SIMPLE_JWT.get('AUTH_COOKIE_REFRESH','refresh_token'))
        if refresh_token not in request.data:
            request.data['refresh'] = refresh_token
        try:
            response = super().post(request,*args,**kwargs)
        except Exception as e:
            return JsonResponse({'detail': str(e)}, status=status.HTTP_401_UNAUTHORIZED)
        if response.status_code == status.HTTP_200_OK:
            access_token = response.data.get('access')
            response.data = {'detail': 'Token refreshed'}
            set_jwt_cookies(response, access_token=access_token)
        return response

# /logout
class CookieLogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, *args, **kwargs):
        response = Response({'detail': 'Logout successful'}, status=status.HTTP_200_OK)
        response.delete_cookie(settings.SIMPLE_JWT.get('AUTH_COOKIE','access_token'))
        response.delete_cookie(settings.SIMPLE_JWT.get('AUTH_COOKIE_REFRESH', 'refresh_token'))
        return response
