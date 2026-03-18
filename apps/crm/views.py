from django.shortcuts import render
from django.contrib import messages
from django.shortcuts import redirect
from wd3erp.mixins import SuperUserRequiredMixin
from django.views import View
from django.db import IntegrityError
from django.http import JsonResponse
from .models import *
from .forms import *
from django.urls import reverse
from django.contrib.auth.mixins import PermissionRequiredMixin
from apps.sales.views import get_pagination


class CrmListOrganizationView(PermissionRequiredMixin, View):
    permission_required = 'crm.view_organization'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request):
        organizations = Organization.objects.all()
        pag_obj = get_pagination(organizations,request)
        context = {
            'organizations': pag_obj
        }
        return render(request, 'crm/organization/index.html', context)
    
    
class CrmCreateOrganizationView(PermissionRequiredMixin, View):
    permission_required = 'crm.add_organization'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    def get(self, request):
        form = OrganizationCreateForm()
        context = {
            'form': form
        }
        return render(request, 'crm/organization/create.html', context)
    
    def post(self, request):
        form = OrganizationCreateForm(request.POST)
        
        if form.is_valid():
            try:
                organization = Organization.objects.create(
                    name=form.cleaned_data['name'],
                    address=form.cleaned_data['address'],
                    phone=form.cleaned_data['phone'],
                    email=form.cleaned_data['email'],
                    website=form.cleaned_data['website'],
                    tax_id=form.cleaned_data['tax_id']
                )
                messages.success(request, "Organización creada con éxito.")
                return redirect('crm:organization-index')
            except IntegrityError:
                messages.error(request, "Ya existe una organización con ese nombre o RFC.")
        
        context = {
            'form': form
        }
        return render(request, 'crm/organization/create.html', context)
    
    
class CrmEditOrganizationView(PermissionRequiredMixin, View):
    permission_required = 'crm.change_organization'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        organization = Organization.objects.get(pk=pk)
        form = OrganizationEditForm(initial={
            'name': organization.name,
            'address': organization.address,
            'phone': organization.phone,
            'email': organization.email,
            'website': organization.website,
            'tax_id': organization.tax_id
        })
        context = {
            'form': form,
            'organization': organization
        }
        return render(request, 'crm/organization/edit.html', context)
    
    def post(self, request, pk):
        organization = Organization.objects.get(pk=pk)
        form = OrganizationEditForm(request.POST)
        
        if form.is_valid():
            try:
                organization.name = form.cleaned_data['name']
                organization.address = form.cleaned_data['address']
                organization.phone = form.cleaned_data['phone']
                organization.email = form.cleaned_data['email']
                organization.website = form.cleaned_data['website']
                organization.tax_id = form.cleaned_data['tax_id']
                organization.save()
                messages.success(request, "Organización actualizada con éxito.")
                return redirect('crm:organization-index')
            except IntegrityError:
                messages.error(request, "Ya existe una organización con ese nombre o RFC.")
        
        context = {
            'form': form,
            'organization': organization
        }
        return render(request, 'crm/organization/edit.html', context)
    
class CrmDeleteOrganizationView(PermissionRequiredMixin, View):
    permission_required = 'crm.delete_organization'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def post(self, request, pk):
        try:
            organization = Organization.objects.get(pk=pk)       
        
            if organization.selected:                
                return JsonResponse({'error': 'No puedes eliminar una organización seleccionada.'}, status=400)
            else:
                organization.delete()
                return JsonResponse({'error': 'Organización eliminada con éxito.'}, status=200)                
                
        except Organization.DoesNotExist:
            return JsonResponse({'error': 'Organización no encontrada.'}, status=400)
        
        #return redirect('crm:organization-index')
    
class CrmSelectOrganizationView(PermissionRequiredMixin, View):
    permission_required = 'crm.select_organization'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        try:
            organization = Organization.objects.get(pk=pk)
            organization.selected = True
            organization.save()
            messages.success(request, "Organización seleccionada con éxito.")
        except Organization.DoesNotExist:
            messages.error(request, "Organización no encontrada.")
        
        return redirect('crm:organization-index')
    
class CrmShowOrganizationView(PermissionRequiredMixin, View):
    permission_required = 'crm.view_organization'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        try:
            organization = Organization.objects.get(pk=pk)
            context = {
                'organization': organization
            }
            return render(request, 'crm/organization/show.html', context)
        except Organization.DoesNotExist:
            messages.error(request, "Organización no encontrada.")
            return redirect('crm:organization-index')




class CrmListCompanyView(PermissionRequiredMixin, View):
    permission_required = 'crm.view_company'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request):
        organization = Organization.objects.filter(selected=True).first()
        companys = Company.objects.filter(organization=organization)
        pag_obj = get_pagination(companys,request)
        context = {
            'companys': pag_obj
        }
        return render(request, 'crm/company/index.html', context)


class CrmCreateCompanyView(PermissionRequiredMixin, View):
    permission_required = 'crm.add_company'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self,request):
        form = CompanyCreateForm()
        context = {
            'form': form
        }
        return render(request,'crm/company/create.html', context)
    def post(self, request):
        form = CompanyCreateForm(request.POST)
        selected_org = Organization.objects.filter(selected=True).first()
        if form.is_valid():
            try:
                tax_id = form.cleaned_data['tax_id'] if form.cleaned_data['tax_id'] else None
                company = Company.objects.create(
                    name=form.cleaned_data['name'],
                    address=form.cleaned_data['address'],
                    organization=selected_org,
                    phone=form.cleaned_data['phone'],
                    email=form.cleaned_data['email'],
                    website=form.cleaned_data['website'],
                    tax_id=tax_id
                )
                messages.success(request, "Compañia creada con éxito.")
                return redirect('crm:company-index')
            except IntegrityError:
                messages.error(request, "Ya existe una compañia con ese nombre o RFC.")
        
        context = {
            'form': form
        }
        return render(request, 'crm/company/create.html', context)
    

class CrmEditCompanyView(PermissionRequiredMixin, View):
    permission_required = 'crm.change_company'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        company = Company.objects.get(pk=pk)
        form = CompanyEditForm(initial={
            'name': company.name,
            'organization': company.organization,
            'address': company.address,
            'phone': company.phone,
            'email': company.email,
            'website': company.website,
            'tax_id': company.tax_id
        })
        context = {
            'form': form,
            'company': company
        }
        return render(request, 'crm/company/edit.html', context)
    
    def post(self, request, pk):
        company = Company.objects.get(pk=pk)
        form = CompanyEditForm(request.POST)
        
        if form.is_valid():
            try:
                company.name = form.cleaned_data['name']
                company.address = form.cleaned_data['address']
                company.phone = form.cleaned_data['phone']
                company.email = form.cleaned_data['email']
                company.website = form.cleaned_data['website']
                company.tax_id = form.cleaned_data['tax_id']
                company.save()
                messages.success(request, "Compañia actualizada con éxito.")
                return redirect('crm:company-index')
            except IntegrityError:
                messages.error(request, "Ya existe una compañia con ese nombre o RFC.")
        
        context = {
            'form': form,
            'company': company
        }
        return render(request, 'crm/company/edit.html', context)
    

class CrmDeleteCompanyView(PermissionRequiredMixin, View):
    permission_required = 'crm.delete_company'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def post(self, request, pk):
        try:
            company = Company.objects.get(pk=pk)       

            company.delete()
            return JsonResponse({'error': 'Compañia eliminada con éxito.'}, status=200)                
            
        except Company.DoesNotExist:
            return JsonResponse({'error': 'Compañia no encontrada.'}, status=400)
        

class CrmShowCompanyView(PermissionRequiredMixin, View):
    permission_required = 'crm.view_company'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        try:
            company = Company.objects.get(pk=pk)
            contacts = Contact.objects.filter(company=company)
            pag_obj = get_pagination(contacts,request)
            context = {
                'company': company,
                'contacts': pag_obj
            }
            return render(request, 'crm/company/show.html', context)
        except Company.DoesNotExist:
            messages.error(request, "Compañia no encontrada.")
            return redirect('crm:company-index')
        


class CrmCreateContactView(PermissionRequiredMixin, View):
    permission_required = 'crm.add_contact'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request,pk):
        form = ContactCreateForm()
        company = Company.objects.get(pk=pk)
        context = {
            'form': form,
            'company': company
        }
        return render(request, 'crm/contact/create.html', context)
    def post(self, request, pk):
        form = ContactCreateForm(request.POST)
        company = Company.objects.get(pk=pk)
        if form.is_valid():
            try:
                contact = Contact.objects.create(
                    first_name = form.cleaned_data['first_name'],
                    last_name = form.cleaned_data['last_name'],
                    company = company,
                    position = form.cleaned_data['position'],
                    owner = form.cleaned_data['owner'],
                    status = form.cleaned_data['status']
                )
                messages.success(request, "Contacto creado con éxito.")
                return redirect('crm:contact-show', pk=contact.pk)
            except IntegrityError:
                messages.error(request, "Ocurrió un error al guardar el contacto. Verifica que no haya datos duplicados o inválidos.")


class CrmEditContactView(PermissionRequiredMixin, View):
    permission_required = 'crm.change_contact'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        contact = Contact.objects.get(pk=pk)
        form = ContactEditForm(initial={
            'first_name': contact.first_name,
            'last_name': contact.last_name,
            'company': contact.company,
            'position': contact.position,
            'owner': contact.owner,
            'status': contact.status
        })
        context = {
            'form': form,
            'contact': contact
        }
        return render(request, 'crm/contact/edit.html', context)
    def post(self, request, pk):
        contact = Contact.objects.get(pk=pk)
        form = ContactEditForm(request.POST)

        if form.is_valid():
            try:
                contact.first_name = form.cleaned_data['first_name']
                contact.last_name = form.cleaned_data['last_name']
                contact.company = form.cleaned_data['company']
                contact.position = form.cleaned_data['position']
                contact.owner = form.cleaned_data['owner']
                contact.status = form.cleaned_data['status']
                contact.save()
                messages.success(request, "Contacto actualizado con éxito.")
                return redirect(reverse('crm:company-show', kwargs={'pk': contact.company.pk}))
            except IntegrityError:
                messages.error(request, 'Ocurrió un error al actualizar los datos de el contacto. Verifica que no haya datos duplicados o inválidos.')
        context = {
            'form': form,
            'contact': contact
        }
        return render(request, 'crm/contact/edit.html', context)


class CrmListContactView(PermissionRequiredMixin, View):
    permission_required = 'crm.view_contact'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request):
        contacts = Contact.objects.all()
        context = {
            'contacts' :contacts
        }
        return render(request, 'crm/contact/index.html', context)
    

class CrmShowContactView(PermissionRequiredMixin, View):
    permission_required = 'crm.view_contact'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        contact = Contact.objects.get(pk=pk)
        company = Company.objects.get(id=contact.company.id)
        contacts_emails = ContactEmail.objects.filter(contact=contact)
        contact_phones = ContactPhone.objects.filter(contact=contact)
        context = {
            'contact': contact,
            'contact_emails': contacts_emails,
            'contact_phones': contact_phones,
            'company': company
        }
        return render(request, 'crm/contact/show.html', context)


class CrmDeleteContactView(PermissionRequiredMixin, View):
    permission_required = 'crm.delete_contact'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def post(self, request, pk):
        try:
            contact = Contact.objects.get(pk=pk)
            company_pk = contact.company.pk 
            contact.delete()
            return JsonResponse({
                'success': 'Contacto eliminado con éxito.',
                'redirect_url': reverse('crm:company-show', args=[company_pk])
            }, status=200)

        except Contact.DoesNotExist:
            return JsonResponse({'error': 'Contacto no encontrado.'}, status=404)



class CrmCreateContactPhoneView(PermissionRequiredMixin, View):
    permission_required = 'crm.add_contactphone'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request,pk_contact):
        form = ContactPhoneCreateForm()
        contact = Contact.objects.get(pk=pk_contact)
        context = {
            'form': form,
            'contact': contact
        }
        return render(request, 'crm/contactphone/create.html', context)
    def post(self, request,pk_contact):
        form = ContactPhoneCreateForm(request.POST)
        contact = Contact.objects.get(pk=pk_contact)
        if form.is_valid():
            try:
                contact_phone = ContactPhone.objects.create(
                    contact = contact,
                    phone = form.cleaned_data['phone'],
                    phone_type = form.cleaned_data['phone_type']
                )
                messages.success(request, "Telefono de contacto creado con éxito.")
                return redirect(reverse('crm:contact-show', kwargs={'pk': contact.pk}))
            except IntegrityError:
                messages.success(request, "Telefono de contacto creado con éxito.")


class CrmEditContactPhoneView(PermissionRequiredMixin, View):
    permission_required = 'crm.change_contactphone'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        contact_phone = ContactPhone.objects.get(pk=pk)
        form = ContactPhoneEditForm(initial={
            'phone': contact_phone.phone,
            'phone_type': contact_phone.phone_type
        })
        context = {
            'contact_phone': contact_phone,
            'form': form,
            'pk_contact': contact_phone.contact.pk,  # <-- agrega esto
        }
        return render(request, 'crm/contactphone/edit.html', context)
    def post(self, request, pk):
        contact_phone = ContactPhone.objects.get(pk=pk)
        form = ContactPhoneEditForm(request.POST)

        if form.is_valid():
            try:
                contact_phone.phone = form.cleaned_data['phone']
                contact_phone.phone_type = form.cleaned_data['phone_type']
                contact_phone.save()
                messages.success(request, "Telefono de contacto actualizado con éxito.")
                return redirect('crm:contact-show', pk=contact_phone.contact.pk)
            except IntegrityError:
                messages.error(request, 'Ocurrió un error al actualizar los datos de el telefono de contacto. Verifica que no haya datos duplicados o inválidos.')


class CrmDeleteContactPhoneView(PermissionRequiredMixin, View):
    permission_required = 'crm.delete_contactphone'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def post(self, request, pk):
        try:
            contact_phone = ContactPhone.objects.get(pk=pk)       
            contact_pk = contact_phone.contact.pk  # Guardamos el contacto
            contact_phone.delete()
            return JsonResponse({
                'success': 'Teléfono de contacto eliminado con éxito.',
                'redirect_url': f'/crm/contact/show/{contact_pk}/'  # Aquí va la redirección
            }, status=200)
        except ContactPhone.DoesNotExist:
            return JsonResponse({'error': 'Telefono de contacto no encontrado.'}, status=400)


class CrmShowContactPhoneView(PermissionRequiredMixin, View):
    permission_required = 'crm.view_contactphone'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        contact_phone = ContactPhone.objects.get(pk=pk)
        context = {
            'contact_phone': contact_phone
        }
        return render(request, 'crm/contactphone/show.html',context)


class CrmListContactPhoneView(PermissionRequiredMixin, View):
    permission_required = 'crm.view_contactphone'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request,pk_contact):
        contact_phones = ContactPhone.objects.all()
        context = {
            'contact_phones': contact_phones,
            'contact': Contact.objects.get(pk=pk_contact)
        }
        return render(request, 'crm/contactphone/index.html', context)



class CrmCreateContactEmailView(PermissionRequiredMixin, View):
    permission_required = 'crm.add_contactemail'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request,pk_contact):
        form = ContactEmailCreateForm()
        contact = Contact.objects.get(pk=pk_contact)
        context = {
            'form': form,
            'contact': contact
        }
        return render(request, 'crm/contactemail/create.html', context)
    def post(self, request,pk_contact):
        contact = Contact.objects.get(pk=pk_contact)
        form = ContactEmailCreateForm(request.POST)
        if form.is_valid():
            try:
                contact_email = ContactEmail.objects.create(
                    contact=contact,
                    email = form.cleaned_data['email'],
                    email_type = form.cleaned_data['email_type']
                )
                messages.success(request, "Correo de contacto creado con éxito.")
                return redirect(reverse('crm:contact-show', kwargs={'pk': pk_contact}))
            except IntegrityError:
                messages.success(request, "Correo de contacto creado con éxito.")

            
class CrmEditContactEmailView(PermissionRequiredMixin, View):
    permission_required = 'crm.change_contactemail'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk_contact):
        contact_email = ContactEmail.objects.get(pk=pk_contact)
        form = ContactEmailEditForm(initial={
            'email': contact_email.email,
            'email_type': contact_email.email_type
        })
        context = {
            'contact_email': contact_email,
            'form': form
        }
        return render(request, 'crm/contactemail/edit.html', context)
    def post(self, request, pk_contact):
        contact_email = ContactEmail.objects.get(pk=pk_contact)
        form = ContactEmailEditForm(request.POST)
        if form.is_valid():
            try:
                contact_email.email = form.cleaned_data['email']
                contact_email.email_type = form.cleaned_data['email_type']
                contact_email.save()
                messages.success(request, "Correo de contacto actualizado con éxito.")
                return redirect(reverse('crm:contact-show', kwargs={'pk': contact_email.contact.id}))
            except IntegrityError:
                messages.error(request, 'Ocurrió un error al actualizar los datos de el correo de contacto. Verifica que no haya datos duplicados o inválidos.')


class CrmDeleteContactEmailView(PermissionRequiredMixin, View):
    permission_required = 'crm.delete_contactemail'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def post(self, request, pk):
        try:
            contact_email = ContactEmail.objects.get(pk=pk)
            contact_pk = contact_email.contact.pk
            contact_email.delete()
            return JsonResponse({
                "success": "Correo eliminado correctamente.",
                "redirect_url": reverse("crm:contact-show", args=[contact_pk])
            })
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)


class CrmListContactEmailView(PermissionRequiredMixin, View):
    permission_required = 'crm.view_contactemail'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request):
        contact_emails = ContactEmail.objects.all()
        context = {
            'contact_emails': contact_emails
        }
        return render(request, 'crm/contactemail/index.html', context)
    

class CrmShowContactEmailView(PermissionRequiredMixin, View):
    permission_required = 'crm.view_contactemail'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        contact_email = ContactEmail.objects.get(pk=pk)
        contact = contact_email.contact
        context = {
            'contact_email': contact_email,
            'contact': contact
        }
        return render(request, 'crm/contactemail/show.html',context)