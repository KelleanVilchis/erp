from django.shortcuts import render, get_object_or_404
from decimal import Decimal
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.views import View
from django.db import IntegrityError
from django.http import JsonResponse
from .models import *
from .forms import *
from django.http import HttpResponse
from .utils import render_to_pdf
from apps.sales.tasks import send_quote_task, send_purchaseorder_task
from apps.crm.models import *
from apps.providers.models import *
from django.core.paginator import Paginator
from django.db.models import Sum
from django.utils.safestring import mark_safe



def get_pagination(list,request):
    pagination = Paginator(list,15)
    page_number = request.GET.get('page')
    page_obj = pagination.get_page(page_number)
    return page_obj


class SendEmailQuoteView(PermissionRequiredMixin, View):
    permission_required = 'sales.puede_enviar_cotizacion'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:quote-index')
    
    def get(self, request, pk_quote):
        quote = Quote.objects.get(pk=pk_quote)
        quoteitems = QuoteItem.objects.filter(quote=quote)
        contact = Contact.objects.get(id=quote.contact.id)
        email_contacts = ContactEmail.objects.filter(contact=contact)
        context = {
            'quote': quote,
            'quoteitems': quoteitems,
            'contact': contact,
            'email_contacts': email_contacts
        }
        return render(request, 'mjml/quote/mjml-quote-sendemail.html', context)

    def post(self, request, pk_quote):
        contact_email_id = request.POST.get('contact_email')
        send_quote_task.delay(pk_quote, contact_email_id)

        return redirect('sales:quote-index')


class GeneratePdf(PermissionRequiredMixin, View):
    permission_required = 'sales.view_quote'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')

    def get(self, request,pk_quote):
        quote = Quote.objects.get(pk=pk_quote)
        quoteitem = QuoteItem.objects.filter(quote=quote)
        total_quote = 0
        for quotee in quoteitem:
            total_quote += quotee.product.sale_price * quotee.quantity
        context = {
            'productos': quoteitem,
            'company': quote.contact.company,
            'organization': quote.organization,
            'total_quote': total_quote,
            'quote': quote,
            'quoteitem': quoteitem
        }
        pdf = render_to_pdf('sales/quote/quote-pdf.html', context)
        if pdf:
            return pdf
        return HttpResponse("Error al generar el PDF", status=500)



class ListQuoteView(PermissionRequiredMixin, View):
    permission_required = 'sales.view_quote'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request):
        user = AppUser.objects.get(id=request.user.id)
        if user.user_type == 'ADM': quotes = Quote.objects.exclude(status=QuoteStatus.Canceled)
        else: quotes = Quote.objects.filter(created_by=user).exclude(status__in=[QuoteStatus.Canceled,QuoteStatus.Expired,QuoteStatus.Rejected])
        page_obj = get_pagination(quotes,request)
        context = {
            'quotes': page_obj,
        }
        return render(request, 'sales/quote/index.html', context)


class CreateQuoteView(PermissionRequiredMixin, View):
    permission_required = 'sales.add_quote'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request):
        form = CreateQuoteForm()
        context = {
            'form': form
        }
        return render(request, 'sales/quote/create.html', context)
    def post(self, request):
        form = CreateQuoteForm(request.POST)
        user = AppUser.objects.get(pk=request.user.id)
        if form.is_valid():
            try:
                if form.cleaned_data['quote_number']: 
                    quote_number = int(form.cleaned_data['quote_number'])
                    quote = Quote.objects.create(
                        contact = form.cleaned_data['contact'],
                        organization = Organization.objects.get(selected=True),
                        notes = form.cleaned_data['notes'],
                        expiration_date = form.cleaned_data['expiration_date'],
                        created_by = user,
                        quote_number = quote_number
                    )
                else: 
                    quote = Quote.objects.create(
                        contact = form.cleaned_data['contact'],
                        organization = Organization.objects.get(selected=True),
                        notes = form.cleaned_data['notes'],
                        expiration_date = form.cleaned_data['expiration_date'],
                        created_by = user
                    )
                messages.success(request, "Cotizacion creada con éxito.")
                return redirect('sales:quote-show', pk=quote.pk)
            except IntegrityError:
                messages.error(request, "Ya existe una cotizacion con ese nombre.")
        context = {
            'form': form
        }
        return render(request, 'sales/quote/create.html', context)
    

class EditQuoteView(PermissionRequiredMixin, View):
    permission_required = 'sales.change_quote'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        try:
            quote = Quote.objects.get(pk=pk)
            user = AppUser.objects.get(pk=request.user.id)
            if request.user.user_type == 'ADM' or quote.created_by == user:
                if quote.status == QuoteStatus.Sent:
                    messages.info(request, "No puedes editar una cotización que ya ha sido enviada.")
                    return redirect('sales:quote-index')
                form = EditQuoteForm(initial={
                    'contact': quote.contact,
                    'organization': quote.organization,  # Aunque no usas en el formulario, podrías quitar esto
                    'notes': quote.notes,
                    'status': quote.status,
                    'expiration_date': quote.expiration_date.strftime('%Y-%m-%d') if quote.expiration_date else '',
                    'quote_number': quote.quote_number
                })
                context = {
                    'form': form,
                    'quote': quote
                }
                return render(request, 'sales/quote/edit.html', context)
            else:
                messages.error(request, "No tienes permiso para editar esta cotización.")
                return redirect('sales:quote-index')
        except Quote.DoesNotExist:
            messages.error(request, "La cotización no existe.")
            return redirect('sales:quote-index')
    def post(self, request, pk):
        quote = Quote.objects.get(pk=pk)
        form = EditQuoteForm(request.POST)

        if form.is_valid():
            try:
                quote.contact = form.cleaned_data['contact']
                quote.notes = form.cleaned_data['notes']
                quote.status = form.cleaned_data['status']
                quote.expiration_date = form.cleaned_data['expiration_date']
                quote.quote_number = form.cleaned_data['quote_number']
                quote.save()
                messages.success(request, "Cotizacion editada con éxito.")
                return redirect('sales:quote-index')
            except IntegrityError:
                messages.error(request, "Hubo un error al editar la cotizacion.")
        context = {
            'form': form
        }
        return render(request, 'sales/quote/edit.html', context)
    

class DeleteQuoteView(PermissionRequiredMixin, View):
    permission_required = 'sales.delete_quote'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def post(self, request, pk):
        try:
            user = AppUser.objects.get(pk=request.user.id)
            quote = Quote.objects.get(pk=pk)
            if request.user.user_type == 'ADM' or quote.created_by == user:
                if quote.status == QuoteStatus.Sent:
                    return JsonResponse({'error': 'No puedes cancelar una cotización enviada.'}, status=409)
                quote.status = QuoteStatus.Canceled
                quote.save()
                return JsonResponse({'error': 'Cotizacion cancelada con éxito.'}, status=200)           
        except Quote.DoesNotExist:
            return JsonResponse({'error': 'Cotizacion no encontrada.'}, status=400)
        

class ShowQuoteView(PermissionRequiredMixin, View):
    permission_required = 'sales.view_quote'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        user = AppUser.objects.get(pk=request.user.id)
        quote = Quote.objects.get(pk=pk)
        if user.user_type == 'ADM':
            quoteitems = QuoteItem.objects.filter(quote=quote)
        elif quote.created_by == user:
            quoteitems = QuoteItem.objects.filter(quote=quote)
        else: 
            messages.error(request, "No tienes permiso para ver esta cotizacion")
            return redirect('sales:quote-index')
        page_obj = get_pagination(quoteitems,request)
        context = {
            'quote': quote,
            'quoteitems': page_obj,
            'user': user
        }
        return render(request, 'sales/quote/show.html', context)


class CancelledQuoteView(View):
    def post(self, request, pk):
        try:
            user = AppUser.objects.get(id=request.user.id)
            quote = Quote.objects.get(pk=pk)
            if user.user_type == 'ADM' or user == quote.created_by:
                quote.status = QuoteStatus.Canceled
                quote.cancelled_by = user
                quote.save()
                return JsonResponse({'message': 'Cotización cancelada correctamente.'}, status=200)
            else: 
                return JsonResponse({'error': 'No puedes cancelar esta cotización.'}, status=409)  
        except Quote.DoesNotExist:
            return JsonResponse({'error': 'Cotización no encontrada.'}, status=400)


class DuplicateQuoteView(View):
    def post(self, request, pk):
        try:
            user = AppUser.objects.get(id=request.user.id)
            quote = Quote.objects.get(pk=pk)    
            quote_duplicate = Quote.objects.create(
                contact = quote.contact,
                organization = quote.organization,
                notes = quote.notes,
                expiration_date = quote.expiration_date,
                created_by = user,
                quote_number = quote.quote_number
            )
            quote.status = QuoteStatus.Canceled
            quote.cancelled_by = user
            quote.save()

            quoteitems = QuoteItem.objects.filter(quote=quote)
            for items in quoteitems:
                quoteitems_duplicate = QuoteItem.objects.create(
                    quote = quote_duplicate,
                    product = items.product,
                    quantity = items.quantity,
                    unit_price = items.unit_price,
                    discount = items.discount,
                    created_by = user
                )
            messages.success(request, "Cotizacion creada con éxito.")
            return redirect('sales:quote-show', pk=quote_duplicate.pk)
        except IntegrityError:
            messages.error(request, "Ya existe una cotizacion con ese nombre.")


class ListQuoteItemView(PermissionRequiredMixin, View):
    permission_required = 'sales.view_quoteitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(Self, request):
        quoteitems = QuoteItem.objects.all()
        context = {
            'quoteitems': quoteitems
        }
        return render(request, 'sales/quoteitem/index.html', context)



def fetch_products(request):
    products = Product.objects.all().values()
    return JsonResponse(list(products), safe=False)


class CreateQuoteItemView(PermissionRequiredMixin, View):
    permission_required = 'sales.add_quoteitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        try:
            user = AppUser.objects.get(pk=request.user.id)
            quote = Quote.objects.get(pk=pk)
            if request.user.user_type == 'ADM' or quote.created_by == user:
                if quote.status == QuoteStatus.Sent:
                    messages.info(request, "No puedes agregar productos a una cotización que ya ha sido enviada.")
                    return redirect('sales:quote-show', quote.pk)
                form = CreateQuoteItemForm()
                context = {
                    'form': form,
                    'quote': quote
                }
                return render(request, 'sales/quoteitem/create.html', context)
            else:
                return self.handle_no_permission()
        except Quote.DoesNotExist:
            messages.error(request, "La cotización no existe.")
            return redirect('sales:quote-index')
    def post(self, request, pk):
        form = CreateQuoteItemForm(request.POST)
        quote = Quote.objects.get(pk=pk)
        if form.is_valid():
            try:
                user = AppUser.objects.get(id=request.user.id)
                quoteitem = QuoteItem.objects.create(
                    quote = quote,
                    product = form.cleaned_data['product'],
                    quantity = form.cleaned_data['quantity'],
                    unit_price = form.cleaned_data['unit_price'],
                    discount = form.cleaned_data['discount'],
                    created_by = user
                )
                messages.success(request, "Articulo de cotizacion creada con éxito.")
                return redirect('sales:quote-show', pk=quote.pk)
            except IntegrityError:
                messages.error(request, "Ya existe un articulo de cotizacion con ese nombre.")
        context = {
            'form': form,
            'quote': quote
        }
        return render(request, 'sales/quoteitem/create.html', context)
    

class EditQuoteItemView(PermissionRequiredMixin, View):
    permission_required = 'sales.change_quoteitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        try:
            quoteitem = QuoteItem.objects.get(pk=pk)
            quote = quoteitem.quote
            user = AppUser.objects.get(pk=request.user.id)
            if request.user.user_type == 'ADM' or quote.created_by == user:
                if quote.status == QuoteStatus.Sent:
                    messages.info(request, "No puedes editar productos de una cotización que ya ha sido enviada.")
                    return redirect('sales:quote-show', quote.pk)
                form = EditQuoteItemForm(initial={
                    'product': quoteitem.product,
                    'quantity': quoteitem.quantity,
                    'unit_price': quoteitem.unit_price,
                    'discount': quoteitem.discount
                })
                context = {
                    'form': form,
                    'quoteitem': quoteitem,
                    'quote': quote
                }
                return render(request, 'sales/quoteitem/edit.html', context)
            else:
                return self.handle_no_permission()
        except QuoteItem.DoesNotExist:
            messages.error(request, "El producto de cotización no existe.")
            return redirect('sales:quote-index')
    def post(self, request, pk):
        quoteitem = QuoteItem.objects.get(pk=pk)
        form = EditQuoteItemForm(request.POST)
        quote = quoteitem.quote
        if form.is_valid():
            try:
                quoteitem.product = form.cleaned_data['product']
                quoteitem.quantity = form.cleaned_data['quantity']
                quoteitem.unit_price = form.cleaned_data['unit_price']
                quoteitem.discount = form.cleaned_data['discount']
                quoteitem.save()
                messages.success(request, "Articulo de cotizacion editado con éxito.")
                return redirect('sales:quote-show', pk=quote.pk)
            except IntegrityError:
                messages.error(request, "Hubo un error al editar el articulo de cotizacion.")
        context = {
            'form': form,
            'quote': quote 
        }
        return render(request, 'sales/quoteitem/edit.html', context)
    
    

class DeleteQuoteItemView(PermissionRequiredMixin, View):
    permission_required = 'sales.delete_quoteitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def post(self, request, pk):
        try:
            quoteitem = QuoteItem.objects.get(pk=pk)
            quote = quoteitem.quote
            user = AppUser.objects.get(pk=request.user.id)
            if request.user.user_type == 'ADM' or quote.created_by == user:
                if quote.status == QuoteStatus.Sent:
                    return JsonResponse({'error': 'No puedes eliminar artículos de una cotización enviada.'}, status=409)  # 409 = Conflict

                quoteitem.delete()
                return JsonResponse({'success': 'Artículo de cotización eliminado con éxito.'}, status=200)
            else:
                return JsonResponse({'error': 'No tienes permisos para eliminar este artículo.'}, status=403)
        except QuoteItem.DoesNotExist:
            return JsonResponse({'error': 'Artículo de cotización no encontrado.'}, status=404)

        

class ShowQuoteItemView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_quoteitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('main_index')
    
    def get(self, request, pk):
        quoteitem = QuoteItem.objects.get(pk=pk)
        quote = Quote.objects.get(pk=quoteitem.quote.pk)
        context = {
            'quoteitem': quoteitem,
            'quote': quote
        }
        return render(request, 'sales/quoteitem/show.html',context)
    


class ListQuoteHistoryView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_quote_history'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:quote-index')
    
    def get(self, request):
        quotes = Quote.objects.all().order_by('-created_at')
        page_obj = get_pagination(quotes,request)
        context = {
            'quotes': page_obj
        }
        return render(request, 'sales/quote/quote-history.html',context)
    

class CreateOrderView(PermissionRequiredMixin,View):
    permission_required = 'sales.add_order'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:order-index')
    
    def post(self, request, quote_id):
        quote = Quote.objects.get(id=quote_id)
        if hasattr(quote, "order"):
            messages.error(request, "Esta cotización ya fue convertida en un pedido.")
            return redirect("sales:quote-show", pk=quote.id)
        try:
            user = AppUser.objects.get(id=request.user.id)
            if quote.status == QuoteStatus.Sent:
                quote_items = QuoteItem.objects.filter(quote=quote)
                order, created = Order.objects.get_or_create(
                    quote=quote,
                    defaults={
                        "created_by": request.user,
                        "expiration_date": quote.expiration_date
                    }
                )
                for item in quote_items:
                    order_item = OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        quantity=item.quantity,
                        unit_price=item.unit_price,
                        discount=item.discount,
                        created_by=item.created_by,   
                    )
                return redirect('sales:order-index')
        except IntegrityError:
            messages.error(request, "Ya existe un articulo de cotizacion con ese nombre.")
            return redirect('sales:quote-show', quote_id=quote.id)


class EditOrderView(PermissionRequiredMixin, View):
    permission_required = 'sales.change_order'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:order-index')
    def get(self, request, pk):
        order = Order.objects.get(pk=pk)
        form = EditOrderForm(initial={
            'quote':order.quote,
            'status':order.status,
            'order_number':order.order_number,
        })
        context ={
            'form':form,
            'order':order
        }
        return render(request, 'sales/order/edit.html',context)
    def post(self, request, pk):
        order = Order.objects.get(pk=pk)
        form = EditOrderForm(request.POST)

        if form.is_valid():
            try:
                order.status=form.cleaned_data['status']
                order.order_number=form.cleaned_data['order_number']
                order.save()
                messages.success(request, "Pedido editado con éxito.")
                return redirect('sales:order-show', pk=order.pk)
            except IntegrityError:
                messages.error(request, "Hubo un error al editar el pedido.")
        context = {
            'form': form,
            'order': order 
        }
        return render(request, 'sales/order/edit.html', context)
    


class ListOrderView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_order'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:order-index')
    
    def get(self, request):
        #orders = Order.objects.exclude(status=OrderStatus.Canceled)
        orders = Order.objects.all()
        context = {
            'orders': orders
        }
        return render(request, "sales/order/index.html", context)
    

class ShowOrderView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_order'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:order-index')
    
    def get(self, request, pk):
        order = Order.objects.get(pk=pk)
        order_items = OrderItem.objects.filter(order=order)
        page_obj = get_pagination(order_items,request)
        context = {
            'order': order,
            'order_items': page_obj
        }
        return render(request, "sales/order/show.html",context)
    

class DeleteOrderView(PermissionRequiredMixin, View):
    permission_required = 'sales.delete_order'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:order-index')

    def post(self, request, pk):
        try:
            order = get_object_or_404(Order, pk=pk)

            # Si ya está enviado, no se puede cancelar
            if order.status == OrderStatus.Shipped:
                return JsonResponse({'error': 'Este pedido ya ha sido enviado, no lo puedes cancelar.'}, status=400)

            #Si ya ha sido cancelado
            if order.status == OrderStatus.Canceled:
                return JsonResponse({'error': 'Este pedido ya ha sido cancelado.'},status=400)

            # Verificar si tiene factura
            if hasattr(order, 'invoice'):
                # Si existe una factura asociada, no se puede cancelar
                return JsonResponse({'error': 'Este pedido ya cuenta con una factura, no se puede cancelar.'}, status=400)

            # Si pasa todas las validaciones, se cancela
            order.status = OrderStatus.Canceled
            order.save()
            return JsonResponse({'success': 'Pedido cancelado con éxito.'}, status=200)
        except Order.DoesNotExist:
            return JsonResponse({'error': 'Pedido no encontrado.'}, status=404)



class SendOrderView(PermissionRequiredMixin,View):
    permission_required = 'sales.send_order'
    raise_exception = True

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:order-index')
    
    def get(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        if order.status == OrderStatus.Shipped.value:
            messages.error(request, "Ya se ha enviado este pedido.")
            return redirect('sales:order-index')
        order_items = OrderItem.objects.filter(order=order)
        try:
            for item in order_items:
                InventoryMovement.objects.create(
                    product=item.product,
                    movement_type=InventoryMovementType.OUT,
                    quantity=item.quantity,
                    concept="Productos de pedido enviados"
                )
            order.status = OrderStatus.Shipped.value
            order.save()
            messages.success(request, "El pedido se envió correctamente.")
        except ValueError as e:
            # Capturamos el error lanzado por InventoryMovement.save()
            messages.info(request, f"Error al enviar el pedido: {str(e)}")
            return redirect('sales:order-index')
        except Exception as e:
            # Captura cualquier otro error inesperado
            messages.error(request, f"Ocurrió un error inesperado: {str(e)}")
            return redirect('sales:order-index')
        return redirect('sales:order-index')


class CreateOrderItemView(PermissionRequiredMixin, View):
    permission_required = 'sales.add_orderitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:order-index')
    
    def get(self, request, order_pk):
        order = Order.objects.get(pk=order_pk)
        if order.status in [
            OrderStatus.Shipped,
            OrderStatus.Canceled,
            OrderStatus.Invoiced
        ]:
            estado = order.get_status_display()
            messages.error(request, mark_safe(f"No puedes agregar productos porque el pedido está {estado}."))
            return redirect('sales:order-show', pk=order.id)
        form = CreateOrderItemForm()
        context = {
            'form': form,
            'order': order
        }
        return render(request, 'sales/orderitem/create.html', context)
    def post(self, request, order_pk):
        order = Order.objects.get(pk=order_pk)
        user = AppUser.objects.get(id=request.user.id)
        form = CreateOrderItemForm(request.POST)

        if form.is_valid():
            try:
                OrderItem.objects.create(
                    order=order,
                    product=form.cleaned_data['product'],
                    quantity=form.cleaned_data['quantity'],
                    unit_price=form.cleaned_data['unit_price'],
                    discount=form.cleaned_data['discount'],
                    created_by=user,
                )
                messages.success(request, "Se agregó el artículo al pedido.")
                return redirect("sales:order-show", pk=order.id)
            except IntegrityError:
                messages.error(request, "Ya existe un artículo con ese producto en el pedido.")
                return redirect('sales:order-show', pk=order.id)
        context = {
            'form': form,
            'order': order
        }
        return render(request, 'sales/orderitem/create.html', context)

        
        

class ShowOrderItemView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_orderitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:order-index')
    
    def get(self, request, order_pk):
        order_item = OrderItem.objects.get(pk=order_pk)
        order = Order.objects.get(id=order_item.order.id)
        context = {
            'orderitem': order_item,
            'order': order
        }
        return render(request, 'sales/orderitem/show.html',context)
    

class DeleteOrderItemView(PermissionRequiredMixin,View):
    permission_required = 'sales.delete_orderitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:order-index')
    
    def post(self, request, pk):
        try:
            order_item = OrderItem.objects.get(pk=pk)
            order_item.delete()
            return JsonResponse({'success': 'Artículo de pedido eliminado con éxito.'}, status=200)
        except OrderItem.DoesNotExist:
            return JsonResponse({'error': 'Artículo no encontrado.'}, status=404)



class EditOrderItemView(PermissionRequiredMixin,View):
    permission_required = 'sales.change_orderitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:order-index')
    
    def get(self, request, pk):
        orderitem = OrderItem.objects.get(pk=pk)
        order = Order.objects.get(id=orderitem.order.id)
        form = EditOrderItemForm(initial={
            'product': orderitem.product,
            'quantity': orderitem.quantity,
            'unit_price': orderitem.unit_price,
            'discount': orderitem.discount,
        })
        context = {
            'form': form,
            'orderitem': orderitem,
            'order': order
        }
        return render(request, 'sales/orderitem/edit.html', context)
    def post(self, request, pk):
        form = form = EditOrderItemForm(request.POST)
        orderitem = OrderItem.objects.get(pk=pk)
        order = Order.objects.get(id=orderitem.order.id)
        if form.is_valid():
            try:
                orderitem.product=form.cleaned_data['product']
                orderitem.quantity=form.cleaned_data['quantity']
                orderitem.unit_price=form.cleaned_data['unit_price']
                orderitem.discount=form.cleaned_data['discount']
                orderitem.save()
                messages.success(request,"Se edito correctamente el articulo de pedido")
                return redirect('sales:order-show', pk=order.id)
            except IntegrityError:
                messages.error(request, "Hubo un error al editar el articulo de pedido.")
        context = {
            'form': form,
            'orderitem': orderitem,
            'order': order
        }
        return render(request, 'sales/orderitem/edit.html', context)
    


class CreatePurchaseOrderView(PermissionRequiredMixin,View):
    permission_required = 'sales.add_purchaseorder'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request):
        form = CreatePurchaseOrderForm()
        context = {
            'form': form,
        }
        return render(request, 'sales/purchaseorder/create.html', context)

    def post(self, request):
        form = CreatePurchaseOrderForm(request.POST)
        user = AppUser.objects.get(pk=request.user.id)
        organization = Organization.objects.get(selected=True)
        if form.is_valid():
            try:
                PurchaseOrder.objects.create(
                    organization=organization,
                    provider=form.cleaned_data['provider'],
                    notes=form.cleaned_data['notes'],
                    expiration_date=form.cleaned_data['expiration_date'],
                    created_by=user
                )
                messages.success(request, "Orden de compra creada correctamente.")
                return redirect("sales:purchaseorder-index")
            except IntegrityError:
                messages.error(request, "Ya existe una orden de compra para este pedido.")
                return redirect("sales:purchaseorder-index")
        context = {
            'form': form,
        }
        return render(request, 'sales/purchaseorder/create.html', context)  
    

class EditPurchaseOrderView(PermissionRequiredMixin, View):
    permission_required = 'sales.change_purchaseorder'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, pk):
        purchase_order = PurchaseOrder.objects.get(pk=pk)

        # Verificar si la orden ya está recibida
        if purchase_order.status == PurchaseOrderStatus.Received:
            messages.error(request, "No se puede editar una orden de compra que ya ha sido recibida.")
            return redirect('sales:purchaseorder-index')

        form = EditPurchaseOrderForm(initial={
            'organization': purchase_order.organization,
            'notes': purchase_order.notes,
            'status': purchase_order.status,
            'expiration_date': purchase_order.expiration_date,
        })
        context = {
            'form': form,
            'purchase_order': purchase_order,
        }
        return render(request, 'sales/purchaseorder/edit.html', context)
    
    def post(self, request, pk):
        purchase_order = PurchaseOrder.objects.get(pk=pk)

        # Verificar si la orden ya está recibida
        if purchase_order.status == PurchaseOrderStatus.Received:
            messages.error(request, "No se puede editar una orden de compra que ya ha sido recibida.")
            return redirect('sales:purchaseorder-index')

        form = EditPurchaseOrderForm(request.POST)

        if form.is_valid():
            try:
                purchase_order.organization = form.cleaned_data['organization']
                purchase_order.notes = form.cleaned_data['notes']
                purchase_order.status = form.cleaned_data['status']
                purchase_order.expiration_date = form.cleaned_data['expiration_date']
                purchase_order.save()
                messages.success(request, "Orden de compra actualizada correctamente.")
                return redirect("sales:purchaseorder-index")
            except IntegrityError:
                messages.error(request, "No se pudo actualizar la orden de compra (posible duplicado).")
                return redirect("sales:purchaseorder-index")

        context = {
            'form': form,
            'purchase_order': purchase_order
        }
        return render(request, 'sales/purchaseorder/edit.html', context)


class ShowPurchaseOrderView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_purchaseorder'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, pk):
        purchase_order = PurchaseOrder.objects.get(pk=pk)
        context = {
            'purchase_order': purchase_order
        }
        return render(request, 'sales/purchaseorder/show.html', context)
    

class DeletePurchaseOrderView(PermissionRequiredMixin, View):
    permission_required = 'sales.delete_purchaseorder'  
    raise_exception = True 

    def handle_no_permission(self):
        return JsonResponse({'error': "No tienes permiso para eliminar esta orden de compra."}, status=403)
    
    def post(self, request, pk):
        try:
            purchase_order = PurchaseOrder.objects.get(pk=pk)

            # Verificar el estado
            if purchase_order.status not in [PurchaseOrderStatus.Draft.value, PurchaseOrderStatus.Sent.value]:
                return JsonResponse({
                    'error': f"No se puede eliminar una orden de compra que está '{purchase_order.get_status_display()}'."
                }, status=400)
            purchase_order.status = PurchaseOrderStatus.Canceled.value
            purchase_order.save()
            return JsonResponse({'success': 'Orden de compra cancelada con éxito.'}, status=200)
        except PurchaseOrder.DoesNotExist:
            return JsonResponse({'error': 'Orden de compra no encontrada.'}, status=404)

    

class ListPurchaseOrderView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_purchaseorder'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request):
        purchase_orders = PurchaseOrder.objects.all()
        page_obj = get_pagination(purchase_orders,request)
        context = {
            'purchase_orders': page_obj
        }
        return render(request, 'sales/purchaseorder/index.html', context)
    

class ReceivePurchaseOrderView(View):
    def get(self, request, pk):
        purchase_order = PurchaseOrder.objects.get(pk=pk)

        # Solo se puede recibir si está en estado "Sent"
        if purchase_order.status == PurchaseOrderStatus.Sent:
            purchase_order.status = PurchaseOrderStatus.Received
            purchase_order.save()
            purchase_order_items = PurchaseOrderItem.objects.filter(purchase_order=purchase_order)
            for item in purchase_order_items:
                InventoryMovement.objects.create(
                    product=item.product,
                    movement_type=InventoryMovementType.IN,
                    quantity=item.quantity,
                    concept="Producto recibido en el almacén"
                )
            messages.success(request, "Productos recibidos correctamente.")
        elif purchase_order.status == PurchaseOrderStatus.Received:
            messages.warning(request, "La orden ya ha sido recibida previamente.")
        else:
            messages.warning(request, "La orden no puede ser procesada para recepción.")
        return redirect("sales:purchaseorder-index")


class SendPurchaseOrderEmailView(PermissionRequiredMixin,View):
    permission_required = 'sales.send_purchaseorder'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, po_pk):
        purchaseorder = PurchaseOrder.objects.get(pk=po_pk)
        purchaseorderitems = PurchaseOrderItem.objects.filter(purchase_order=purchaseorder)
        contact_provider = ContactProvider.objects.get(provider=purchaseorder.provider)
        email_contacts = ContactEmailProvider.objects.filter(contact=contact_provider)
        context = {
            'purchase_order': purchaseorder,
            'purchaseorderitems': purchaseorderitems,
            'contact_provider': contact_provider,
            'email_contacts': email_contacts
        }
        return render(request, 'sales/purchaseorder/send-purchaseorder-email.html', context)
    def post(self, request, po_pk):
        contact_email_id = request.POST.get('contact_email')
        send_purchaseorder_task.delay(po_pk, contact_email_id)
        return redirect('sales:purchaseorder-index')



class CreatePurchaseOrderItemView(PermissionRequiredMixin, View):
    permission_required = 'sales.add_purchaseorderitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, po_pk):
        purchase_order = PurchaseOrder.objects.get(pk=po_pk)
        # Validar estado de la orden
        if purchase_order.status in [PurchaseOrderStatus.Received, PurchaseOrderStatus.Canceled]:
            messages.warning(request, mark_safe(f"No puedes agregar productos porque el pedido está {purchase_order.get_status_display()}."))
            return redirect('sales:purchaseorder-index')
        form = CreatePurchaseOrderItemForm(provider=purchase_order.provider)
        context = {
            'form': form, 
            'purchase_order': purchase_order
        }
        return render(request, 'sales/purchaseorderitem/create.html', context)
    def post(self, request, po_pk):
        purchase_order = PurchaseOrder.objects.get(pk=po_pk)

        # Validar estado de la orden
        if purchase_order.status in [PurchaseOrderStatus.Received, PurchaseOrderStatus.Canceled]:
            messages.warning(request, mark_safe(f"No puedes agregar productos porque el pedido está {purchase_order.get_status_display()}."))
            return redirect('sales:purchaseorder-index')

        form = CreatePurchaseOrderItemForm(request.POST, provider=purchase_order.provider)

        if form.is_valid():
            PurchaseOrderItem.objects.create(
                purchase_order=purchase_order,
                product=form.cleaned_data['product'],
                quantity=form.cleaned_data['quantity'],
                unit_price=form.cleaned_data['unit_price'],
                created_by=request.user
            )
            messages.success(request, "Artículo agregado a la orden de compra correctamente.")
            return redirect('sales:purchaseorder-show', pk=po_pk)
        context = {
            'form': form, 
            'purchase_order': purchase_order
        }
        return render(request, 'sales/purchaseorderitem/create.html', context)

    

class EditPurchaseOrderItemView(PermissionRequiredMixin,View):
    permission_required = 'sales.change_purchaseorderitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, pk):
        purchase_order_item = PurchaseOrderItem.objects.get(pk=pk)
        form = EditPurchaseOrderItemForm(initial={
            'product': purchase_order_item.product,
            'quantity': purchase_order_item.quantity,
            'unit_price': purchase_order_item.unit_price
        })
        context = {
            'form': form,
            'purchase_order_item': purchase_order_item,
        }
        return render(request, 'sales/purchaseorderitem/edit.html', context)

    def post(self, request, pk):
        purchase_order_item = PurchaseOrderItem.objects.get(pk=pk)
        form = EditPurchaseOrderItemForm(request.POST)

        if form.is_valid():
            try:
                purchase_order_item.product = form.cleaned_data['product']
                purchase_order_item.quantity = form.cleaned_data['quantity']
                purchase_order_item.unit_price = form.cleaned_data['unit_price']
                purchase_order_item.save()
                messages.success(request, "Item de orden de compra actualizado correctamente.")
                return redirect('sales:purchaseorder-show', pk=purchase_order_item.purchase_order.pk)
            except IntegrityError:
                messages.error(request, "No se pudo actualizar el item de la orden de compra (posible duplicado).")
                return redirect('sales:purchaseorder-show', pk=purchase_order_item.purchase_order.pk)

        context = {
            'form': form,
            'purchase_order_item': purchase_order_item,
        }
        return render(request, 'sales/purchaseorderitem/edit.html', context)

    

class ShowPurchaseOrderItemView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_purchaseorderitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, pk):
        purchaseorderitem = PurchaseOrderItem.objects.get(pk=pk)
        context = {
            'purchase_order_item': purchaseorderitem
        }
        return render(request, 'sales/purchaseorderitem/show.html', context)


class DeletePurchaseOrderItemView(PermissionRequiredMixin,View):
    permission_required = 'sales.delete_purchaseorderitem'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def post(self, request, pk):
        try:
            item = PurchaseOrderItem.objects.get(pk=pk)
            item.delete()
            return JsonResponse({'success': 'Item eliminado correctamente.'}, status=200)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
        

class CreateInvoiceFromOrderView(PermissionRequiredMixin,View):
    permission_required = 'sales.add_invoice'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def post(self, request, pk):
        try:
            user = AppUser.objects.get(id=request.user.id)
            order = Order.objects.get(pk=pk)
            if hasattr(order, "invoice"):
                messages.error(request, "Este pedido ya tiene una factura generada.")
                return redirect("sales:order-index")
            organization = Organization.objects.get(selected=True)
            invoice = Invoice.objects.create(
                order=order,
                organization=organization,
                customer=order.quote.contact if order.quote else None
            )
            order_items = OrderItem.objects.filter(order=order)
            for item in order_items:
                InvoiceItem.objects.create(
                    invoice=invoice,
                    product=item.product,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    discount=item.discount,
                )
            order.status = OrderStatus.Invoiced
            order.save()
            messages.success(request, "Factura creada a partir del pedido.")
            return redirect("sales:invoice-index")
        except IntegrityError:
            messages.error(request, "Ocurrió un error al crear la factura.")
            return redirect("sales:invoice-show", pk=invoice.id)
        


class ListInvoiceView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_invoice'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request):
        invoices = Invoice.objects.all()
        context = {
            'invoices': invoices
        }
        return render(request,'sales/invoice/index.html',context)
    

class EditInvoiceView(PermissionRequiredMixin,View):
    permission_required = 'sales.change_invoice'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request,pk):
        invoice = Invoice.objects.get(pk=pk)
        form = EditInvoiceForm(initial={
            'order':invoice.order,
            'customer':invoice.customer,
            'organization':invoice.organization,
            'status':invoice.status,
            'invoice_number':invoice.invoice_number,
        })
        context = {
            'invoice':invoice,
            'form':form
        }
        return render(request,'sales/invoice/edit.html',context)
    def post(self, request,pk):
        invoice = Invoice.objects.get(pk=pk)
        form = EditInvoiceForm(request.POST)

        if form.is_valid():
            try:
                invoice.customer=form.cleaned_data['customer']
                invoice.status=form.cleaned_data['status']
                invoice.invoice_number=form.cleaned_data['invoice_number']
                invoice.save()
                messages.success(request, "Se edito correctamente la factura")
                return redirect('sales:invoice-index')
            except Invoice.DoesNotExist:
                messages.error(request, "Ocurrio un error al editar la factura")
                return redirect('sales:invoice-edit',pk=invoice.pk)
        context = {
            'form': form,
            'invoice': invoice,
        }
        return render(request, 'sales/invoice/edit.html', context)
    


class ShowInvoiceView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_invoice'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, pk):
        invoice = Invoice.objects.get(pk=pk)
        context = {
            'invoice': invoice
        }
        return render(request, 'sales/invoice/show.html',context)
    

class DeleteInvoiceView(PermissionRequiredMixin, View):
    permission_required = 'sales.delete_invoice'
    raise_exception = True 

    def handle_no_permission(self):
        return JsonResponse({'error': "No tienes permiso para eliminar la factura."}, status=403)
    
    def post(self, request, pk):
        try:
            invoice = Invoice.objects.get(pk=pk)
            if invoice.status == InvoiceStatus.Paid.value:
                return JsonResponse({'error': "No se puede eliminar una factura que ya ha sido pagada."}, status=400)
            
            invoice.status = InvoiceStatus.Canceled.value
            invoice.save()
            return JsonResponse({'success': "La factura ha sido cancelada correctamente."}, status=200)
        except Invoice.DoesNotExist:
            return JsonResponse({'error': "Factura no encontrada."}, status=404)




class CreateExpenseView(PermissionRequiredMixin,View):
    permission_required = 'sales.add_expense'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request):
        form = CreateExpenseForm()
        context = {
            'form':form
        }
        return render(request,'sales/expense/create.html',context)
    def post(self, request):
        form = CreateExpenseForm(request.POST)
        
        if form.is_valid():
            try:
                expense = Expense.objects.create(
                    concept=form.cleaned_data['concept'],
                    amount=form.cleaned_data['amount']
                )
                messages.success(request, "Se agrego el gasto de la empresa")
                return redirect('sales:expense-index')
            except IntegrityError:
                messages.error(request, "Ocurrio un error al agregar el gasto de la empresa")
        context = {
            'form':form
        }
        return render(request, 'sales/expense/create.html')
    

class EditExpenseView(PermissionRequiredMixin,View):
    permission_required = 'sales.change_expense'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, pk):
        expense = Expense.objects.get(pk=pk)
        form = EditExpenseForm(initial={
            'concept':expense.concept,
            'amount':expense.amount
        })
        context = {
            'form':form,
            'expense':expense
        }
        return render(request, 'sales/expense/edit.html',context)
    def post(self, request, pk):
        expense = Expense.objects.get(pk=pk)
        form = EditExpenseForm(request.POST)

        if form.is_valid():
            try:
                expense.concept = form.cleaned_data['concept']
                expense.amount = form.cleaned_data['amount']
                expense.save()
                messages.success(request, "Se modifico correctamente el gasto de la empresa")
                return redirect('sales:expense-index')
            except Expense.DoesNotExist:
                messages.error(request, "El gasto de la empresa no existe")
        context = {
            'form':form,
            'expense':expense
        }
        return render(request, 'sales/expense/edit.html',context)
    


class DeleteExpenseView(PermissionRequiredMixin,View):
    permission_required = 'sales.delete_expense'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def post(self, request, pk):
        try:
            expense = Expense.objects.get(pk=pk)
            expense.delete()
            messages.success(request, "El gasto de la empresa se elimino correctamente")
            return redirect('sales:expense-index')
        except Expense.DoesNotExist:
            messages.error(request, "Ocurrio un error al querer eliminar el gasto de la empresa")
            return redirect('sales:expense-show',pk=expense.pk)
        

class ShowExpenseView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_expense'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request,pk):
        expense = Expense.objects.get(pk=pk) 
        context = {
            'expense':expense
        }
        return render(request, 'sales/expense/show.html',context)
    


class PayInvoiceView(PermissionRequiredMixin,View):
    permission_required = 'sales.pay_invoice'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, pk):
        invoice = get_object_or_404(Invoice, pk=pk)
        payinvoice = PaymentMethod.objects.filter(invoice=invoice)
        total_paid = sum([p.amount_mxn for p in payinvoice])
        restante = invoice.order.total - total_paid
        form = PaymentMethodForm(initial={
            'total_price': invoice.order.total
        })
        if total_paid >= invoice.order.total:
            form.fields['amount'].widget.attrs['disabled'] = True
            form.fields['payment_type'].widget.attrs['disabled'] = True
            form.fields['currency'].widget.attrs['disabled'] = True
            form.fields['exchange_rate'].widget.attrs['disabled'] = True

        context = {
            'invoice': invoice,
            'form': form,
            'payinvoice': payinvoice,
            'total_paid': total_paid,
            'restante': abs(restante)
        }
        return render(request, 'sales/invoice/pay-invoice.html', context)
    def post(self, request, pk):
        invoice = get_object_or_404(Invoice, pk=pk)
        payinvoice_queryset = PaymentMethod.objects.filter(invoice=invoice)
        total_paid = sum([p.amount_mxn for p in payinvoice_queryset])

        if total_paid >= invoice.order.total:
            messages.info(request, "La factura ya está completamente pagada. No se pueden registrar más pagos.")
            return redirect('sales:invoice-pay', pk=invoice.pk)

        form = PaymentMethodForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            exchange_rate = form.cleaned_data['exchange_rate']
            PaymentMethod.objects.create(
                invoice=invoice,
                payment_type=form.cleaned_data['payment_type'],
                amount=amount,
                currency=form.cleaned_data['currency'],
                total_price=invoice.order.total,
                exchange_rate=exchange_rate
            )
            total_paid = sum([p.amount_mxn for p in PaymentMethod.objects.filter(invoice=invoice)])
            if total_paid >= invoice.order.total:
                invoice.status = InvoiceStatus.Paid
                invoice.save()
                messages.success(request, "La factura ha sido pagada completamente")
            else:
                messages.success(request, "Se registró un pago de la factura")
            return redirect('sales:invoice-pay', pk=invoice.pk)
        restante = invoice.order.total - total_paid
        context = {
            'invoice': invoice,
            'form': form,
            'payinvoice': payinvoice_queryset,
            'total_paid': total_paid,
            'restante': restante
        }
        return render(request, 'sales/invoice/pay-invoice.html', context)


class ListExpenseView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_expense'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request):
        expenses = Expense.objects.all()
        context = {
            'expenses':expenses
        }
        return render(request, 'sales/expense/index.html',context)
    

class ListPaymentView(PermissionRequiredMixin,View):
    permission_required = 'sales.view_paymentmethod'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request):
        payments = PaymentMethod.objects.all()
        context = {
            'payments':payments
        }
        return render(request, "sales/payment/index.html",context)
    

class ShowPaymentView(PermissionRequiredMixin, View):
    permission_required = 'sales.view_paymentmethod'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, pk):
        payment = PaymentMethod.objects.get(pk=pk)
        context = {
            'payment':payment
        }
        return render(request, 'sales/payment/show.html',context)
    

class DeletePaymentView(PermissionRequiredMixin,View):
    permission_required = 'sales.delete_paymentmethod'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def post(self, request, pk):
        try:
            payment = PaymentMethod.objects.get(pk=pk)
            payment.delete()
            messages.success(request,"Se elimino correctamente el pago")
            return redirect('sales:payment-index')
        except PaymentMethod.DoesNotExist:
            messages.success(request, "Ocurrio un error al querer eliminar el pago")
            return redirect('sales:payment-index')
        

class EditPaymentView(PermissionRequiredMixin, View):
    permission_required = 'sales.change_paymentmethod'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, pk):
        payment = PaymentMethod.objects.get(pk=pk)
        form = EditPaymentForm(initial={
            'payment_type':payment.payment_type,
            'amount':payment.amount,
            'currency':payment.currency,
        })
        context = {
            'form':form,
            'payment':payment
        }
        return render(request, 'sales/payment/edit.html',context)
    def post(self, request, pk):
        payment = PaymentMethod.objects.get(pk=pk)
        form = EditPaymentForm(request.POST)

        if form.is_valid():
            try:
                payment.payment_type = form.cleaned_data['payment_type']
                payment.amount = form.cleaned_data['amount']
                payment.currency = form.cleaned_data['currency']
                payment.save()
                messages.success(request, "Se modifico correctamente el pago")
                return redirect('sales:payment-index')
            except PaymentMethod.DoesNotExist:
                messages.success(request, "Ocurrio un error al modificar el pago")
                return render('sales:payment-edit',pk=payment.pk)
        context = {
            'form':form,
            'payment':payment
        }
        return render(request, 'sales/payment/edit.html',context)
    


class ListInventoryView(PermissionRequiredMixin, View):
    permission_required = 'sales.view_inventory'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request):
        inventory = Inventory.objects.all()
        context = {
            'inventory':inventory
        }
        return render(request, 'sales/inventory/index.html',context)
    

class EditInventoryView(PermissionRequiredMixin, View):
    permission_required = 'sales.change_inventory'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, pk):
        inventory = Inventory.objects.get(pk=pk)
        form = EditInventoryForm(initial={
            'product':inventory.product,
            'quantity':inventory.quantity
        })
        context = {
            'form':form,
            'inventory':inventory
        }
        return render(request, 'sales/inventory/edit.html',context)
    def post(self, request,pk):
        inventory = Inventory.objects.get(pk=pk)
        form = EditInventoryForm(request.POST)

        if form.is_valid():
            try:
                inventory.quantity = form.cleaned_data['quantity']
                inventory.save()
                messages.success(request, "Se ha modificado correctamente el inventario")
                return redirect('sales:inventory-index')
            except Inventory.DoesNotExist:
                messages.error(request, "Ocurrio un error al querer modificar el inventario.")
                return redirect('sales:inventory-edit',pk=inventory.pk)
        context = {
            'form':form,
            'inventory':inventory
        }
        return render(request, 'sales/inventory/edit.html',context)


class ShowInventoryView(PermissionRequiredMixin, View):
    permission_required = 'sales.view_inventory'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request, pk):
        inventory = Inventory.objects.get(pk=pk)
        context = {
            'inventory':inventory
        }
        return render(request, 'sales/inventory/show.html',context)
    

class DeleteInventoryView(PermissionRequiredMixin,View):
    permission_required = 'sales.delete_inventory'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def post(self, request, pk):
        try:
            inventory = Inventory.objects.get(pk=pk)
            inventory.delete()
            messages.success(request,"Se ha eliminado correctamente el producto de el inventario.")
            return redirect('sales:inventory-index')
        except Inventory.DoesNotExist:
            messages.error(request, "Ocurrio un error al querer eliminar el producto de el inventario.")
            return redirect('sales:inventory-index')
        

class CreateInventoryMovementView(PermissionRequiredMixin, View):
    permission_required = 'sales.add_inventorymovement'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request):
        form = CreateInventoryMovementForm()
        context = {
            'form':form
        }
        return render(request,'sales/inventorymovement/create.html',context)
    def post(self, request):
        form = CreateInventoryMovementForm(request.POST)
        
        if form.is_valid():
            try:
                inventorymovement = InventoryMovement.objects.create(
                    product=form.cleaned_data['product'],
                    movement_type=int(form.cleaned_data["movement_type"]),
                    quantity=form.cleaned_data['quantity'],
                    concept=form.cleaned_data['concept'],
                )
                messages.success(request, "Se agrego el producto al inventario")
                return redirect('sales:inventory-index')
            except IntegrityError:
                messages.error(request, "Ocurrio un error al agregar el producto al inventario")
        context = {
            'form':form
        }
        return render(request, 'sales/inventorymovement/create.html')
    

class EditInventoryMovementView(PermissionRequiredMixin, View):
    permission_required = 'sales.delete_inventorymovement'  
    raise_exception = True 

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para acceder a esta vista.")
        return redirect('sales:purchaseorder-index')
    
    def get(self, request,pk):
        inventorymovement = InventoryMovement.objects.get(pk=pk)
        form = EditInventoryMovementForm(initial={
            'product':inventorymovement.product,
            'movement_type':inventorymovement.movement_type,
            'quantity':inventorymovement.quantity,
            'concept':inventorymovement.concept,
        })
        context = {
            'form':form,
            'inventorymovement':inventorymovement
        }
        return render(request, 'sales/inventorymovement/edit.html',context)
    def post(self, request,pk):
        inventorymovement = InventoryMovement.objects.get(pk=pk)
        form = EditInventoryMovementForm(request.POST)

        if form.is_valid():
            try:
                inventorymovement.product=form.cleaned_data['product']
                inventorymovement.movement_type=int(form.cleaned_data["movement_type"])
                inventorymovement.quantity=form.cleaned_data['quantity']
                inventorymovement.concept=form.cleaned_data['concept']
                inventorymovement.save()
                messages.success(request, "Productos de entrada agregados correctamente")
                return redirect('sales:inventory-index')
            except InventoryMovement.DoesNotExist:
                messages.error(request, "Ocurrio un error al querer agregar los productos de entrada")
                return redirect('sales:inventorymovement-edit',pk=inventorymovement.pk)
        context = {
            'form':form,
            'inventorymovement':inventorymovement
        }
        return render(request, 'sales/inventorymovement/edit.html',context)
    
