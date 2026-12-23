"""
URL configuration for tish project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from tish.views import booking_request, cabin_detail, cabins_index, healthcheck, index

handler404 = 'tish.views.not_found'

urlpatterns = [
    path('healthcheck/', healthcheck),
    path('admin/', admin.site.urls),
    path('', index, name='index'),
    path('booking/request/', booking_request, name='booking_request'),
    path('cabins/', cabins_index, name='cabins'),
    path('cabins/<slug:slug>/', cabin_detail, name='cabin_detail'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
