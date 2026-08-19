from django.urls import path
from .views import ForwardImageView, ForwardTextView, GetAllImages

urlpatterns = [
path('get-all-image/', GetAllImages.as_view(), name='forward-all-image'),
    path('upload/', ForwardImageView.as_view(), name='forward-image'),
    path('s/<str:key>', ForwardTextView.as_view(), name='forward-text'),

    ]