"""URL configuration for config project.

Le `urlpatterns` de projet est le point d'entrée de tout le routage :
Django parcourt cette liste dans l'ordre et s'arrête au premier motif qui
correspond à l'URL demandée. Ici on délègue tout ce qui concerne le blog
à `blog/urls.py`, et on garde l'admin et l'authentification au niveau projet.
"""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    # Fournit les vues login, logout, password_change, password_reset, ...
    # Elles sont nommées 'login', 'logout', etc. (utile pour `{% url %}` et LOGIN_URL).
    path('accounts/', include('django.contrib.auth.urls')),
    # Toutes les URLs du blog sont préfixées par la racine du site.
    path('', include('blog.urls')),
]
