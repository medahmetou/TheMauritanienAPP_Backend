# THE_mouritanien_app_bakc_end_drf_apis/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),  # ← Change to 'api/' or remove prefix if needed
]