from django.contrib import admin
from django.urls import path, include
from . import views
from django.conf import settings
from django.conf.urls.static import static



app_name = 'configuration'
urlpatterns = [
    path('configuratio/', views.ListConfigurationView.as_view(), name='configuration-index'),
    path('configuration/create/', views.CreateConfigurationView.as_view(), name='configuration-create'),
    path('configuration/edit/<int:pk>', views.EditConfigurationView.as_view(), name='configuration-edit'),
    path('configuration/delete<int:pk>/', views.DeleteConfigurationView.as_view(),name='configuration-delete'),
    path('configuration/show<int:pk>/', views.ShowConfigurationView.as_view(),name='configuration-show'),
]
