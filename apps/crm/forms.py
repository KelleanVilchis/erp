from django import forms
from django.core import validators
from .models import *


class OrganizationCreateForm(forms.Form):
    name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    address = forms.CharField(
        label='Dirección',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    phone = forms.CharField(
        label='Teléfono',
        max_length=20, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    email = forms.EmailField(
        label='Email',
        max_length=255, 
        required=True, 
        widget=forms.EmailInput(attrs={'class':'input w-full'})        
    )
    website = forms.URLField(
        label='Sitio Web',
        max_length=255, 
        required=False, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    tax_id = forms.CharField(
        label='RFC',
        max_length=20, 
        required=False, 
        widget=forms.TextInput(attrs={'class':'input w-full'}),
        validators=[validators.RegexValidator(regex=r'^[A-ZÑ&]{4}\d{6}[A-Z0-9]{3}$', message='El RFC debe tener 13 dígitos.')]
    )

class OrganizationEditForm(forms.Form):
    name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    address = forms.CharField(
        label='Dirección',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    phone = forms.CharField(
        label='Teléfono',
        max_length=20, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    email = forms.EmailField(
        label='Email',
        max_length=255, 
        required=True, 
        widget=forms.EmailInput(attrs={'class':'input w-full'})        
    )
    website = forms.URLField(
        label='Sitio Web',
        max_length=255, 
        required=False, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    tax_id = forms.CharField(
        label='RFC',
        max_length=20, 
        required=False, 
        widget=forms.TextInput(attrs={'class':'input w-full'}),
        validators=[validators.RegexValidator(regex=r'^[A-ZÑ&]{4}\d{6}[A-Z0-9]{3}$', message='El RFC debe tener 13 dígitos.')]
    )


class CompanyCreateForm(forms.Form):
    name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    address = forms.CharField(
        label='Dirección',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    phone = forms.CharField(
        label='Teléfono',
        max_length=20, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    email = forms.EmailField(
        label='Email',
        max_length=255, 
        required=True, 
        widget=forms.EmailInput(attrs={'class':'input w-full'})        
    )
    website = forms.URLField(
        label='Sitio Web',
        max_length=255, 
        required=False, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    tax_id = forms.CharField(
        label='RFC',
        max_length=20, 
        required=False, 
        widget=forms.TextInput(attrs={'class':'input w-full'}),
        validators=[validators.RegexValidator(regex=r'^[A-ZÑ&]{4}\d{6}[A-Z0-9]{3}$', message='El RFC debe tener 13 dígitos.')]
    )


class CompanyEditForm(forms.Form):
    name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    address = forms.CharField(
        label='Dirección',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    phone = forms.CharField(
        label='Teléfono',
        max_length=20, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    email = forms.EmailField(
        label='Email',
        max_length=255, 
        required=True, 
        widget=forms.EmailInput(attrs={'class':'input w-full'})        
    )
    website = forms.URLField(
        label='Sitio Web',
        max_length=255, 
        required=False, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
    )
    tax_id = forms.CharField(
        label='RFC',
        max_length=20, 
        required=False, 
        widget=forms.TextInput(attrs={'class':'input w-full'}),
        validators=[validators.RegexValidator(regex=r'^[A-ZÑ&]{4}\d{6}[A-Z0-9]{3}$', message='El RFC debe tener 13 dígitos.')]
    )


class ContactCreateForm(forms.Form):
    first_name = forms.CharField(
        label='Nombre',
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    last_name = forms.CharField(
        label='Apellido',
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    position = forms.CharField(
        label='Puesto',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    owner = forms.ModelChoiceField(
        queryset=AppUser.objects.all(),
        label='Asignado a',
        required=False,
        empty_label='Selecciona un usuario',
        widget=forms.Select(attrs={'class': 'select w-full'})
    )
    status = forms.ChoiceField(
        choices=ContactStatus.choices,
        label='Estatus',
        required=True,
        widget=forms.Select(attrs={'class': 'select w-full'})
    )

class ContactEditForm(forms.Form):
    first_name = forms.CharField(
        label='Nombre',
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    last_name = forms.CharField(
        label='Apellido',
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    position = forms.CharField(
        label='Puesto',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    owner = forms.ModelChoiceField(
        queryset=AppUser.objects.all(),
        label='Asignado a',
        required=False,
        empty_label='Selecciona un usuario',
        widget=forms.Select(attrs={'class': 'select w-full'})
    )
    status = forms.ChoiceField(
        choices=ContactStatus.choices,
        label='Estatus',
        required=True,
        widget=forms.Select(attrs={'class': 'select w-full'})
    )


class ContactPhoneCreateForm(forms.Form):
    phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'input input-bordered',}),
        label="Teléfono"
    )
    phone_type = forms.ChoiceField(
        choices=PhoneType.choices,
        widget=forms.Select(attrs={'class': 'select select-bordered'}),
        label="Tipo de teléfono"
    )

class ContactPhoneEditForm(forms.Form):
    phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'input input-bordered',}),
        label="Teléfono"
    )
    phone_type = forms.ChoiceField(
        choices=PhoneType.choices,
        widget=forms.Select(attrs={'class': 'select select-bordered'}),
        label="Tipo de teléfono"
    )


class ContactEmailCreateForm(forms.Form):
    email = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={
            'class': 'input input-bordered w-full',
        })
    )
    email_type = forms.ChoiceField(
        choices=EmailType.choices,
        label="Tipo de correo",
        widget=forms.Select(attrs={
            'class': 'select select-bordered w-full'
        })
    )


class ContactEmailEditForm(forms.Form):
    email = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={
            'class': 'input input-bordered w-full',
        })
    )
    email_type = forms.ChoiceField(
        choices=EmailType.choices,
        label="Tipo de correo",
        widget=forms.Select(attrs={
            'class': 'select select-bordered w-full'
        })
    )