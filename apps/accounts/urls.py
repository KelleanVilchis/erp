from django.urls import path
from . import views

app_name = 'accounts'
urlpatterns = [
    path('<int:pk>', views.AppUserListView.as_view(), name='index'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.logout, name='logout'),
    path('edit/<int:pk>/', views.EditAccountView.as_view(), name='edit'),
    path('show/<int:pk>/', views.ShowAccountView.as_view(), name='show'),
    path('create/<int:pk>', views.CreateAccountView.as_view(), name='create'),
    path('delete/<int:pk>/', views.DeleteAccountView.as_view(), name='delete'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('add-group/<int:pk>/', views.AddGroupAccountView.as_view(),name="add-group"),
    path('<int:pk>/delete-group/<int:group_id>/', views.DeleteGroupAccountView.as_view(), name='delete-group'),
    path('add-permission/<int:pk>/', views.AddPermissionAccountView.as_view(),name="add-permission"),
    path('delete-permission/<int:pk>/<int:permission_pk>/', views.DeletePermissionAccountView.as_view(), name='delete-permission'),




]