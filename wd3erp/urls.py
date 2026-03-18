"""
URL configuration for wd3erp project.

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
from . import views
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('crm/', include('apps.crm.urls', namespace='crm')),
    path('catalogs/', include('apps.catalogs.urls', namespace='catalogs')),
    path('sales/', include('apps.sales.urls', namespace='sales')),
    path('providers/', include('apps.providers.urls', namespace='providers')),
    path('configuration/', include('apps.configuration.urls', namespace='configuration')),
    path('',views.GraphicsView.as_view(),name="main_index")    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)