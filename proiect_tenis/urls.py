from django.contrib import admin
# L1T1C1: include, pentru rutele aplicatiei (Curs 1, slide 23)
from django.urls import path, include
# L3T1C12, L4T3C1: servirea imaginilor incarcate (MEDIA) in dezvoltare (Curs 3, slide 23)
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    # L1T1C1: rutele aplicatiei, sub prefixul tenis_masa/ (Curs 1, slide 23)
    path('tenis_masa/', include('tenis_masa.urls')),
]

if settings.DEBUG: #pentru a verifica faptul ca proiectul e inca in dezvoltare/testare
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
