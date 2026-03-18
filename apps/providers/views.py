from django.shortcuts import render
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth.mixins import PermissionRequiredMixin
from .forms import *
from django.views import View
from django.db import IntegrityError
from django.http import JsonResponse
from .models import *
from apps.sales.views import get_pagination


class CreateProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.add_provider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request):
        form = CreateProviderForm()
        context = {
            'form': form
        }
        return render(request, 'providers/provider/create.html',context)
    def post(self,request):
        form = CreateProviderForm(request.POST)

        if form.is_valid():
            try:
                provider = Provider.objects.create(
                    name = form.cleaned_data['name'],
                    address = form.cleaned_data['address'],
                    phone = form.cleaned_data['phone'],
                    email = form.cleaned_data['email'],
                    tax_id = form.cleaned_data['tax_id']
                )
                messages.success(request, "Proveedor creado con exito.")
                return redirect('providers:provider-index')
            except IntegrityError:
                messages.error(request, "Ocurrio un error al querer agregar el Proveedor")
        context = {
            'form': form
        }
        return render(request, 'providers/provider/create.html', context)
    

class EditProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.change_provider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request,pk):
        provider = Provider.objects.get(pk=pk)
        form = EditProviderForm(initial={
            'name': provider.name,
            'address': provider.address,
            'phone': provider.phone,
            'email': provider.email,
            'tax_id': provider.tax_id
        })
        context = {
            'form': form,
            'provider': provider
        }
        return render(request, 'providers/provider/edit.html',context)
    def post(self, request, pk):
        provider = Provider.objects.get(pk=pk)
        form = EditProviderForm(request.POST)

        if form.is_valid():
            try:
                provider.name = form.cleaned_data['name']
                provider.address = form.cleaned_data['address']
                provider.phone = form.cleaned_data['phone']
                provider.email = form.cleaned_data['email']
                provider.tax_id = form.cleaned_data['tax_id']
                provider.save()
                messages.success(request, "Informacion de proveedor editada con éxito.")
                return redirect('providers:provider-show', pk=pk)
            except IntegrityError:
                messages.error(request, "Hubo un error al editar la informacion del proveedor.")
        context = {
            'form': form,
            'provider': provider 
        }
        return render(request, 'providers/provider/edit.html',context)
    

class ShowProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.view_provider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request,pk):
        provider = Provider.objects.get(pk=pk)
        contact_providers = ContactProvider.objects.filter(provider=provider)
        pag_obj = get_pagination(contact_providers,request)
        context = {
            'provider': provider,
            'contact_providers': pag_obj
        }
        return render(request, 'providers/provider/show.html',context)
    

class DeleteProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.delete_provider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def post(self, request,pk):
        try:
            provider = Provider.objects.get(pk=pk)
            provider.delete()
            return JsonResponse({'success': 'Proveedor eliminado con éxito.'}, status=200)
        except Provider.DoesNotExist:
            return JsonResponse({'error': 'Proveedor no encontrado.'}, status=404)
        

class ListProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.view_provider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request):
        providers = Provider.objects.all()
        pag_obj = get_pagination(providers,request)
        context = {
            'providers': pag_obj
        }
        return render(request, 'providers/provider/index.html',context)
    


class CreateContactProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.add_contactprovider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request,pk_provider):
        form = CreateContactProviderForm()
        provider = Provider.objects.get(pk=pk_provider)
        context = {
            'form': form,
            'provider': provider
        }
        return render(request, 'providers/contactprovider/create.html', context)
    def post(self, request,pk_provider):
        form = CreateContactProviderForm(request.POST)
        provider = Provider.objects.get(pk=pk_provider)

        if form.is_valid():
            try:
                contact_provider = ContactProvider.objects.create(
                    first_name = form.cleaned_data['first_name'],
                    last_name = form.cleaned_data['last_name'],
                    provider = provider,
                    position = form.cleaned_data['position'],
                    owner = form.cleaned_data['owner'],
                    status = form.cleaned_data['status']
                )
                messages.success(request, "Contacto de proveedor creado con exito.")
                return redirect('providers:provider-show', pk=pk_provider)
            except IntegrityError:
                messages.error(request, "Ya existe un contacto de proveedor con ese nombre.")
        context = {
            'form': form,
            'provider': provider
        }
        return render(request, 'providers/contactprovider/create.html', context)
    

class EditContactProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.change_contactprovider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request, pk_provider):
        contact_provider = ContactProvider.objects.get(pk=pk_provider)
        form = EditContactProviderForm(initial={
            'first_name': contact_provider.first_name,
            'last_name': contact_provider.last_name,
            'provider': contact_provider.provider,
            'position': contact_provider.position,
            'owner': contact_provider.owner,
            'status': contact_provider.status,
        })
        context = {
            'contact_provider': contact_provider,
            'form': form
        }
        return render(request, 'providers/contactprovider/edit.html', context)
    def post(self, request, pk_provider):
        contact_provider = ContactProvider.objects.get(pk=pk_provider)
        form = EditContactProviderForm(request.POST)
        if form.is_valid():
            try:
                contact_provider.first_name = form.cleaned_data['first_name']
                contact_provider.last_name = form.cleaned_data['last_name']
                contact_provider.provider = contact_provider.provider
                contact_provider.position = form.cleaned_data['position']
                contact_provider.owner = form.cleaned_data['owner']
                contact_provider.status = form.cleaned_data['status']
                contact_provider.save()
                messages.success(request, "Informacion de contacto del proveedor editada con éxito.")
                return redirect('providers:provider-show', pk=contact_provider.provider.pk)
            except IntegrityError:
                messages.error(request, "Hubo un error al editar la informacion del contacto del proveedor.")
        context = {
            'form': form,
            'contact_provider': contact_provider 
        }
        return render(request, 'providers/provider/edit.html',context)
    

class ShowContactProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.view_contactprovider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request, pk):
        contact_provider = ContactProvider.objects.get(pk=pk)
        contact_emails = ContactEmailProvider.objects.filter(contact=contact_provider)
        contact_phones = ContactPhoneProvider.objects.filter(contact=contact_provider)
        context = {
            'contact_provider': contact_provider,
            'contact_emails': contact_emails,
            'contact_phones': contact_phones,
        }
        return render(request, 'providers/contactprovider/show.html', context)
    

class DeleteContactProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.delete_contactprovider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def post(self, request,pk):
        try:
            contact_provider = ContactProvider.objects.get(pk=pk)
            contact_provider.delete()
            return JsonResponse({'success': 'Contacto de proveedor eliminado con éxito.'}, status=200)
        except ContactProvider.DoesNotExist:
            return JsonResponse({'error': 'Contacto de proveedor no encontrado.'}, status=404)
        


class CreateContactEmailProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.add_contactemailprovider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request,pk_contactprov):
        form = CreateContactEmailProviderForm()
        contact_provider = ContactProvider.objects.get(pk=pk_contactprov)
        provider = contact_provider.provider
        context = {
            'form': form,
            'contact_provider': contact_provider,
            'provider': provider
        }
        return render(request, 'providers/contactemailprovider/create.html',context)
    def post(self, request,pk_contactprov):
        form = CreateContactEmailProviderForm(request.POST)
        contact_provider = ContactProvider.objects.get(pk=pk_contactprov)
        provider = contact_provider.provider
        if form.is_valid():
            try:
                contactemail_prov = ContactEmailProvider.objects.create(
                    contact = contact_provider,
                    email = form.cleaned_data['email'],
                    email_type = form.cleaned_data['email_type'],
                )
                messages.success(request, "Correo de Contacto de Proveedor creado con exito.")
                return redirect('providers:contactprovider-show', pk=pk_contactprov)
            except IntegrityError:
                messages.error(request, "Ya existe un correo de contacto de proveedor con ese nombre.")
        context = {
            'form': form,
            'contact_provider': contact_provider,
            'provider': provider
        }
        return render(request, 'providers/contactemailprovider/create.html', context)
    

class EditContactEmailProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.change_contactemailprovider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request, pk):
        contactemail_prov = ContactEmailProvider.objects.get(pk=pk)
        form = EditContactEmailProviderForm(initial={
            'email': contactemail_prov.email,
            'email_type': contactemail_prov.email_type,
        })
        context = {
            'form': form,
            'contactemail_prov': contactemail_prov
        }
        return render(request, 'providers/contactemailprovider/edit.html', context)
    def post(self, request, pk):
        contactemail_prov = ContactEmailProvider.objects.get(pk=pk)
        form = EditContactEmailProviderForm(request.POST)

        if form.is_valid():
            try:
                contactemail_prov.email = form.cleaned_data['email']
                contactemail_prov.email_type = form.cleaned_data['email_type']
                contactemail_prov.save()
                messages.success(request, "Correo de Contacto del Proveedor editado con éxito.")
                return redirect('providers:contactprovider-show', pk=contactemail_prov.contact.pk)
            except IntegrityError:
                messages.error(request, "Hubo un error al editar el Correo del Contacto del Proveedor.")
        context = {
            'form': form,
            'contactemail_prov': contactemail_prov 
        }
        return render(request, 'providers/contactemailprovider/edit.html',context)
    

class ShowContactEmailProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.view_contactemailprovider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request, pk):
        contactemail_prov = ContactEmailProvider.objects.get(pk=pk)
        context = {
            'contactemail_prov': contactemail_prov
        }
        return render(request, 'providers/contactemailprovider/show.html', context)
    

class DeleteContactEmailProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.delete_contactemailprovider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def post(self, request, pk):
        try:
            contactemail_prov = ContactEmailProvider.objects.get(pk=pk)
            contactemail_prov.delete()
            return JsonResponse({'success': 'Correo de Contacto de Proveedor eliminado con éxito.'}, status=200)
        except ContactEmailProvider.DoesNotExist:
            return JsonResponse({'error': 'Correo de Contacto de Proveedor no encontrado.'}, status=404)
        

class CreateContactPhoneProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.add_contactphoneprovider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request,pk_contactprov):
        form = CreateContactPhoneProviderForm()
        contact_provider = ContactProvider.objects.get(pk=pk_contactprov)
        provider = contact_provider.provider
        context = {
            'form': form,
            'contact_provider': contact_provider,
            'provider': provider
        }
        return render(request, 'providers/contactphoneprovider/create.html',context)
    def post(self, request,pk_contactprov):
        form = CreateContactPhoneProviderForm(request.POST)
        contact_provider = ContactProvider.objects.get(pk=pk_contactprov)
        provider = contact_provider.provider
        if form.is_valid():
            try:
                contactphone_prov = ContactPhoneProvider.objects.create(
                    contact = contact_provider,
                    phone = form.cleaned_data['phone'],
                    phone_type = form.cleaned_data['phone_type'],
                )
                messages.success(request, "Telefono de Contacto de Proveedor creado con exito.")
                return redirect('providers:contactprovider-show', pk=pk_contactprov)
            except IntegrityError:
                messages.error(request, "Ya existe un telefono de contacto de proveedor con ese nombre.")
        context = {
            'form': form,
            'contact_provider': contact_provider,
            'provider': provider
        }
        return render(request, 'providers/contactphoneprovider/create.html', context)
    

class EditContactPhoneProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.change_contactphoneprovider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request, pk):
        contactphone_prov = ContactPhoneProvider.objects.get(pk=pk)
        form = EditContactPhoneProviderForm(initial={
            'phone': contactphone_prov.phone,
            'phone_type': contactphone_prov.phone_type,
        })
        context = {
            'form': form,
            'contactphone_prov': contactphone_prov
        }
        return render(request, 'providers/contactphoneprovider/edit.html', context)
    def post(self, request, pk):
        contactphone_prov = ContactPhoneProvider.objects.get(pk=pk)
        form = EditContactPhoneProviderForm(request.POST)

        if form.is_valid():
            try:
                contactphone_prov.phone = form.cleaned_data['phone']
                contactphone_prov.phone_type = form.cleaned_data['phone_type']
                contactphone_prov.save()
                messages.success(request, "Telefono de Contacto del Proveedor editado con éxito.")
                return redirect('providers:contactprovider-show', pk=contactphone_prov.contact.pk)
            except IntegrityError:
                messages.error(request, "Hubo un error al editar el Telefono del Contacto del Proveedor.")
        context = {
            'form': form,
            'contactphone_prov': contactphone_prov 
        }
        return render(request, 'providers/contactphoneprovider/edit.html',context)
    

class ShowContactPhoneProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.view_contactphoneprovider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def get(self, request, pk):
        contactphone_prov = ContactPhoneProvider.objects.get(pk=pk)
        context = {
            'contactphone_prov': contactphone_prov
        }
        return render(request, 'providers/contactphoneprovider/show.html', context)
    

class DeleteContactPhoneProviderView(PermissionRequiredMixin, View):
    permission_required = 'providers.delete_contactphoneprovider'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('providers:provider-index')
    
    def post(self, request, pk):
        try:
            contactphone_prov = ContactPhoneProvider.objects.get(pk=pk)
            contactphone_prov.delete()
            return JsonResponse({'success': 'Telefono de Contacto de Proveedor eliminado con éxito.'}, status=200)
        except ContactPhoneProvider.DoesNotExist:
            return JsonResponse({'error': 'Telefono de Contacto de Proveedor no encontrado.'}, status=404)