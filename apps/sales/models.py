from django.db import models
from apps.crm.models import Organization, Contact
from apps.catalogs.models import Product, ProductProvider, Currency
from apps.accounts.models import AppUser
from apps.configuration.models import Configuration
from apps.crm.models import Company
from apps.providers.models import Provider



class QuoteStatus(models.IntegerChoices):
    Draft = 1, "Borrador"
    Sent = 2, "Enviado"
    Accepted = 3, "Aceptado"
    Rejected = 4, "Rechazado"
    Expired = 5, "Caducado"
    Canceled = 6, "Cancelado"



class Quote(models.Model):
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    notes = models.TextField(null=True, blank=True)
    status = models.SmallIntegerField(choices=QuoteStatus.choices, default=QuoteStatus.Draft)
    quote_number = models.PositiveBigIntegerField(null=True, blank=True)
    expiration_date = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(AppUser, null=True, blank=True, related_name='quotes_created', on_delete=models.SET_NULL)
    cancelled_by = models.ForeignKey(AppUser, null=True, blank=True, related_name='quotes_cancelled', on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        permissions = [
            ("puede_enviar_cotizacion", "Puede enviar cotizaciones a empresas clientes"),
            ("view_quote_history","Can view the all quotes in history")
        ]

    def __str__(self):
        return f"Quote {self.quote_number} for {self.contact.first_name} {self.contact.last_name}"

    def save(self, *args, **kwargs):
        if not self.quote_number:
            seq = DocumentSecuence.objects.get(document_type=DocumentType.Quote)
            self.quote_number = seq.current_number
            seq.current_number += 1
            seq.save()
        super().save(*args, **kwargs)
    
    @property
    def total(self):
        quoteitems = QuoteItem.objects.filter(quote=self)
        total_price = 0
        for quoteitem in quoteitems:
            total_price += quoteitem.subtotal
        return total_price

    @property
    def total_descuentos(self):
        quoteitems = QuoteItem.objects.filter(quote=self)
        total_discount = 0
        for item in quoteitems:
            total_discount += item.descuento_total()  # Llamando al método con paréntesis
        return round(total_discount, 2)



class QuoteItem(models.Model):
    quote = models.ForeignKey(Quote, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.quantity} x {self.product.name} for Quote {self.quote.id}"
    
    @property
    def subtotal(self):
        discount_percentage = self.discount / 100
        iva_percentage = self.product.iva.percentage / 100
        total_price = self.quantity * self.unit_price
        discounted_price = total_price * (1 - discount_percentage)
        total_with_iva = discounted_price * (1 + iva_percentage)
        return round(total_with_iva, 2) 

    def descuento_total(self):
        discount_percentage = self.discount / 100
        total_price = self.quantity * self.unit_price
        return round(total_price * discount_percentage, 2)



class DocumentType(models.IntegerChoices):
    Quote = 1, "Cotizacion"
    Invoice = 2, "Factura"
    Order = 3, "Orden"



class DocumentSecuence(models.Model):
    document_type = models.IntegerField(choices=DocumentType.choices, unique=True)
    current_number = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.get_document_type_display()} - {self.current_number}"



class OrderStatus(models.IntegerChoices):
    ForInvoiced = 1, "Por Facturar"
    Invoiced = 2, "Facturado"
    Shipped = 3, "Enviado"
    Delivered = 4, "Entregado"
    Canceled = 5, "Cancelado"



class Order(models.Model):
    quote = models.OneToOneField(Quote, on_delete=models.CASCADE, related_name="order", null=True, blank=True)  
    status = models.SmallIntegerField(choices=OrderStatus.choices, default=OrderStatus.ForInvoiced)
    created_by = models.ForeignKey(AppUser, on_delete=models.SET_NULL, related_name="creado_por",null=True, blank=True)
    order_number = models.PositiveBigIntegerField(null=True, blank=True)
    expiration_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Pedido #{self.id}"
    
    def save(self, *args, **kwargs):
        self.expiration_date = self.quote.expiration_date
        if not self.order_number:
            seq = DocumentSecuence.objects.get(document_type=DocumentType.Order)
            self.order_number = seq.current_number
            seq.current_number += 1
            seq.save()
        super().save(*args, **kwargs)

    class Meta:
        permissions = [
            ("send_order", "Puede enviar pedidos a clientes")
        ]

    @property
    def total(self):
        order_items = self.items.all()
        total_price = 0
        for item in order_items:
            total_price += item.subtotal
        return total_price

    @property
    def total_descuentos(self):
        order_items = self.items.all()
        total_discount = 0
        for item in order_items:
            total_discount += item.descuento_total
        return round(total_discount, 2)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.quantity} - {self.product.name}"
    
    @property
    def subtotal(self):
        discount_percentage = self.discount / 100
        iva_percentage = self.product.iva.percentage / 100
        total_price = self.quantity * self.unit_price
        discounted_price = total_price * (1 - discount_percentage)
        total_with_iva = discounted_price * (1 + iva_percentage)
        return round(total_with_iva, 2)

    @property
    def descuento_total(self):
        discount_percentage = self.discount / 100
        total_price = self.quantity * self.unit_price
        return round(total_price * discount_percentage, 2)    


class PurchaseOrderStatus(models.IntegerChoices):
    Draft = 1, "Borrador"
    Confirmed = 2, "Confirmado"
    Sent = 3, "Enviado"
    Received = 4, "Recibido"
    Canceled = 5, "Cancelado"


class PurchaseOrder(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, default=1) 
    notes = models.TextField(null=True, blank=True)
    status = models.SmallIntegerField(choices=PurchaseOrderStatus.choices, default=PurchaseOrderStatus.Draft)
    order_number = models.PositiveBigIntegerField(null=True, blank=True)
    expiration_date = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        permissions = [
            ("send_purchaseorder", "Puede enviar ordenes de compra a proveedores"),
        ]

    @property
    def total(self):
        from .models import PurchaseOrderItem  
        items = PurchaseOrderItem.objects.filter(purchase_order=self)
        total_price = sum(item.subtotal for item in items)
        return total_price


class PurchaseOrderItem(models.Model):
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def subtotal(self):
        return round(self.quantity * self.unit_price)


class InvoiceStatus(models.IntegerChoices):
    ForPaid = 1, "Por Pagar"
    Issued = 2, "Emitida"
    Paid = 3, "Pagada"
    Canceled = 4, "Cancelada"


class PaymentMethodStatus(models.IntegerChoices):
    Cash = 1, "Efectivo"
    Card = 2, "Tarjeta"
    Transfer = 3, "Transferencia"
    Other = 4, "Otro"


class Invoice(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="invoice", null=True, blank=True)
    customer = models.ForeignKey(Contact, on_delete=models.CASCADE)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    status = models.SmallIntegerField(choices=InvoiceStatus.choices, default=InvoiceStatus.ForPaid)
    payment_method = models.SmallIntegerField(choices=PaymentMethodStatus.choices, default=PaymentMethodStatus.Cash)
    invoice_number = models.PositiveBigIntegerField(null=True, blank=True)
    issued_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Factura - {self.invoice_number or self.pk}"
    
    class Meta:
        permissions = [
            ("pay_invoice", "Puede pagar facturas"),
        ]
    

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            seq = DocumentSecuence.objects.get(document_type=DocumentType.Invoice)
            self.invoice_number = seq.current_number
            seq.current_number += 1
            seq.save()
        super().save(*args, **kwargs)
    
    def total(self):
        return self.order.total
    

class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0)


class PaymentMethod(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE)
    payment_type = models.SmallIntegerField(
        choices=PaymentMethodStatus.choices,
        default=PaymentMethodStatus.Cash
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.ForeignKey(Currency, on_delete=models.CASCADE)
    exchange_rate = models.DecimalField(  # Tipo de cambio MXN por USD
        max_digits=10,
        decimal_places=2,
        default=1
    )
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def amount_mxn(self):
        # Convierte el pago a pesos mexicanos
        return self.amount * self.exchange_rate

    @property
    def restante(self):
        # Resta total pagado a la factura
        return self.total_price - sum([p.amount_mxn for p in PaymentMethod.objects.filter(invoice=self.invoice)])



class Expense(models.Model):
    concept = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.concept} - ${self.amount}"
    

class Inventory(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE)        
    quantity = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.product} - {self.quantity}"
    

class InventoryMovementType(models.IntegerChoices):
    IN = 1,"Entrada"
    OUT = 2,"Salida"


class InventoryMovement(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    movement_type = models.SmallIntegerField(choices=InventoryMovementType.choices, default=InventoryMovementType.IN)
    quantity = models.PositiveIntegerField()
    concept = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_movement_type_display()} - {self.product.name} ({self.quantity})"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        inventory = Inventory.objects.get(product=self.product)

        if self.movement_type == InventoryMovementType.IN:
            inventory.quantity += self.quantity
        elif self.movement_type == InventoryMovementType.OUT:
            if self.quantity > inventory.quantity:
                raise ValueError("No hay suficiente inventario para esta salida.")
            inventory.quantity -= self.quantity

        inventory.save()
