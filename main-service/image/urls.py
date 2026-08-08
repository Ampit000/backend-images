from django.urls import path
from .views import ForwardImageView, ForwardTextView

urlpatterns = [
    path('upload/', ForwardImageView.as_view(), name='forward-image'),
    path('s/<str:key>', ForwardTextView.as_view(), name='forward-text'),

]