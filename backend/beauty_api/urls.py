"""
URL configuration for beauty_api project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.documentation import include_docs_urls
from django.views.decorators.csrf import ensure_csrf_cookie
from django.http import JsonResponse


def get_csrf(request):
    return JsonResponse({'detail': 'CSRF cookie set'})


urlpatterns = [
    path('admin/', admin.site.urls),
    path('dates/', include('dates.urls')),
    path('docs/', include_docs_urls(title='BeautyRoma API')),
    # Exponer los endpoints de dates también en la raíz para /api/v1/...
    path('', include('dates.urls')),
    path('api/csrf/', ensure_csrf_cookie(get_csrf)),
]
