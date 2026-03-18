from django import forms
from django.core import validators
from .models import UserType
from django.contrib.auth.models import Group, Permission

class LoginForm(forms.Form):
    email = forms.CharField(
        label='Email',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input'})
        )
    password = forms.CharField(
        label='Password',
        max_length=128,
        required=True,
        widget=forms.PasswordInput(attrs={'class':'input'}),
    )

class CreateAccountForm(forms.Form):
    first_name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
        )
    last_name = forms.CharField(
        label='Apellido',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
        )
    email = forms.EmailField(
        label='Email',
        max_length=255, 
        required=True, 
        widget=forms.EmailInput(attrs={'class':'input w-full'})        
    )
    """is_superuser = forms.BooleanField(
        label='Super usuario',
        required=False,
        widget=forms.CheckboxInput(attrs={'class':'checkbox'})
    )
    is_staff = forms.BooleanField(
        label='Staff',
        required=False,
        widget=forms.CheckboxInput(attrs={'class':'checkbox'})
    )
    is_active = forms.BooleanField(
        label='Activo',
        required=False,
        widget=forms.CheckboxInput(attrs={'class':'checkbox'})
    )"""
    user_type = forms.ChoiceField(
        choices=UserType.choices, 
        label="Tipo de Usuario",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )
    password = forms.CharField(
        label='Password',
        max_length=128,
        required=True,
        widget=forms.PasswordInput(attrs={'class':'input w-full'}),
        validators=[validators.MinLengthValidator(8)]
    )
    confirm_password = forms.CharField(
        label='Confirmar Password',
        max_length=128,
        required=True,
        widget=forms.PasswordInput(attrs={'class':'input w-full'}),
        validators=[validators.MinLengthValidator(8)]
    )

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")        
        
        if password != confirm_password:
            self.add_error('confirm_password', "Los passwords no coinciden.")

        return cleaned_data
    
class EditAccountForm(forms.Form):
    first_name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
        )
    last_name = forms.CharField(
        label='Apellido',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input w-full'})
        )
    email = forms.EmailField(
        label='Email',
        max_length=255, 
        required=True, 
        widget=forms.EmailInput(attrs={'class':'input w-full'})        
        )
    """is_superuser = forms.BooleanField(
        label='Super usuario',
        required=False,
        widget=forms.CheckboxInput(attrs={'class':'checkbox'})
    )
    is_staff = forms.BooleanField(
        label='Staff',
        required=False,
        widget=forms.CheckboxInput(attrs={'class':'checkbox'})
    )"""
    is_active = forms.BooleanField(
        label='Activo',
        required=False,
        widget=forms.CheckboxInput(attrs={'class':'checkbox'})
    )
    user_type = forms.ChoiceField(
        choices=UserType.choices, 
        label="Tipo de Usuario",
        widget=forms.Select(attrs={'class': 'input w-full'})
    )

    def __init__(self, *args, **kwargs):
        # Extraemos el usuario desde los kwargs
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # Si no es superusuario, eliminamos el campo del formulario
        if not user or not user.is_superuser:
            self.fields.pop('user_type')
    

class EditProfileForm(forms.Form):
    first_name = forms.CharField(
        label='Nombre',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input'})
        )
    last_name = forms.CharField(
        label='Apellido',
        max_length=255, 
        required=True, 
        widget=forms.TextInput(attrs={'class':'input'})
        )
    email = forms.EmailField(
        label='Email',
        max_length=255, 
        required=True, 
        widget=forms.EmailInput(attrs={'class':'input'})        
        )    

class PasswordChangeForm(forms.Form):
    password = forms.CharField(
        label='Password',
        max_length=128,
        required=True,
        widget=forms.PasswordInput(attrs={'class':'input w-full'}),
        validators=[validators.MinLengthValidator(8)]
    )
    confirm_password = forms.CharField(
        label='Confirmar Password',
        max_length=128,
        required=True,
        widget=forms.PasswordInput(attrs={'class':'input w-full'}),
        validators=[validators.MinLengthValidator(8)]
    )
    user_id = forms.CharField(
        label='',
        max_length=128,
        required=True,
        widget=forms.HiddenInput()
    )

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Los passwords no coinciden.")

        return cleaned_data
    

class AddGroupForm(forms.Form):
    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.none(),
        label='Grupos a agregar',
        widget=forms.CheckboxSelectMultiple
    )

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        # Mostrar solo grupos a los que el usuario NO pertenece
        self.fields['groups'].queryset = Group.objects.exclude(id__in=user.groups.all())


class DeleteGroupForm(forms.Form):
    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.none(),
        label='Grupos a eliminar',
        widget=forms.CheckboxSelectMultiple
    )

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        # Solo mostrar los grupos a los que el usuario YA pertenece
        self.fields['groups'].queryset = user.groups.all()



class AddPermissionForm(forms.Form):
    permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.none(),
        label='Permisos a agregar',
        widget=forms.CheckboxSelectMultiple
    )

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        group_permissions = Permission.objects.filter(group__user=user)
        direct_permissions = user.user_permissions.all()
        all_permissions_user_has = direct_permissions | group_permissions

        qs = Permission.objects.exclude(id__in=all_permissions_user_has)
        self.fields['permissions'].queryset = qs

        # Sobrescribir la forma de mostrar el label
        self.fields['permissions'].label_from_instance = lambda obj: obj.name

        
class DeletePermissionForm(forms.Form):
    permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.none(),
        label='Permisos a eliminar',
        widget=forms.CheckboxSelectMultiple
    )

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        # Solo los permisos directos que ya tiene el usuario
        self.fields['permissions'].queryset = user.user_permissions.all()