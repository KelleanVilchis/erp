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
from apps.sales.models import DocumentSecuence


class ListConfigurationView(View):
    def get(self, request):
        configurations = Configuration.objects.all()
        context = {
            'configurations': configurations
        }
        return render(request, 'configuration/index.html', context)
    


class CreateConfigurationView(View):
    def get(self, request):
        form = CreateConfigurationForm()
        context = {
            'form': form
        }
        return render(request, 'configuration/create.html', context)
    def post(self, request):
        form = CreateConfigurationForm(request.POST)
        
        if form.is_valid():
            try:
                conf = Configuration.objects.create(
                    name=form.cleaned_data['name'],
                    value=form.cleaned_data['value']
                )
                
                messages.success(request, "Configuracion creada con éxito.")
                return redirect('configuration:configuration-index')
            except IntegrityError:
                messages.error(request, "Ya existe una organización con ese nombre o RFC.")
        
        context = {
            'form': form
        }
        return render(request, 'configuration/create.html', context)
    



class EditConfigurationView(View):
    def get(self, request,pk):
        configuration = Configuration.objects.get(pk=pk)
        form = EditConfigurationForm(initial={
            'name': configuration.name,
            'value': configuration.value
        })
        context = {
            'form': form,
            'config': configuration
        }
        return render(request, 'configuration/edit.html', context)
    def post(self, request,pk):
        form = EditConfigurationForm(request.POST)
        configuration = Configuration.objects.get(pk=pk)
        if form.is_valid():
            try:
                configuration.name = form.cleaned_data['name']
                configuration.value = form.cleaned_data['value']
                configuration.save()
                messages.success(request, "Configuracion editada con éxito.")
                return redirect('configuration:configuration-index')
            except IntegrityError:
                messages.error(request, "Ya existe una configuracion con ese nombre.")
        context = {
            'form': form
        }
        return render(request, 'configuration/edit.html', context)
    

class DeleteConfigurationView(View):
    def post(self, request, pk):
        try:
            configuration = Configuration.objects.get(pk=pk)
            configuration.delete()
            return JsonResponse({'success': 'Configuracion eliminada con éxito.'}, status=200)
        except Configuration.DoesNotExist:
            return JsonResponse({'error': 'Configuracion no encontrada.'}, status=404)
        

class ShowConfigurationView(View):
    def get(self, request, pk):
        configuration = Configuration.objects.get(pk=pk)
        context = {
            'configuration': configuration
        }
        return render(request, 'configuration/show.html', context)