from django.views import View
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.utils.dateformat import DateFormat
from django.utils.timezone import now
from django.shortcuts import render
from datetime import date
from django.contrib.auth.mixins import LoginRequiredMixin
from apps.sales.models import Order, OrderStatus, Product
from apps.accounts.models import AppUser, UserType
from apps.crm.models import Organization, Company


class GraphicsView(LoginRequiredMixin,View):
    def get(self, request):
        current_year = now().year
        today = date.today()

        seller_id = request.GET.get("seller")
        organization_id = request.GET.get("organization")
        company_id = request.GET.get("company")

        user = request.user
        is_seller = user.user_type == UserType.VENDEDOR

        # 🔍 Filtros base
        base_filters = {
            'status': OrderStatus.Shipped,
            'created_at__year': current_year
        }

        today_filters = {
            'status': OrderStatus.Shipped,
            'created_at__date': today
        }

        # Aplicar filtros según el tipo de usuario
        if is_seller:
            base_filters['created_by_id'] = user.id
            today_filters['created_by_id'] = user.id
            seller_id = None
            
            if organization_id:
                base_filters['quote__organization_id'] = organization_id
                today_filters['quote__organization_id'] = organization_id
        else:
            if seller_id:
                base_filters['created_by_id'] = seller_id
                today_filters['created_by_id'] = seller_id
                
            if organization_id:
                base_filters['quote__organization_id'] = organization_id
                today_filters['quote__organization_id'] = organization_id

        # Aplicar filtro de empresa cliente (separado para evitar conflictos)
        if company_id:
            company_filters = base_filters.copy()
            company_filters['quote__contact__company_id'] = company_id
            
            today_company_filters = today_filters.copy()
            today_company_filters['quote__contact__company_id'] = company_id
        else:
            company_filters = base_filters
            today_company_filters = today_filters

        # 📊 Ventas por mes (para el gráfico) - usar company_filters si hay filtro de empresa
        months = [date(current_year, m, 1) for m in range(1, 13)]
        orders = (
            Order.objects.filter(**company_filters)
            .annotate(month=TruncMonth('created_at'))
            .values('month')
            .annotate(total=Count('id'))
        )
        orders_dict = {
            o['month'].date(): o['total'] for o in orders
        }
        labels = [DateFormat(m).format('F') for m in months]
        data = [orders_dict.get(m, 0) for m in months]
        total_sales = sum(data)

        # 🕒 Órdenes hechas hoy
        orders_today = Order.objects.filter(**today_company_filters).count()

        # 💵 Ventas hechas hoy
        ventas_hoy = sum(
            order.invoice.total() if hasattr(order, 'invoice') and order.invoice else 0
            for order in Order.objects.filter(**today_company_filters)
        )

        # 📦 Total de productos
        total_products = Product.objects.count()

        # 🏢 EMPRESAS CLIENTES MÁS VENDIDAS - usar base_filters (sin filtro de empresa específica)
        top_companies_data = (
            Order.objects
            .filter(**base_filters)  # Usar base_filters sin filtro de empresa específica
            .select_related('quote__contact__company')
            .values(
                'quote__contact__company__id',
                'quote__contact__company__name',
                'quote__contact__company__tax_id'
            )
            .annotate(total_orders=Count('id'))
            .order_by('-total_orders')[:5]
        )

        # Procesar las empresas clientes y calcular el revenue total para cada una
        companies_data = []
        for company in top_companies_data:
            # Obtener todas las órdenes de esta empresa cliente para calcular el revenue total
            company_orders = Order.objects.filter(
                **base_filters,  # Usar base_filters sin filtro de empresa específica
                quote__contact__company_id=company['quote__contact__company__id']
            )
            
            total_revenue = sum(
                order.invoice.total() if hasattr(order, 'invoice') and order.invoice else 0
                for order in company_orders
            )
            
            companies_data.append({
                'name': company['quote__contact__company__name'],
                'total_orders': company['total_orders'],
                'total_revenue': total_revenue,
                'tax_id': company.get('quote__contact__company__tax_id', 'N/A')
            })

        # 📋 Pedidos recientes (últimos 5) - usar company_filters si hay filtro de empresa
        recent_orders = (
            Order.objects.filter(**company_filters)
            .select_related('quote__organization', 'created_by', 'quote__contact__company')
            .order_by('-created_at')[:5]
        )

        # 👨‍💼 Vendedores, organizaciones y empresas para filtros
        if is_seller:
            sellers = AppUser.objects.filter(id=user.id)
            organizations = Organization.objects.filter(
                id__in=Order.objects.filter(created_by_id=user.id)
                .values_list('quote__organization_id', flat=True)
            ).distinct()
            # Empresas cliente a las que ha vendido este vendedor
            companies = Company.objects.filter(
                contact__quote__order__created_by_id=user.id,
                contact__quote__order__status=OrderStatus.Shipped
            ).distinct()
        else:
            sellers = AppUser.objects.all()
            organizations = Organization.objects.all()
            # Para administradores, todas las empresas cliente
            companies = Company.objects.all()

        context = {
            'labels': labels,
            'data': data,
            'total_sales': total_sales,
            'orders_today': orders_today,
            'ventas_hoy': ventas_hoy,
            'total_products': total_products,
            'top_companies': companies_data,
            'recent_orders': recent_orders,
            'sellers': sellers,
            'organizations': organizations,
            'companies': companies,
            'selected_seller': int(seller_id) if seller_id else None,
            'selected_organization': int(organization_id) if organization_id else None,
            'selected_company': int(company_id) if company_id else None,
            'is_seller': is_seller,
        }

        return render(request, 'layout/main.html', context)