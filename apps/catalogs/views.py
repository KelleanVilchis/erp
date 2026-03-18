from django.shortcuts import render
from django.contrib import messages
from django.shortcuts import redirect
from wd3erp.mixins import SuperUserRequiredMixin
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.views import View
from django.db import IntegrityError
from django.http import JsonResponse
from .models import *
from .forms import *
from tablib import Dataset
from apps.sales.views import get_pagination

def import_model(request, model):
    if request.method == 'POST':
        dataset = Dataset()
        new_iva = request.FILES['my_file']
        imported_data = dataset.load(new_iva.read(), format='xlsx')
        if model == 1:
            for data in imported_data:
                if data[0] is not None and str(data[0]).strip() != '':
                    Iva.objects.create(percentage=data[0])
            return redirect('catalogs:iva-index')
        elif model == 2:
            for data in imported_data:
                if data[0] is not None and str(data[0]).strip() != '':
                    Currency.objects.create(name=data[0], code=data[1])
            return redirect('catalogs:currency-index')
        elif model == 3:
            for data in imported_data:
                if data[0] is not None and str(data[0]).strip() != '':
                    SatCode.objects.create(code=data[0], name=data[1])
            return redirect('catalogs:satcode-index')
        elif model == 4: 
            for data in imported_data:
                if data[0] is not None and str(data[0]).strip() != '':
                    SatUnity.objects.create(code=data[0], name=data[1], description=[2])
            return redirect('catalogs:satunity-index')
        elif model == 5:
            for data in imported_data:
                if data[0] is not None and str(data[0]).strip() != '':
                    ProductCategory.objects.create(name=data[0], description=data[1])
            return redirect('catalogs:productcategory-index')
        elif model == 6:
            for data in imported_data:
                if data[0] is not None and str(data[0]).strip() != '':
                    iva = Iva.objects.get(percentage=data[3])
                    currency = Currency.objects.get(code=data[8])
                    satcode = SatCode.objects.get(code=data[4])
                    satunity = SatUnity.objects.get(code=data[5])
                    category = ProductCategory.objects.get(name=data[9])
                    Product.objects.create(
                        sku=data[0],
                        name=data[1],
                        description=data[2],
                        iva=iva,
                        code=satcode,
                        unit=satunity,
                        purchase_price=data[6],
                        sale_price=data[7],
                        currency=currency,
                        category=category
                    )
            return redirect('catalogs:product-index')
    if model == 1: app = "iva"
    elif model == 2: app = "currency"
    elif model == 3: app = "satcode"
    elif model == 4: app = "satunity"
    elif model == 5: app = "productcategory"
    elif model == 6: app = "product"
    context = {
        'app': app
    }
    return render(request, 'catalogs/importar.html', context)

# Create your views here.

class ListIvaView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.view_iva'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request):
        ivas = Iva.objects.all()
        pag_obj = get_pagination(ivas,request)
        context = {
            'ivas': pag_obj
        }
        return render(request, 'catalogs/iva/index.html', context)


class CreateIvaView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.add_iva'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request):
        form = CreateIvaForm()
        context = {
            'form': form
        }
        return render(request, 'catalogs/iva/create.html', context)
    def post(self, request):
        form = CreateIvaForm(request.POST)

        if form.is_valid():
            try:
                iva = Iva.objects.create(
                    percentage = form.cleaned_data['percentage']
                )
                messages.success(request, "IVA creado con éxito.")
                return redirect('catalogs:iva-index')
            except IntegrityError:
                messages.error(request, "Error al agregar iva.")
        context = {
            'form': form   
        }
        return render(request, 'catalogs/iva/create.html',context)


class EditIvaView(PermissionRequiredMixin, View):
    permission_required = 'catalogs.change_iva'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request, pk):
        iva = Iva.objects.get(pk=pk)
        form = EditIvaForm(initial={
            'percentage': iva.percentage
        })
        context = {
            'form': form,
            'iva': iva
        }
        return render(request,'catalogs/iva/edit.html',context)
    def post(self, request, pk):
        iva = Iva.objects.get(pk=pk)
        form = EditIvaForm(request.POST)

        if form.is_valid():
            try:
                iva.percentage = form.cleaned_data['percentage']
                iva.save()
                messages.success(request, "IVA creado con éxito.")
                return redirect('catalogs:iva-index')
            except IntegrityError:
                messages.error(request, "Error al agregar iva.")
        context = {
            'form': form  ,
            'iva': iva
        }
        return render(request, 'catalogs/iva/edit.html',context)
    

class DeleteIvaView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.delete_iva'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def post(self, request, pk):
        try:
            iva = Iva.objects.get(pk=pk)
            iva.delete()
            return JsonResponse({'error': 'IVA eliminado con éxito.'}, status=200)                
            
        except Iva.DoesNotExist:
            return JsonResponse({'error': 'IVA no encontrado.'}, status=400)
        

class ShowIvaView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.view_iva'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request, pk):
        iva = Iva.objects.get(pk=pk)
        context = {
            'iva': iva
        }
        return render(request, 'catalogs/iva/show.html', context)
    

class ListCurrencyView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.view_currency'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request):
        currencies = Currency.objects.all()
        pag_obj = get_pagination(currencies,request)
        context = {
            'currencies': pag_obj
        }
        return render(request, 'catalogs/currency/index.html', context)


class CreateCurrencyView(PermissionRequiredMixin, View):
    permission_required = 'catalogs.add_currency'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request):
        form = CreateCurrencyForm()
        context = {
            'form': form
        }
        return render(request, 'catalogs/currency/create.html',context)
    def post(self, request):
        form = CreateCurrencyForm(request.POST)

        if form.is_valid():
            try:
                currency = Currency.objects.create(
                    name = form.cleaned_data['name'],
                    code = form.cleaned_data['code']
                )
                messages.success(request, "Divisa creada con éxito.")
                return redirect('catalogs:currency-index')
            except IntegrityError:
                messages.error(request, "Error al agregar divisa.")
        context = {
            'form': form   
        }
        return render(request, 'catalogs/currency/create.html',context)
    

class EditCurrencyView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.change_currency'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request, pk):
        currency = Currency.objects.get(pk=pk)
        form = EditCurrencyForm(initial={
            'name': currency.name,
            'code': currency.code
        })
        context = {
            'currency': currency,
            'form': form
        }
        return render(request, 'catalogs/currency/edit.html', context)
    def post(self, request, pk):
        currency = Currency.objects.get(pk=pk)
        form = EditCurrencyForm(request.POST)

        if form.is_valid():
            try:
                currency.name = form.cleaned_data['name']
                currency.code = form.cleaned_data['code']
                currency.save()
                messages.success(request, "Divisa creada con éxito.")
                return redirect('catalogs:currency-index')
            except IntegrityError:
                messages.error(request, "Error al editar la divisa.")
        context = {
            'form': form  ,
            'currency': currency
        }
        return render(request, 'catalogs/currency/edit.html',context)
    

class DeleteCurrencyView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.delete_currency'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def post(self, request, pk):
        try:
            currency = Currency.objects.get(pk=pk)
            currency.delete()
            return JsonResponse({'error': 'Divisa eliminada con éxito.'}, status=200)                
            
        except Currency.DoesNotExist:
            return JsonResponse({'error': 'Divisa no encontrada.'}, status=400)
        

class ShowCurrencyView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.view_currency'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request, pk):
        currency = Currency.objects.get(pk=pk)
        context = {
            'currency': currency
        }
        return render(request, 'catalogs/currency/show.html', context)
    


class ListSatCodeView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.view_satcode'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request):
        sat_codes = SatCode.objects.all()
        pag_obj = get_pagination(sat_codes,request)
        context = {
            'sat_codes': pag_obj
        }
        return render(request, 'catalogs/satcodes/index.html', context)


class CreateSatCodeView(PermissionRequiredMixin, View):
    permission_required = 'catalogs.add_satcode'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request):
        form = CreateSatCodeForm()
        context = {
            'form': form
        }
        return render(request, 'catalogs/satcodes/create.html',context)
    def post(self, request):
        form = CreateSatCodeForm(request.POST)

        if form.is_valid():
            try:
                currency = SatCode.objects.create(
                    code = form.cleaned_data['code'],
                    name = form.cleaned_data['name']
                )
                messages.success(request, "Divisa creada con éxito.")
                return redirect('catalogs:satcode-index')
            except IntegrityError:
                messages.error(request, "Error al agregar codigo sat.")
        context = {
            'form': form   
        }
        return render(request, 'catalogs/satcodes/create.html',context)
    

class EditSatCodeView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.change_satcode'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request, pk):
        sat_code = SatCode.objects.get(pk=pk)
        form = EditSatCodeForm(initial={
            'code': sat_code.code,
            'name': sat_code.name
        })
        context = {
            'sat_code': sat_code,
            'form': form
        }
        return render(request, 'catalogs/satcodes/edit.html', context)
    def post(self, request, pk):
        sat_code = SatCode.objects.get(pk=pk)
        form = EditSatCodeForm(request.POST)

        if form.is_valid():
            try:
                sat_code.code = form.cleaned_data['code']
                sat_code.name = form.cleaned_data['name']
                sat_code.save()
                messages.success(request, "Codigo Sat creado con éxito.")
                return redirect('catalogs:satcode-edit')
            except IntegrityError:
                messages.error(request, "Error al editar el codigo sat.")
        context = {
            'form': form  ,
            'sat_code': sat_code
        }
        return render(request, 'catalogs/satcodes/edit.html',context)
    

class DeleteSatCodeView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.delete_satcode'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def post(self, request, pk):
        try:
            sat_code = SatCode.objects.get(pk=pk)
            sat_code.delete()
            return JsonResponse({'error': 'Codigo sat eliminado con éxito.'}, status=200)                
        except SatCode.DoesNotExist:
            return JsonResponse({'error': 'Codigo sat no encontrado.'}, status=400)
        

class ShowSatCodeView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.view_satcode'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request, pk):
        sat_code = SatCode.objects.get(pk=pk)
        context = {
            'sat_code': sat_code
        }
        return render(request, 'catalogs/satcodes/show.html', context)
    


class ListSatUnityView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.view_satunity'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request):
        sat_unities = SatUnity.objects.all()
        pag_obj = get_pagination(sat_unities,request)
        context = {
            'sat_unities': pag_obj
        }
        return render(request, 'catalogs/satunity/index.html', context)


class CreateSatUnityView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.add_satunity'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request):
        form = CreateSatUnityForm()
        context = {
            'form': form
        }
        return render(request, 'catalogs/satunity/create.html', context)
    def post(self, request):
        form = CreateSatUnityForm(request.POST)

        if form.is_valid():
            try:
                sat_unity = SatUnity.objects.create(
                    code=form.cleaned_data['code'],
                    name=form.cleaned_data['name'],
                    description=form.cleaned_data['description']
                )
                messages.success(request, "Unidad SAT creada con éxito.")
                return redirect('catalogs:satunity-index')
            except IntegrityError:
                messages.error(request, "Error al agregar la unidad sat.")
        context = {
            'form': form   
        }
        return render(request, 'catalogs/satunity/create.html',context)
    

class EditSatUnityView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.change_satunity'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request, pk):
        sat_unity = SatUnity.objects.get(pk=pk)
        form = EditSatUnityForm(initial={
            'code': sat_unity.code,
            'name': sat_unity.name,
            'description': sat_unity.description
        })
        context = {
            'sat_unity': sat_unity,
            'form': form
        }
        return render(request, 'catalogs/satunity/edit.html', context)
    def post(self, request, pk):
        sat_unity = SatUnity.objects.get(pk=pk)
        form = EditSatUnityForm(request.POST)

        if form.is_valid():
            try:
                sat_unity.code = form.cleaned_data['code']
                sat_unity.name = form.cleaned_data['name']
                sat_unity.description = form.cleaned_data['description']
                sat_unity.save()
                messages.success(request, "Unidad SAT creada con éxito.")
                return redirect('catalogs:satunity-index')
            except IntegrityError:
                messages.error(request, "Error al editar la unidad sat.")
        context = {
            'form': form  ,
            'sat_unity': sat_unity
        }
        return render(request, 'catalogs/satunity/edit.html',context)
    

class DeleteSatUnityView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.delete_satunity'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def post(self, request, pk):
        try:
            sat_unity = SatUnity.objects.get(pk=pk)
            sat_unity.delete()
            return JsonResponse({'error': 'Unidad sat eliminada con éxito.'}, status=200)                
        except SatUnity.DoesNotExist:
            return JsonResponse({'error': 'Unidad sat no encontrada.'}, status=400)
        

class ShowSatUnityView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.view_satunity'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request, pk):
        sat_unity = SatUnity.objects.get(pk=pk)
        context = {
            'sat_unity': sat_unity
        }
        return render(request, 'catalogs/satunity/show.html', context)
    


class ListProductCategoryView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.view_productcategory'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request):
        product_categories = ProductCategory.objects.all()
        pag_obj = get_pagination(product_categories,request)
        context = {
            'product_categories': pag_obj
        }
        return render(request, 'catalogs/productcategory/index.html', context)


class CreateProductCategoryView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.add_productcategory'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request):
        form  = CreateProductCategoryForm()
        context = {
            'form': form
        }
        return render(request, 'catalogs/productcategory/create.html', context)
    def post(self, request):
        form = CreateProductCategoryForm(request.POST)

        if form.is_valid():
            try:
                product_category = ProductCategory.objects.create(
                    name = form.cleaned_data['name'],
                    description = form.cleaned_data['description']
                )
                messages.success(request, "Categoria de producto creada con éxito.")
                return redirect('catalogs:productcategory-index')
            except IntegrityError:
                messages.error(request, "Error al agregar la categoria de producto.")
        context = {
            'form': form   
        }
        return render(request, 'catalogs/productcategory/create.html',context)


class EditProductCategoryView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.change_productcategory'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request, pk):
        product_category = ProductCategory.objects.get(pk=pk)
        form = EditProductCategoryForm(initial={
            'name': product_category.name,
            'description': product_category.description
        })
        context = {
            'product_category': product_category,
            'form': form
        }
        return render(request, 'catalogs/productcategory/edit.html', context)
    def post(self, request, pk):
        product_category = ProductCategory.objects.get(pk=pk)
        form = EditProductCategoryForm(request.POST)

        if form.is_valid():
            try:
                product_category.name = form.cleaned_data['name']
                product_category.description = form.cleaned_data['description']
                product_category.save()
                messages.success(request, "Categoria de producto creada con éxito.")
                return redirect('catalogs:productcategory-index')
            except IntegrityError:
                messages.error(request, "Error al editar la categoria de producto.")
        context = {
            'form': form  ,
            'product_category': product_category
        }
        return render(request, 'catalogs/productcategory/edit.html',context)
     

class DeleteProductCategoryView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.delete_productcategory'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def post(self, request, pk):
        try:
            product_category = ProductCategory.objects.get(pk=pk)
            product_category.delete()
            return JsonResponse({'error': 'Categoria de producto eliminada con éxito.'}, status=200)                
        except ProductCategory.DoesNotExist:
            return JsonResponse({'error': 'Categoria de producto no encontrada.'}, status=400)
        

class ShowProductCategoryView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.view_productcategory'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request, pk):
        product_category = ProductCategory.objects.get(pk=pk)
        context = {
            'product_category': product_category
        }
        return render(request, 'catalogs/productcategory/show.html', context)



class ListProductView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.view_product'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request):
        products = Product.objects.all()
        pag_obj = get_pagination(products,request)
        context = {
            'products': pag_obj
        }
        return render(request, 'catalogs/product/index.html', context)


class CreateProductView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.add_product'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request):
        form = CreateProductForm()
        context ={
            'form': form
        }
        return render(request, 'catalogs/product/create.html', context)
    def post(self, request):
        form = CreateProductForm(request.POST)

        if form.is_valid():
            try:
                product = Product.objects.create(
                    sku = form.cleaned_data['sku'],
                    name = form.cleaned_data['name'],
                    description = form.cleaned_data['description'],
                    iva = form.cleaned_data['iva'],
                    code = form.cleaned_data['code'],
                    unit = form.cleaned_data['unit'],
                    purchase_price = form.cleaned_data['purchase_price'],
                    sale_price = form.cleaned_data['sale_price'],
                    currency = form.cleaned_data['currency'],
                    category = form.cleaned_data['category'],
                )
                messages.success(request, "Producto creado con éxito.")
                return redirect('catalogs:product-index')
            except IntegrityError:
                messages.error(request, "Error al agregar el producto.")
        context = {
            'form': form   
        }
        return render(request, 'catalogs/product/create.html',context)
    

class EditProductView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.change_product'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request, pk):
        product = Product.objects.get(pk=pk)
        form = EditProductForm(initial={
            'sku': product.sku,
            'name': product.name,
            'description': product.description,
            'iva': product.iva,
            'code': product.code,
            'unit': product.unit,
            'purchase_price': product.purchase_price,
            'sale_price': product.sale_price,
            'currency': product.currency,
            'category': product.category,
        })
        context = {
            'product': product,
            'form': form
        }
        return render(request, 'catalogs/product/edit.html', context)
    def post(self, request, pk):
        product = Product.objects.get(pk=pk)
        form = EditProductForm(request.POST)

        if form.is_valid():
            try:
                product.sku = form.cleaned_data['sku']
                product.name = form.cleaned_data['name']
                product.description = form.cleaned_data['description']
                product.iva = form.cleaned_data['iva']
                product.code = form.cleaned_data['code']
                product.unit = form.cleaned_data['unit']
                product.purchase_price = form.cleaned_data['purchase_price']
                product.sale_price = form.cleaned_data['sale_price']
                product.currency = form.cleaned_data['currency']
                product.category = form.cleaned_data['category']
                product.save()
                messages.success(request, "Producto creado con éxito.")
                return redirect('catalogs:product-index')
            except IntegrityError:
                messages.error(request, "Error al editar el producto.")
        context = {
            'form': form  ,
            'product': product
        }
        return render(request, 'catalogs/product/edit.html',context)  


class DeleteProductView(PermissionRequiredMixin,View):
    permission_required = 'catalogs.delete_product'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def post(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
            product.delete()
            return JsonResponse({'error': 'Producto eliminado con éxito.'}, status=200)                
        except Product.DoesNotExist:
            return JsonResponse({'error': 'Producto no encontrado.'}, status=400)
        

class ShowProductView(PermissionRequiredMixin, View):
    permission_required = 'catalogs.view_product'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')  
    
    def get(self, request, pk):
        product = Product.objects.get(pk=pk)
        products_provider = ProductProvider.objects.filter(product=product)
        pag_obj = get_pagination(products_provider,request)
        context = {
            'product': product,
            'products_provider': pag_obj
        }
        return render(request, 'catalogs/product/show.html', context)
    

class CreateProductProviderView(View):
    def get(self, request,pk_product):
        product = Product.objects.get(pk=pk_product)
        form = CreateProductProviderForm(product=product)
        user = AppUser.objects.get(id=request.user.id)
        context = {
            'form': form,
            'user': user,
            'product': product,
        }
        return render(request, 'catalogs/productprovider/create.html', context)
    def post(self, request,pk_product):
        product = Product.objects.get(pk=pk_product)
        form = CreateProductProviderForm(request.POST,product=product)
        user = AppUser.objects.get(id=request.user.id)
        if form.is_valid():
            try:
                product_provider = ProductProvider.objects.create(
                    code=form.cleaned_data['code'],
                    provider=form.cleaned_data['provider'],             
                    product=product,   
                    created_by=user,  
                )
                messages.success(request, "Codigo de Proveedor agregado con éxito al producto.")
                return redirect('catalogs:product-show', product.pk)
            except IntegrityError:
                messages.error(request, "Error al agregar el codigo de proveedor al producto.")
        context = {
            'form': form,
            'user': user,
            'product': product,
        }
        return render(request, 'catalogs/productprovider/create.html',context)
    


class EditProductProviderView(View):
    def get(self, request, pk):
        product_provider = ProductProvider.objects.get(pk=pk)
        product = Product.objects.get(pk=product_provider.product.id)
        form = EditProductProviderForm(initial={
            'code': product_provider.code,
            'provider': product_provider.provider,
        })
        context = {
            'product_provider': product_provider,
            'form': form,
            'product': product
        }
        return render(request, 'catalogs/productprovider/edit.html', context)
    def post(self, request, pk):
        product_provider = ProductProvider.objects.get(pk=pk)
        form = EditProductProviderForm(request.POST)
        product = Product.objects.get(pk=product_provider.product.id)

        if form.is_valid():
            try:
                product_provider.code = form.cleaned_data['code']
                product_provider.provider = form.cleaned_data['provider']
                product_provider.save()
                messages.success(request, "Codigo de Proveedor del Producto editado con éxito.")
                return redirect('catalogs:product-show', product.pk)
            except IntegrityError:
                messages.error(request, "Error al editar el codigo de proveedor del producto.")
        context = {
            'form': form  ,
            'product_provider': product_provider,
            'product': product
        }
        return render(request, 'catalogs/productprovider/edit.html',context)  
    

class DeleteProductProviderView(View):
    def post(self, request, pk):
        try:
            product_provider = ProductProvider.objects.get(pk=pk)
            product_provider.delete()
            return JsonResponse({'error': 'Codigo de Proveedor del producto eliminado con éxito.'}, status=200)                
        except ProductProvider.DoesNotExist:
            return JsonResponse({'error': 'Codigo de Proveedor del producto no encontrado.'}, status=400)


