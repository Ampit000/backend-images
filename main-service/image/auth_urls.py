from django.urls import path

from image.views import UserForm

urlpatterns = [
    path('', UserForm.as_view()),
]