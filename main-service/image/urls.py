from django.urls import path
from .views import ForwardImageView, ForwardTextView, GetAllImages, DeleteImageView, GetStats, GetAllStats, GraphicsView

urlpatterns = [
    path('get-all-image/', GetAllImages.as_view(), name='get-all-image'),
    path('upload/', ForwardImageView.as_view(), name='add-image'),
    path('s/<str:key>', ForwardTextView.as_view(), name='forward-text'),
    path('delete/', DeleteImageView.as_view(), name='delete-image'),
    path('stats/<str:key>', GetStats.as_view(), name='stats-image'),
    path('all-stats/<str:bucket>', GetAllStats.as_view(), name='all-stats-image'),
    ]