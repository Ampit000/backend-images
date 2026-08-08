from django.contrib import admin
from django.urls import path, include


# Serializers define the API representation.


# ViewSets define the view behavior.


# Routers provide an easy way of automatically determining the URL conf.


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('main_service.api_urls')),

]
