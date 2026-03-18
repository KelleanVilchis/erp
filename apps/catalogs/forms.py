from django import forms
from django.core import validators
from .models import *


class CreateIvaForm(forms.Form):
    percentage = forms.DecimalField(
        label = 'IVA',
        decimal_places=2,
        max_digits=5,
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )

class EditIvaForm(forms.Form):
    percentage = forms.DecimalField(
        label = 'IVA',
        decimal_places=2,
        max_digits=5,
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )


class CreateCurrencyForm(forms.Form):
    name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    code = forms.CharField(
        label='Código',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )


class EditCurrencyForm(forms.Form):
    name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    code = forms.CharField(
        label='Código',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )


class CreateSatCodeForm(forms.Form):
    code = forms.IntegerField(
        label = 'Codigo',
        required=True,
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )


class EditSatCodeForm(forms.Form):
    code = forms.IntegerField(
        label = 'Codigo',
        required=True,
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )


class CreateSatUnityForm(forms.Form):
    code = forms.IntegerField(
        label = 'Codigo',
        required=True,
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    description = forms.CharField(
        label='Descripcion',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )

class EditSatUnityForm(forms.Form):
    code = forms.IntegerField(
        label = 'Codigo',
        required=True,
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    description = forms.CharField(
        label='Descripcion',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )



class CreateProductCategoryForm(forms.Form):
    name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    description = forms.CharField(
        label='Descripcion',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )

class EditProductCategoryForm(forms.Form):
    name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    description = forms.CharField(
        label='Descripcion',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )


class CreateProductForm(forms.Form):
    sku = forms.CharField(
        max_length=50, 
        label="SKU",
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    name = forms.CharField(
        max_length=255, 
        required=False, 
        label="Nombre",
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    description = forms.CharField(
        required=False, 
        label="Descripción",
        widget=forms.Textarea(attrs={'class': 'input w-full'})
    )
    iva = forms.ModelChoiceField(
        queryset=Iva.objects.all(), 
        label="IVA",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )
    code = forms.ModelChoiceField(
        queryset=SatCode.objects.all(), 
        label="Código",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )
    unit = forms.ModelChoiceField(
        queryset=SatUnity.objects.all(), 
        label="Unidad",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )
    purchase_price = forms.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        label="Precio de Compra",
        widget=forms.NumberInput(attrs={'class': 'input w-full'})
    )
    sale_price = forms.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        label="Precio de Venta",
        widget=forms.NumberInput(attrs={'class': 'input w-full'})
    )
    currency = forms.ModelChoiceField(
        queryset=Currency.objects.all(), 
        label="Moneda",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )
    category = forms.ModelChoiceField(
        queryset=ProductCategory.objects.all(), 
        required=False, 
        label="Categoría",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )


class EditProductForm(forms.Form):
    sku = forms.CharField(
        max_length=50, 
        label="SKU",
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    name = forms.CharField(
        max_length=255, 
        required=False, 
        label="Nombre",
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    description = forms.CharField(
        required=False, 
        label="Descripción",
        widget=forms.Textarea(attrs={'class': 'input w-full'})
    )
    iva = forms.ModelChoiceField(
        queryset=Iva.objects.all(), 
        label="IVA",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )
    code = forms.ModelChoiceField(
        queryset=SatCode.objects.all(), 
        label="Código",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )
    unit = forms.ModelChoiceField(
        queryset=SatUnity.objects.all(), 
        label="Unidad",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )
    purchase_price = forms.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        label="Precio de Compra",
        widget=forms.NumberInput(attrs={'class': 'input w-full'})
    )
    sale_price = forms.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        label="Precio de Venta",
        widget=forms.NumberInput(attrs={'class': 'input w-full'})
    )
    currency = forms.ModelChoiceField(
        queryset=Currency.objects.all(), 
        label="Moneda",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )
    category = forms.ModelChoiceField(
        queryset=ProductCategory.objects.all(), 
        required=False, 
        label="Categoría",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )


class CreateProductProviderForm(forms.Form):
    provider = forms.ModelChoiceField(
        queryset=Provider.objects.none(),
        label="Proveedor",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )
    code = forms.CharField(
        max_length=50,
        label="Código del proveedor",
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )

    def __init__(self, *args, **kwargs):
        product = kwargs.pop('product', None)
        super().__init__(*args, **kwargs)

        if product:
            # obtenemos los proveedores ya asignados a este producto
            assigned_providers_ids = ProductProvider.objects.filter(product=product).values_list('provider_id', flat=True)
            # filtramos solo los proveedores que NO están asignados
            self.fields['provider'].queryset = Provider.objects.exclude(id__in=assigned_providers_ids)




class EditProductProviderForm(forms.Form):
    provider = forms.ModelChoiceField(
        queryset=Provider.objects.none(),
        label="Proveedor",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )
    code = forms.CharField(
        max_length=50,
        label="Código del proveedor",
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )

    def __init__(self, *args, **kwargs):
        product = kwargs.pop('product', None)
        current_provider = kwargs.pop('current_provider', None)
        super().__init__(*args, **kwargs)

        if product:
            assigned_providers_ids = ProductProvider.objects.filter(product=product).exclude(provider=current_provider).values_list('provider_id', flat=True)
            self.fields['provider'].queryset = Provider.objects.exclude(id__in=assigned_providers_ids)


