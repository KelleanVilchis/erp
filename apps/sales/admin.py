from django.contrib import admin
from .models import Quote, DocumentSecuence, PurchaseOrder, PurchaseOrderItem, PaymentMethod, Inventory, InventoryMovement

admin.site.register(Quote)
admin.site.register(DocumentSecuence)
admin.site.register(PurchaseOrderItem)
admin.site.register(PurchaseOrder)
admin.site.register(PaymentMethod)
admin.site.register(Inventory)
admin.site.register(InventoryMovement)