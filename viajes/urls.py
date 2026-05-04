from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core.views import platform_home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', platform_home, name='platform_home'),
    path('<slug:agency_slug>/', include(('core.urls', 'core'))),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
