from django.urls import path
from .views import ForwardImageView, ForwardTextView, GetAllImages,DeleteImageView

urlpatterns = [
path('get-all-image/', GetAllImages.as_view(), name='get-all-image'),
    path('upload/', ForwardImageView.as_view(), name='add-image'),
    path('s/<str:key>', ForwardTextView.as_view(), name='forward-text'),
    path('delete/', DeleteImageView.as_view(), name='delete-image'),

    ]