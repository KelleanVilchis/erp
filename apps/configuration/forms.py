from django import forms
from django.core import validators
from .models import *


class CreateConfigurationForm(forms.Form):
    name = forms.CharField(
        label='Nombre',
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    value = forms.CharField(
        label='Valor',
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )




class EditConfigurationForm(forms.Form):
    name = forms.CharField(
        label='Nombre',
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )
    value = forms.CharField(
        label='Valor',
        widget=forms.TextInput(attrs={'class': 'input w-full'})
    )