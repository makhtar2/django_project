# PhotoActionProject/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings # <-- Ajout
from django.conf.urls.static import static # <-- Ajout

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('actions.urls')), 
]

# Uniquement en mode développement !
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)