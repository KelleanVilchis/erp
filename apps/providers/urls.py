from django.urls import path
from . import views

app_name = 'providers'
urlpatterns = [
    path('provider/', views.ListProviderView.as_view(),name='provider-index'),
    path('provider/create/', views.CreateProviderView.as_view(),name='provider-create'),
    path('provider/edit/<int:pk>/', views.EditProviderView.as_view(),name='provider-edit'),
    path('provider/show/<int:pk>/', views.ShowProviderView.as_view(),name='provider-show'),
    path('provider/delete/<int:pk>/', views.DeleteProviderView.as_view(),name='provider-delete'),
    
    path('contactprovider/create/<int:pk_provider>/', views.CreateContactProviderView.as_view(),name='contactprovider-create'),
    path('contactprovider/edit/<int:pk_provider>/', views.EditContactProviderView.as_view(),name='contactprovider-edit'),
    path('contactprovider/show/<int:pk>/', views.ShowContactProviderView.as_view(),name='contactprovider-show'),
    path('contactprovider/delete/<int:pk>/', views.DeleteContactProviderView.as_view(),name='contactprovider-delete'),
    
    path('contactemail/create/<int:pk_contactprov>/', views.CreateContactEmailProviderView.as_view(),name='contactemail-create'),
    path('contactemail/edit/<int:pk>/', views.EditContactEmailProviderView.as_view(),name='contactemail-edit'),
    path('contactemail/show/<int:pk>/', views.ShowContactEmailProviderView.as_view(),name='contactemail-show'),
    path('contactemail/delete/<int:pk>/', views.DeleteContactEmailProviderView.as_view(),name='contactemail-delete'),

    path('contactphone/create/<int:pk_contactprov>/', views.CreateContactPhoneProviderView.as_view(),name='contactphone-create'),
    path('contactphone/edit/<int:pk>/', views.EditContactPhoneProviderView.as_view(),name='contactphone-edit'),
    path('contactphone/show/<int:pk>/', views.ShowContactPhoneProviderView.as_view(),name='contactphone-show'),
    path('contactphone/delete/<int:pk>/', views.DeleteContactPhoneProviderView.as_view(),name='contactphone-delete'),
]