from django.urls import path
from . import views

app_name = 'crm'
urlpatterns = [
    path('organizations/', views.CrmListOrganizationView.as_view(), name='organization-index'),
    path('organizations/create/', views.CrmCreateOrganizationView.as_view(), name='organization-create'),
    path('organizations/edit/<int:pk>/', views.CrmEditOrganizationView.as_view(), name='organization-edit'),
    path('organizations/delete/<int:pk>/', views.CrmDeleteOrganizationView.as_view(), name='organization-delete'),
    path('organizations/select/<int:pk>/', views.CrmSelectOrganizationView.as_view(), name='organization-select'),
    path('organization/show/<int:pk>/', views.CrmShowOrganizationView.as_view(), name='organization-show'),

    path('company/', views.CrmListCompanyView.as_view(), name='company-index'),
    path('company/create/', views.CrmCreateCompanyView.as_view(),name="company-create"),
    path('company/edit/<int:pk>/', views.CrmEditCompanyView.as_view(), name='company-edit'),
    path('company/delete/<int:pk>/', views.CrmDeleteCompanyView.as_view(), name='company-delete'),
    path('company/show/<int:pk>/', views.CrmShowCompanyView.as_view(), name='company-show'),

    path('contact/', views.CrmListContactView.as_view(),name="contact-index"),
    path('contact/create/<int:pk>', views.CrmCreateContactView.as_view(),name="contact-create"),
    path('contact/edit/<int:pk>/', views.CrmEditContactView.as_view(), name="contact-edit"),
    path('contact/show/<int:pk>/', views.CrmShowContactView.as_view(),name="contact-show"),
    path('contact/delete/<int:pk>/', views.CrmDeleteContactView.as_view(),name="contact-delete"),

    path('contactphone/<int:pk_contact>', views.CrmListContactPhoneView.as_view(),name="contactphone-index"),
    path('contactphone/create/<int:pk_contact>', views.CrmCreateContactPhoneView.as_view(),name="contactphone-create"),
    path('contactphone/edit/<int:pk>/', views.CrmEditContactPhoneView.as_view(),name="contactphone-edit"),
    path('contactphone/delete/<int:pk>/', views.CrmDeleteContactPhoneView.as_view(),name="contactphone-delete"),
    path('contactphone/show/<int:pk>/', views.CrmShowContactPhoneView.as_view(),name="contactphone-show"),

    path('contactemail/', views.CrmListContactEmailView.as_view(),name="contactemail-index"),
    path('contactemail/create/<int:pk_contact>', views.CrmCreateContactEmailView.as_view(),name="contactemail-create"),
    path('contactemail/edit/<int:pk_contact>', views.CrmEditContactEmailView.as_view(),name="contactemail-edit"),
    path('contactemail/delete/<int:pk>', views.CrmDeleteContactEmailView.as_view(),name="contactemail-delete"),
    path('contactemail/show/<int:pk>', views.CrmShowContactEmailView.as_view(),name="contactemail-show"),
]