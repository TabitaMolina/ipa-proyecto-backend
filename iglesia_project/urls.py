from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.views.static import serve
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api', RedirectView.as_view(url='/api/', permanent=False)),
    path('api/', include('web.api.urls')),
    path('', include('web.urls')),
]

# Sirve /media/ tambien en produccion (fotos de 'Momentos' incluidas en el repositorio).
# Nota: en Render gratis el disco es temporal, por lo que las fotos subidas despues
# desde el administrador se pierden al reiniciar; las de media/momentos/ si se mantienen.
urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]
