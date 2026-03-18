from django.urls import path
from . import views

app_name = 'catalogs'
urlpatterns = [
    path('iva/', views.ListIvaView.as_view(),name="iva-index"),
    path('iva/create/', views.CreateIvaView.as_view(),name="iva-create"),
    path('iva/edit/<int:pk>/', views.EditIvaView.as_view(),name="iva-edit"),
    path('iva/delete/<int:pk>/', views.DeleteIvaView.as_view(),name="iva-delete"),
    path('iva/show/<int:pk>/', views.ShowIvaView.as_view(),name="iva-show"),

    path('currency/', views.ListCurrencyView.as_view(),name="currency-index"),
    path('currency/create/', views.CreateCurrencyView.as_view(),name="currency-create"),
    path('currency/edit/<int:pk>/', views.EditCurrencyView.as_view(),name="currency-edit"),
    path('currency/delete/<int:pk>/', views.DeleteCurrencyView.as_view(),name="currency-delete"),
    path('currency/show/<int:pk>/', views.ShowCurrencyView.as_view(),name="currency-show"),
    
    path('satcode/', views.ListSatCodeView.as_view(),name="satcode-index"),
    path('satcode/create/', views.CreateSatCodeView.as_view(),name="satcode-create"),
    path('satcode/edit/<int:pk>/', views.EditSatCodeView.as_view(),name="satcode-edit"),
    path('satcode/delete/<int:pk>/', views.DeleteSatCodeView.as_view(),name="satcode-delete"),
    path('satcode/show/<int:pk>/', views.ShowSatCodeView.as_view(),name="satcode-show"),

    path('satunity/create/', views.CreateSatUnityView.as_view(),name="satunity-create"),
    path('satunity/edit/<int:pk>/', views.EditSatUnityView.as_view(),name="satunity-edit"),
    path('satunity/delete/<int:pk>/', views.DeleteSatUnityView.as_view(),name="satunity-delete"),
    path('satunity/show/<int:pk>/', views.ShowSatUnityView.as_view(),name="satunity-show"),
    path('satunity/', views.ListSatUnityView.as_view(),name="satunity-index"),

    path('productcategory/create/', views.CreateProductCategoryView.as_view(),name="productcategory-create"),
    path('productcategory/edit/<int:pk>/', views.EditProductCategoryView.as_view(),name="productcategory-edit"),
    path('productcategory/delete/<int:pk>/', views.DeleteProductCategoryView.as_view(),name="productcategory-delete"),
    path('productcategory/show/<int:pk>/', views.ShowProductCategoryView.as_view(),name="productcategory-show"),
    path('productcategory/', views.ListProductCategoryView.as_view(),name="productcategory-index"),

    path('product/', views.ListProductView.as_view(),name="product-index"),
    path('product/create/', views.CreateProductView.as_view(),name="product-create"),
    path('product/edit/<int:pk>/', views.EditProductView.as_view(),name="product-edit"),
    path('product/delete/<int:pk>/', views.DeleteProductView.as_view(),name="product-delete"),
    path('product/show/<int:pk>/', views.ShowProductView.as_view(),name="product-show"),

    path('productprovider/create/<int:pk_product>', views.CreateProductProviderView.as_view(),name="productprovider-create"),
    path('productprovider/edit/<int:pk>/', views.EditProductProviderView.as_view(),name="productprovider-edit"),
    path('productprovider/delete/<int:pk>/', views.DeleteProductProviderView.as_view(),name="productprovider-delete"),
    
    path('import/<int:model>', views.import_model,name="import")
]