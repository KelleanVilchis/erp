from django import forms
from .models import *
from django.core import validators


class CreateProviderForm(forms.Form):
    name = forms.CharField(
        label='Nombre',
        max_length=255,
        required=True,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    address = forms.CharField(
        label='Dirección',
        max_length=255,
        required=True,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    phone = forms.CharField(
        label='Teléfono',
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    email = forms.EmailField(
        label='Email',
        max_length=255,
        required=True,
        widget=forms.EmailInput(attrs={'class': 'input w-full'})
    )
    tax_id = forms.CharField(
        label='RFC',
        max_length=20, 
        required=False, 
        widget=forms.TextInput(attrs={'class':'input w-full'}),
        validators=[validators.RegexValidator(regex=r'^[A-ZÑ&]{4}\d{6}[A-Z0-9]{3}$', message='El RFC debe tener 13 dígitos.')]
    )


class EditProviderForm(forms.Form):
    name = forms.CharField(
        label='Nombre',
        max_length=255,
        required=True,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    address = forms.CharField(
        label='Dirección',
        max_length=255,
        required=True,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    phone = forms.CharField(
        label='Teléfono',
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    email = forms.EmailField(
        label='Email',
        max_length=255,
        required=True,
        widget=forms.EmailInput(attrs={'class': 'input w-full'})
    )
    tax_id = forms.CharField(
        label='RFC',
        max_length=20, 
        required=False, 
        widget=forms.TextInput(attrs={'class':'input w-full'}),
        validators=[validators.RegexValidator(regex=r'^[A-ZÑ&]{4}\d{6}[A-Z0-9]{3}$', message='El RFC debe tener 13 dígitos.')]
    )


class CreateContactProviderForm(forms.Form):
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

class EditContactProviderForm(forms.Form):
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


class CreateContactPhoneProviderForm(forms.Form):
    phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'input input-bordered w-full',}),
        label="Teléfono"
    )
    phone_type = forms.ChoiceField(
        choices=PhoneType.choices,
        widget=forms.Select(attrs={'class': 'select select-bordered w-full'}),
        label="Tipo de teléfono"
    )

class EditContactPhoneProviderForm(forms.Form):
    phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'input input-bordered w-full',}),
        label="Teléfono"
    )
    phone_type = forms.ChoiceField(
        choices=PhoneType.choices,
        widget=forms.Select(attrs={'class': 'select select-bordered w-full'}),
        label="Tipo de teléfono"
    )


class CreateContactEmailProviderForm(forms.Form):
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


class EditContactEmailProviderForm(forms.Form):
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