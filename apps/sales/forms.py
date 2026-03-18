from django import forms
from apps.crm.models import Organization, Contact
from apps.catalogs.models import Product, ProductProvider, Currency
from apps.providers.models import Provider
from .models import QuoteStatus, Quote, Order, OrderItem, OrderStatus, PurchaseOrder, PurchaseOrderItem, PurchaseOrderStatus, Invoice, InvoiceItem, InvoiceStatus, PaymentMethodStatus, PaymentMethod,InventoryMovementType,InventoryMovement,Inventory


class CreateQuoteForm(forms.Form):
    contact = forms.ModelChoiceField(
        queryset=Contact.objects.all(), 
        label="Contacto",
        widget=forms.Select(attrs={'class': 'select select-bordered w-full'})
    )
    notes = forms.CharField(
        required=False, 
        label="Notas",
        widget=forms.Textarea(attrs={
            'class': 'textarea textarea-bordered w-full',
            'rows': 3
        })
    )
    expiration_date = forms.DateField(
        required=False,
        label="Fecha de expiración",
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'input input-bordered w-full'
        })
    )
    quote_number = forms.CharField(
        label='Num Cotizacion',
        required=False,
        widget=forms.TextInput(attrs={'class': 'input w-full', 'placeholder': '(Opcional)'})
    )


class EditQuoteForm(forms.Form):
    contact = forms.ModelChoiceField(
        queryset=Contact.objects.all(), 
        label="Contacto",
        widget=forms.Select(attrs={'class': 'select select-bordered w-full'})
    )
    notes = forms.CharField(
        required=False, 
        label="Notas",
        widget=forms.Textarea(attrs={
            'class': 'textarea textarea-bordered w-full',
            'rows': 3
        })
    )
    status = forms.ChoiceField(
        choices=QuoteStatus.choices, 
        initial=QuoteStatus.Draft, 
        label="Estado",
        widget=forms.Select(attrs={'class': 'select select-bordered w-full'})
    )
    expiration_date = forms.DateField(
        required=False,
        label="Fecha de expiración",
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'input input-bordered w-full'
        })
    )
    quote_number = forms.CharField(
        label='Num Cotizacion',
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )


class CreateQuoteItemForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.all(),
        label="Producto",
        widget=forms.Select(attrs={
            'class': 'select select-bordered w-full'
        })
    )
    quantity = forms.IntegerField(
        min_value=1,
        label="Cantidad",
        widget=forms.NumberInput(attrs={
            'class': 'input input-bordered w-full'
        })
    )
    unit_price = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        label="Precio Unitario",
        widget=forms.NumberInput(attrs={
            'class': 'input input-bordered w-full',
            'step': '0.01'
        })
    )
    discount = forms.DecimalField(
        max_digits=5,
        decimal_places=2,
        required=False,
        initial=0,
        label="Descuento (%)",
        widget=forms.NumberInput(attrs={
            'class': 'input input-bordered w-full',
            'step': '0.01'
        })
    )


class EditQuoteItemForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.all(),
        label="Producto",
        widget=forms.Select(attrs={
            'class': 'select select-bordered w-full'
        })
    )
    quantity = forms.IntegerField(
        min_value=1,
        label="Cantidad",
        widget=forms.NumberInput(attrs={
            'class': 'input input-bordered w-full'
        })
    )
    unit_price = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        label="Precio Unitario",
        widget=forms.NumberInput(attrs={
            'class': 'input input-bordered w-full',
            'step': '0.01'
        })
    )
    discount = forms.DecimalField(
        max_digits=5,
        decimal_places=2,
        required=False,
        initial=0,
        label="Descuento (%)",
        widget=forms.NumberInput(attrs={
            'class': 'input input-bordered w-full',
            'step': '0.01'
        })
    )


class EditOrderForm(forms.Form):
    status = forms.ChoiceField(
        choices=OrderStatus.choices,
        initial=OrderStatus.ForInvoiced,
        label="Estado del pedido",
        widget=forms.Select(attrs={'class': 'select select-bordered w-full'})
    )
    order_number = forms.CharField(
        required=False,
        label="Número de pedido",
        widget=forms.TextInput(attrs={
            'class': 'input input-bordered w-full',
            'readonly': 'readonly'  # si no se debe editar
        })
    )


class CreateOrderItemForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.all(),
        label="Producto",
        empty_label="Seleccione un producto",
        widget=forms.Select(attrs={
            'class': 'select select-bordered w-full'
        })
    )
    quantity = forms.IntegerField(
        min_value=1,
        label="Cantidad",
        widget=forms.NumberInput(attrs={
            'class': 'input input-bordered w-full'
        })
    )
    unit_price = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        label="Precio Unitario",
        widget=forms.NumberInput(attrs={
            'class': 'input input-bordered w-full',
            'step': '0.01'
        })
    )
    discount = forms.DecimalField(
        max_digits=5,
        decimal_places=2,
        required=False,
        initial=0,
        label="Descuento (%)",
        widget=forms.NumberInput(attrs={
            'class': 'input input-bordered w-full',
            'step': '0.01'
        })
    )


class EditOrderItemForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.all(),
        label="Producto",
        empty_label="Seleccione un producto",
        widget=forms.Select(attrs={
            'class': 'select select-bordered w-full'
        })
    )
    quantity = forms.IntegerField(
        min_value=1,
        label="Cantidad",
        widget=forms.NumberInput(attrs={
            'class': 'input input-bordered w-full'
        })
    )
    unit_price = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        label="Precio Unitario",
        widget=forms.NumberInput(attrs={
            'class': 'input input-bordered w-full',
            'step': '0.01'
        })
    )
    discount = forms.DecimalField(
        max_digits=5,
        decimal_places=2,
        required=False,
        initial=0,
        label="Descuento (%)",
        widget=forms.NumberInput(attrs={
            'class': 'input input-bordered w-full',
            'step': '0.01'
        })
    )


class CreatePurchaseOrderForm(forms.Form):
    provider = forms.ModelChoiceField(
        queryset=Provider.objects.all(),
        label="Proveedor",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )
    notes = forms.CharField(
        label="Notas",
        required=False,
        widget=forms.Textarea(attrs={
            "class": "textarea textarea-bordered w-full",
            "rows": 3,
            "placeholder": "Notas de la orden de compra..."
        })
    )
    expiration_date = forms.DateField(
        label="Fecha de Expiración",
        required=False,
        widget=forms.DateInput(attrs={
            "class": "input input-bordered w-full",
            "type": "date"
        })
    )



class EditPurchaseOrderForm(forms.Form):
    organization = forms.ModelChoiceField(
        queryset=Organization.objects.all(),
        label="Organización",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )
    notes = forms.CharField(
        label="Notas",
        required=False,
        widget=forms.Textarea(attrs={
            "class": "textarea textarea-bordered w-full",
            "rows": 3,
            "placeholder": "Notas de la orden de compra..."
        })
    )
    status = forms.ChoiceField(
        choices=PurchaseOrderStatus.choices,
        label="Estado",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )
    expiration_date = forms.DateField(
        label="Fecha de Expiración",
        required=False,
        widget=forms.DateInput(attrs={
            "class": "input input-bordered w-full",
            "type": "date"
        })
    )


class CreatePurchaseOrderItemForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.none(),
        label="Producto",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full",
            "placeholder": "Selecciona un producto"
        })
    )
    quantity = forms.IntegerField(
        label="Cantidad",
        min_value=1,
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Cantidad a ordenar"
        })
    )
    unit_price = forms.DecimalField(
        label="Precio Unitario",
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Precio por unidad"
        })
    )
    discount = forms.DecimalField(
        label="Descuento (%)",
        max_digits=5,
        decimal_places=2,
        required=False,
        initial=0,
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Descuento aplicado"
        })
    )

    def __init__(self, *args, **kwargs):
        provider = kwargs.pop("provider", None)
        super().__init__(*args, **kwargs)

        if provider:
            products_prov = ProductProvider.objects.filter(
                provider=provider
            ).values_list('product_id', flat=True)

            self.fields['product'].queryset = Product.objects.filter(id__in=products_prov)
        



class EditPurchaseOrderItemForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.all(),
        label="Producto",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full",
            "placeholder": "Selecciona un producto"
        })
    )
    quantity = forms.IntegerField(
        label="Cantidad",
        min_value=1,
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Cantidad a ordenar"
        })
    )
    unit_price = forms.DecimalField(
        label="Precio Unitario",
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Precio por unidad"
        })
    )
    discount = forms.DecimalField(
        label="Descuento (%)",
        max_digits=5,
        decimal_places=2,
        required=False,
        initial=0,
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Descuento aplicado"
        })
    )



class EditInvoiceForm(forms.Form):
    customer = forms.ModelChoiceField(
        queryset=Contact.objects.all(),
        label="Cliente",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full",
            "placeholder": "Selecciona un cliente"
        })
    )
    status = forms.ChoiceField(
        choices=Invoice._meta.get_field("status").choices,
        initial=Invoice._meta.get_field("status").default,
        label="Estado",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )
    invoice_number = forms.IntegerField(
        required=False,
        label="Número de Factura",
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Número de factura"
        })
    )



class PaymentMethodForm(forms.Form):
    payment_type = forms.ChoiceField(
        choices=PaymentMethodStatus.choices,
        label="Método de pago",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )

    amount = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        label="Monto",
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "step": "0.01",
            "placeholder": "Ingrese el monto"
        })
    )

    currency = forms.ModelChoiceField(
        queryset=Currency.objects.all(),
        label="Moneda",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )

    exchange_rate = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        label="Tipo de cambio",
        initial=1.0,
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "step": "0.01",
            "placeholder": "Ingrese el tipo de cambio si paga en USD"
        })
    )

    total_price = forms.DecimalField(
        label="Total factura",
        max_digits=12,
        decimal_places=2,
        disabled=True,
        required=False,
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full bg-gray-100",
            "readonly": "readonly"
        })
    )



class CreateExpenseForm(forms.Form):
    concept = forms.CharField(
        label="Concepto",
        max_length=255,
        widget=forms.TextInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Ingrese el concepto del gasto"
        })
    )

    amount = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        label="Cantidad",
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "step": "0.01",
            "placeholder": "Ingrese la cantidad"
        })
    )


class EditExpenseForm(forms.Form):
    concept = forms.CharField(
        label="Concepto",
        max_length=255,
        widget=forms.TextInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Ingrese el concepto del gasto"
        })
    )

    amount = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        label="Cantidad",
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "step": "0.01",
            "placeholder": "Ingrese la cantidad"
        })
    )


class EditPaymentForm(forms.Form):
    payment_type = forms.ChoiceField(
        choices=PaymentMethodStatus.choices,
        label="Tipo de pago",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )
    amount = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        label="Monto",
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Ej. 1500.00"
        })
    )
    currency = forms.ModelChoiceField(
        queryset=Currency.objects.all(),
        label="Moneda",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )


class EditInventoryForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.all(),
        label="Producto",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )
    quantity = forms.IntegerField(
        label="Cantidad en inventario",
        min_value=0,
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Ej. 100"
        })
    )


class CreateInventoryMovementForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.all(),
        label="Producto",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )

    movement_type = forms.ChoiceField(
        choices=InventoryMovementType.choices,
        label="Tipo de movimiento",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )

    quantity = forms.IntegerField(
        label="Cantidad",
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Ej. 50"
        })
    )

    concept = forms.CharField(
        required=False,
        label="Concepto",
        widget=forms.TextInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Opcional"
        })
    )


class EditInventoryMovementForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.all(),
        label="Producto",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )

    movement_type = forms.ChoiceField(
        choices=InventoryMovementType.choices,
        label="Tipo de movimiento",
        widget=forms.Select(attrs={
            "class": "select select-bordered w-full"
        })
    )

    quantity = forms.IntegerField(
        label="Cantidad",
        widget=forms.NumberInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Ej. 50"
        })
    )

    concept = forms.CharField(
        required=False,
        label="Concepto",
        widget=forms.TextInput(attrs={
            "class": "input input-bordered w-full",
            "placeholder": "Opcional"
        })
    )