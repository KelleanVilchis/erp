from django.urls import path
from . import views

app_name = 'sales'
urlpatterns = [
    path('quote/', views.ListQuoteView.as_view(),name="quote-index"),
    path('quote/create/', views.CreateQuoteView.as_view(),name="quote-create"),
    path('quote/edit/<int:pk>', views.EditQuoteView.as_view(),name="quote-edit"),
    path('quote/delete/<int:pk>', views.DeleteQuoteView.as_view(),name="quote-delete"),
    path('quote/show/<int:pk>', views.ShowQuoteView.as_view(),name="quote-show"),
    path('quote/cancelled/<int:pk>', views.CancelledQuoteView.as_view(),name="quote-cancelled"),
    path('quote/duplicate/<int:pk>', views.DuplicateQuoteView.as_view(),name="quote-duplicate"),
    path('quote/history/', views.ListQuoteHistoryView.as_view(),name="quote-history"),
    path('quote-sendemail/<int:pk_quote>/', views.SendEmailQuoteView.as_view(), name="quote-sendemail"),

    path('quoteitem', views.ListQuoteItemView.as_view(),name="quoteitem-index"),
    path('quoteitem/create/<int:pk>', views.CreateQuoteItemView.as_view(),name="quoteitem-create"),
    path('quoteitem/edit/<int:pk>', views.EditQuoteItemView.as_view(),name="quoteitem-edit"),
    path('quoteitem/delete/<int:pk>', views.DeleteQuoteItemView.as_view(),name="quoteitem-delete"),
    path('quoteitem/show/<int:pk>', views.ShowQuoteItemView.as_view(),name="quoteitem-show"),

    path('quoteitem/fetch/products/', views.fetch_products, name='quoteitem-fetchproducts'),
    path('quoteitem/pdf/<int:pk_quote>', views.GeneratePdf.as_view(),name="quoteitem-pdf"),


    path('order/create/<int:quote_id>',views.CreateOrderView.as_view(),name="order-create"),
    path('order/show/<int:pk>',views.ShowOrderView.as_view(),name="order-show"),
    path('order/delete/<int:pk>',views.DeleteOrderView.as_view(),name="order-delete"),
    path('order/edit/<int:pk>',views.EditOrderView.as_view(),name="order-edit"),
    path('order/',views.ListOrderView.as_view(),name="order-index"),
    path('order/send/<int:pk>/',views.SendOrderView.as_view(),name="order-send"),

    path('orderitem/create/<int:order_pk>/',views.CreateOrderItemView.as_view(),name="orderitem-create"),
    path('orderitem/edit/<int:pk>/',views.EditOrderItemView.as_view(),name="orderitem-edit"),
    path('orderitem/show/<int:order_pk>/',views.ShowOrderItemView.as_view(),name="orderitem-show"),
    path('orderitem/delete/<int:pk>/',views.DeleteOrderItemView.as_view(),name="orderitem-delete"),

    path('purchaseorder/create/', views.CreatePurchaseOrderView.as_view(), name="purchaseorder-create"),
    path('purchaseorder/edit/<int:pk>/', views.EditPurchaseOrderView.as_view(), name="purchaseorder-edit"),
    path('purchaseorder/show/<int:pk>/', views.ShowPurchaseOrderView.as_view(), name="purchaseorder-show"),
    path('purchaseorder/delete/<int:pk>/', views.DeletePurchaseOrderView.as_view(), name="purchaseorder-delete"),
    path('purchaseorder/', views.ListPurchaseOrderView.as_view(), name="purchaseorder-index"),
    path('purchaseorder/send-email/<int:po_pk>/', views.SendPurchaseOrderEmailView.as_view(), name="purchaseorder-sendemail"),
    path('purchaseorder/received/<int:pk>',views.ReceivePurchaseOrderView.as_view(),name="purchaseorder-received"),

    path('purchaseorderitem/create/<int:po_pk>/', views.CreatePurchaseOrderItemView.as_view(), name='purchaseorderitem-create'),
    path('purchaseorderitem/edit/<int:pk>/', views.EditPurchaseOrderItemView.as_view(), name='purchaseorderitem-edit'),
    path('purchaseorderitem/show/<int:pk>/', views.ShowPurchaseOrderItemView.as_view(), name='purchaseorderitem-show'),
    path('purchaseorderitem/delete/<int:pk>/', views.DeletePurchaseOrderItemView.as_view(), name='purchaseorderitem-delete'),

    path("invoice/create/<int:pk>/", views.CreateInvoiceFromOrderView.as_view(), name="invoice-create"),
    path("invoice/edit/<int:pk>/", views.EditInvoiceView.as_view(), name="invoice-edit"),
    path("invoice/", views.ListInvoiceView.as_view(), name="invoice-index"),
    path("invoice/show/<int:pk>/", views.ShowInvoiceView.as_view(), name="invoice-show"),
    path("invoice/delete/<int:pk>/", views.DeleteInvoiceView.as_view(), name="invoice-delete"),
    path("invoice/pay/<int:pk>/",views.PayInvoiceView.as_view(),name="invoice-pay"),
    
    path("payment/",views.ListPaymentView.as_view(),name="payment-index"),
    path("payment/show/<int:pk>/",views.ShowPaymentView.as_view(),name="payment-show"),
    path("payment/delete/<int:pk>/",views.DeletePaymentView.as_view(),name="payment-delete"),
    path("payment/edit/<int:pk>/",views.EditPaymentView.as_view(),name="payment-edit"),

    path("expense/create/", views.CreateExpenseView.as_view(), name="expense-create"),
    path("expense/edit/<int:pk>/", views.EditExpenseView.as_view(), name="expense-edit"),
    path("expense/", views.ListExpenseView.as_view(), name="expense-index"),
    path("expense/show/<int:pk>/", views.ShowExpenseView.as_view(), name="expense-show"),
    path("expense/delete/<int:pk>/", views.DeleteExpenseView.as_view(), name="expense-delete"),

    path('inventory/',views.ListInventoryView.as_view(),name="inventory-index"),
    path('inventory/edit/<int:pk>/',views.EditInventoryView.as_view(),name="inventory-edit"),
    path('inventory/show/<int:pk>/',views.ShowInventoryView.as_view(),name="inventory-show"),
    path('inventory/delete/<int:pk>/',views.DeleteInventoryView.as_view(),name="inventory-delete"),

    path('inventorymovement/create/',views.CreateInventoryMovementView.as_view(),name="inventorymovement-create"),
]