from django.shortcuts import render, get_object_or_404
from django.contrib.auth.backends import BaseBackend
from django.views import View
from .forms import LoginForm, CreateAccountForm, EditAccountForm, PasswordChangeForm, EditProfileForm, AddGroupForm, DeleteGroupForm, AddPermissionForm, DeletePermissionForm
from .models import AppUser
from apps.catalogs.models import *
from apps.crm.models import *
from apps.providers.models import *
from apps.sales.models import *
from django.contrib.auth import login
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth import logout as auth_logout
from django.http import JsonResponse
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.utils import IntegrityError
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.http import JsonResponse
import json
from apps.sales.views import get_pagination

class AppUserListView(PermissionRequiredMixin,View):
    permission_required = 'accounts.view_appuser'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request,pk):
        try:
            users = AppUser.objects.all()
            user = AppUser.objects.get(pk=pk)
            if request.user.user_type == 'ADM':
                page_obj = get_pagination(users,request)
                context = {
                    'accounts': page_obj,
                    'account': user
                }
                return render(request, 'accounts/index.html', context)
            elif request.user.user_type == 'VND':
                if request.user.id == pk:
                    context = {
                        'account': user
                    }
                    return render(request, 'accounts/index.html', context)
                return redirect('main_index')

            context = {
                'accounts': users,
                'account': user
            }
            return render(request, 'accounts/index.html', context)
        except IntegrityError:
            return redirect('main_index')

def logout(request):    
    auth_logout(request)
    
    return redirect('accounts:login')


class AppUserBackend(BaseBackend):
    def authenticate(self, request, email=None, password=None, **kwargs):
        if email is None or password is None:
            return None
        try:
            user = AppUser.objects.get(email=email)
        except AppUser.DoesNotExist:
            return None

        if user.check_password(password):
            return user
        return None

    def get_user(self, user_id):
        try:
            user = AppUser.objects.get(id=user_id)
        except AppUser.DoesNotExist:
            return None
        return user

class LoginView(View):
    def get(self, request):

        form = LoginForm()

        context = {
            'form': form
        }

        return render(request, 'accounts/login.html',context)

    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            user = AppUserBackend().authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                next_url = request.GET.get('next', 'main_index')
                return redirect(next_url)
            else:
                messages.error(request,'Email o password incorrecto.')
                return render(request, 'accounts/login.html', {'form': form})
        else:
            return render(request, 'accounts/login.html', {'form': form})
        

class EditAccountView(PermissionRequiredMixin,View):
    permission_required = 'accounts.change_appuser'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        try:
            if request.user.user_type == 'ADM':
                user = AppUser.objects.get(id=pk)
            elif request.user.user_type == 'VND':
                if request.user.id == pk:
                    user = AppUser.objects.get(pk=request.user.id)
                else: return redirect('main_index')
            form = EditAccountForm(initial={
                'first_name': user.first_name,
                'last_name': user.last_name,
                'email': user.email,
                'is_superuser': user.is_superuser,
                'is_staff': user.is_staff,
                'is_active': user.is_active,
                'user_type': user.user_type
            }, user=request.user)  
            form_password = PasswordChangeForm(initial={
                'user_id': user.id
            })
            context = {
                'form': form,
                'form_password': form_password,
                'account': user                
            }
            return render(request, 'accounts/edit.html', context)
        except AppUser.DoesNotExist:
            messages.error(request, 'Usario no encontrado.')
            return redirect('accounts:index', pk=pk)

    def post(self, request, pk):
        try:
            user = AppUser.objects.get(id=pk)
            form = EditAccountForm(request.POST, user=request.user)            
            
            if form.is_valid():
                user.first_name = form.cleaned_data.get('first_name')
                user.last_name = form.cleaned_data.get('last_name')
                user.email = form.cleaned_data.get('email')
                user.is_active = form.cleaned_data.get('is_active')
                if user.user_type == 'ADM': user.user_type = form.cleaned_data.get('user_type')
                else: user.user_type = user.user_type
                user.save()
                messages.success(request, 'Usuario actualizado.')
                return redirect('accounts:index', pk=pk)
            else:
                form_password = PasswordChangeForm(initial={
                'user_id': user.id})

                context = {
                    'form': form,
                    'form_password': form_password,
                    'account': user
                }
                return render(request, 'accounts/edit.html', context)
        except AppUser.DoesNotExist:
            messages.success(request, 'Usario no encontrado.')
            return redirect('accounts:index')        
        except IntegrityError:
            messages.error(request, 'Error al actualizar el usuario, puede ser que el correo ya exista.')
            return redirect('accounts:edit', pk=pk)
        
def permissions_to_list(queryset):
    return [
        {
            'id': perm.id,
            'name': perm.name,
            'codename': perm.codename
        }
        for perm in queryset
    ]

class ShowAccountView(View):
    def dispatch(self, request, *args, **kwargs):
        if request.user.user_type != 'ADM':
            messages.error(request, "Acceso restringido a administradores.")
            return redirect('main_index')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, pk):
        user = get_object_or_404(AppUser, pk=pk)
        if request.user.user_type != 'ADM':
            return redirect('main_index')

        groups = user.groups.all()
        group_permissions = Permission.objects.filter(group__in=groups)
        group_permissions_ids = group_permissions.values_list('id', flat=True)
        unique_permissions = user.user_permissions.exclude(pk__in=group_permissions_ids)
        user_permissions_ids = user.user_permissions.values_list('id', flat=True)
        all_user_permission_ids = set(list(group_permissions_ids) + list(user_permissions_ids))

        crm_organization = ContentType.objects.get_for_model(Organization)
        crm_company = ContentType.objects.get_for_model(Company)
        crm_contact = ContentType.objects.get_for_model(Contact)
        crm_contactemail = ContentType.objects.get_for_model(ContactEmail)
        crm_contactphone = ContentType.objects.get_for_model(ContactPhone)

        permissions_organization = Permission.objects.filter(content_type=crm_organization)
        permissions_company = Permission.objects.filter(content_type=crm_company)
        permissions_contact = Permission.objects.filter(content_type=crm_contact)
        permissions_contactemail = Permission.objects.filter(content_type=crm_contactemail)
        permissions_contactphone = Permission.objects.filter(content_type=crm_contactphone)

        catalogs_iva = ContentType.objects.get_for_model(Iva)
        catalogs_currency = ContentType.objects.get_for_model(Currency)
        catalogs_satcode = ContentType.objects.get_for_model(SatCode)
        catalogs_satunity = ContentType.objects.get_for_model(SatUnity)
        catalogs_productcategory = ContentType.objects.get_for_model(ProductCategory)
        catalogs_product = ContentType.objects.get_for_model(Product)

        permissions_iva = Permission.objects.filter(content_type=catalogs_iva)
        permissions_currency = Permission.objects.filter(content_type=catalogs_currency)
        permissions_satcode = Permission.objects.filter(content_type=catalogs_satcode)
        permissions_satunity = Permission.objects.filter(content_type=catalogs_satunity)
        permissions_product = Permission.objects.filter(content_type=catalogs_product)
        permissions_productcategory = Permission.objects.filter(content_type=catalogs_productcategory)

        sales_quote = ContentType.objects.get_for_model(Quote)
        sales_quoteitem = ContentType.objects.get_for_model(QuoteItem)

        permissions_quote = Permission.objects.filter(content_type=sales_quote)
        permissions_quoteitem = Permission.objects.filter(content_type=sales_quoteitem)

        providers_provider = ContentType.objects.get_for_model(Provider)
        providers_contactprovider = ContentType.objects.get_for_model(ContactProvider)
        providers_contactemailprovider = ContentType.objects.get_for_model(ContactEmailProvider)
        providers_contactphoneprovider = ContentType.objects.get_for_model(ContactPhoneProvider)

        permissions_provider = Permission.objects.filter(content_type=providers_provider)
        permissions_contactprovider = Permission.objects.filter(content_type=providers_contactprovider)
        permissions_contactemailprovider = Permission.objects.filter(content_type=providers_contactemailprovider)
        permissions_contactphoneprovider = Permission.objects.filter(content_type=providers_contactphoneprovider)

        sections = {
            'Catalogos': {
                'IVA': permissions_to_list(permissions_iva),
                'Currency': permissions_to_list(permissions_currency),
                'Codigos SAT': permissions_to_list(permissions_satcode),
                'Unidades SAT': permissions_to_list(permissions_satunity),
                'Categoria de Productos': permissions_to_list(permissions_productcategory),
                'Productos': permissions_to_list(permissions_product),
            },
            'Crm': {
                'Organization': permissions_to_list(permissions_organization),
                'Company': permissions_to_list(permissions_company),
                'Contact': permissions_to_list(permissions_contact),
                'ContactPhone': permissions_to_list(permissions_contactphone),
                'ContactEmail': permissions_to_list(permissions_contactemail),
            },
            'Proveedores': {
                'Provider': permissions_to_list(permissions_provider),
                'ContactProvider': permissions_to_list(permissions_contactprovider),
                'ContactPhoneProvider': permissions_to_list(permissions_contactphoneprovider),
                'ContactEmailProvider': permissions_to_list(permissions_contactemailprovider)
            },
            'Ventas': {
                'Quote': permissions_to_list(permissions_quote),
                'QuoteItem': permissions_to_list(permissions_quoteitem),
            }
        }
        context = {
            'account': user,
            'groups': groups,
            'permissions': unique_permissions,
            'sections': sections,
            'all_user_permissions': all_user_permission_ids, 
        }
        return render(request, 'accounts/show.html', context)
    def post(self, request, pk):
        if not request.user.user_type == 'ADM':
            return JsonResponse({'error': 'No autorizado'}, status=403)

        user = get_object_or_404(AppUser, pk=pk)
        if request.content_type == 'application/json':
            try:
                data = json.loads(request.body)
            except json.JSONDecodeError:
                return JsonResponse({'error': 'JSON inválido'}, status=400)

            if data.get('action') == 'save_permissions':
                # Lista de IDs seleccionados
                selected_permissions = data.get('permissions', [])
                user.user_permissions.clear()
                from django.contrib.auth.models import Permission
                for perm_id in selected_permissions:
                    try:
                        perm = Permission.objects.get(pk=perm_id)
                        user.user_permissions.add(perm)
                    except Permission.DoesNotExist:
                        continue

                return JsonResponse({'message': 'Permisos actualizados correctamente'})
        perm_id = request.POST.get('perm_id')
        action = request.POST.get('action')
        if not perm_id or action not in ['add', 'remove']:
            return JsonResponse({'error': 'Parámetros inválidos'}, status=400)
        try:
            permission = Permission.objects.get(pk=perm_id)
        except Permission.DoesNotExist:
            return JsonResponse({'error': 'Permiso no encontrado'}, status=404)
        if action == 'add':
            user.user_permissions.add(permission)
            message = f'Permiso "{permission.name}" agregado.'
        else:
            user.user_permissions.remove(permission)
            message = f'Permiso "{permission.name}" removido.'

        return JsonResponse({'message': message})

    

class AddGroupAccountView(PermissionRequiredMixin,View):
    permission_required = 'accounts.view_appuser'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')

    def dispatch(self, request, *args, **kwargs):
        if request.user.user_type != 'ADM':
            messages.error(request, "Acceso restringido a administradores.")
            return redirect('main_index')
        return super().dispatch(request, *args, **kwargs)
    def get(self, request, pk):
        user = get_object_or_404(AppUser, pk=pk)
        form = AddGroupForm(user=user)
        context = {
            'form': form,
            'user': user,
        }
        return render(request, 'accounts/add-group.html', context)
    def post(self, request, pk):
        user = get_object_or_404(AppUser, pk=pk)
        form = AddGroupForm(request.POST, user=user)

        if form.is_valid():
            try:
                groups = form.cleaned_data['groups']
                user.groups.add(*groups)
                messages.success(request, 'Grupos agregados correctamente.')
            except IntegrityError:
                messages.error(request, 'Error al agregar grupo(s) al usuario.')

            return redirect('accounts:show', pk=pk)
        
        context = {
            'form': form,
            'user': user,
        }
        return render(request, 'accounts/add-group.html', context)
    


class DeleteGroupAccountView(PermissionRequiredMixin, View):
    permission_required = 'accounts.puede_eliminar_grupos'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')

    def post(self, request, pk, group_id):
        user = get_object_or_404(AppUser, pk=pk)
        group = get_object_or_404(Group, pk=group_id)
        try:
            user.groups.remove(group)
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

    

class AddPermissionAccountView(PermissionRequiredMixin, View):
    permission_required = 'accounts.puede_agregar_permisos'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')

    def get(self, request, pk):
        user = get_object_or_404(AppUser, pk=pk)
        form = AddPermissionForm(user=user)
        context = {
            'form': form,
            'user': user,
        }
        return render(request, 'accounts/add-permission.html', context)

    def post(self, request, pk):
        user = get_object_or_404(AppUser, pk=pk)
        form = AddPermissionForm(request.POST, user=user)

        if form.is_valid():
            try:
                permissions = form.cleaned_data['permissions']
                user.user_permissions.add(*permissions)
                messages.success(request, 'Permisos agregados correctamente.')
            except IntegrityError:
                messages.error(request, 'Error al agregar permiso(s) al usuario.')

            return redirect('accounts:show', pk=pk)

        context = {
            'form': form,
            'user': user,
        }
        return render(request, 'accounts/add-permission.html', context)


class DeletePermissionAccountView(PermissionRequiredMixin, View):
    permission_required = 'accounts.puede_eliminar_permisos'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')

    def post(self, request, pk, permission_pk):
        user = get_object_or_404(AppUser, pk=pk)
        permission = Permission.objects.get(pk=permission_pk)
        if permission not in user.user_permissions.all():
            return JsonResponse({'error': 'El usuario no tiene asignado este permiso.'}, status=400)
        try:
            print("pepe")
            user.user_permissions.remove(permission)
            return JsonResponse({'success': True})
        except Exception as e:
            print(f"Error eliminando permiso: {e}")
            return JsonResponse({'error': f'Error al eliminar el permiso: {str(e)}'}, status=400)


    

class CreateAccountView(PermissionRequiredMixin,View):
    permission_required = 'accounts.add_appuser'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        form = CreateAccountForm()

        context = {
            'form': form
        }

        return render(request, 'accounts/create.html', context)

    def post(self, request, pk):
        form = CreateAccountForm(request.POST or None)
        if form.is_valid():
            user = AppUser()
            user.first_name = form.cleaned_data.get('first_name')
            user.last_name = form.cleaned_data.get('last_name')
            user.email = form.cleaned_data.get('email')
            user.is_active = True
            user.user_type = form.cleaned_data.get('user_type')
            password = form.cleaned_data.get('password')
            confirm_password = form.cleaned_data.get('confirm_password')
            
            if password and confirm_password and password == confirm_password:
                user.set_password(password)

            user.save()

            if user.user_type == 'VND':
                grupo = Group.objects.get(name='Vendedores')
                user.groups.add(grupo)
            elif user.user_type == "ADM":
                grupo = Group.objects.get(name='Administradores')
                user.groups.add(grupo)
                
            messages.success(request, 'Usuario creado.')
            return redirect('accounts:index', pk=pk)
        else:
            form.data = form.data.copy()
            form.data['password'] = ''            
            form.data['confirm_password'] = ''

            context = {
                'form': form
            }
            return render(request, 'accounts/create.html', context)

class ChangePasswordView(LoginRequiredMixin,View):
    def post(self,request):
        form = PasswordChangeForm(request.POST)

        if form.is_valid():
            user_id = form.cleaned_data.get('user_id')
            password = form.cleaned_data.get('password')
            confirm_password = form.cleaned_data.get('confirm_password')            
            
            user = AppUser.objects.get(id=user_id)

            if password and confirm_password and password == confirm_password:
                user.set_password(password)
                user.save()
                messages.success(request, 'Password actualizado.')
                return redirect('accounts:index')
            else:
                messages.error(request, 'Los passwords no coinciden.')
                return redirect('accounts:edit', pk=user_id)
        else:
            user_id = request.POST.get('user_id')
            user = AppUser.objects.get(id=user_id)

            form_account = EditAccountForm(initial={
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email,
            'is_superuser': user.is_superuser,
            'is_staff': user.is_staff,
            'is_active': user.is_active
            })

            context = {
                'form': form_account,
                'form_password': form,
                'account': user
            }

            return render(request, 'accounts/edit.html', context)

class DeleteAccountView(PermissionRequiredMixin, View):
    permission_required = 'accounts.delete_appuser'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')

    def post(self, request, pk):
        user = get_object_or_404(AppUser, pk=pk)
        try:
            user.delete()
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'error': 'Error al eliminar el usuario.'}, status=400)

    
class ProfileView(LoginRequiredMixin,View):
    def get(self, request):
        user = request.user

        form = EditProfileForm(initial={
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email
        })

        context = {
            'account': user,
            'form': form
        }

        return render(request, 'accounts/profile.html', context)

    def post(self, request):
        user = request.user
        form = CreateAccountForm(request.POST)
        if form.is_valid():
            user.first_name = form.cleaned_data.get('first_name')
            user.last_name = form.cleaned_data.get('last_name')
            user.email = form.cleaned_data.get('email')            
            password = form.cleaned_data.get('password')
            confirm_password = form.cleaned_data.get('confirm_password')
            
            if password and confirm_password and password == confirm_password:
                user.set_password(password)

            user.save()
            messages.success(request, 'Usuario actualizado.')
            return redirect('accounts:profile')
        else:
            context = {
                'form': form,
                'account': user
            }
            return render(request, 'accounts/profile.html', context)
