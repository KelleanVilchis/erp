from django.core.management.base import BaseCommand, CommandError
from apps.crm.models import Organization,Company,Contact,ContactEmail,ContactPhone
from apps.catalogs.models import Iva, Currency, SatCode, SatUnity, Product, ProductCategory 
from apps.sales.models import Quote, QuoteItem, Order, OrderItem, PurchaseOrder, PurchaseOrderItem, Invoice, InvoiceItem, PaymentMethod, Expense, Inventory, InventoryMovement
from apps.providers.models import Provider, ContactEmailProvider, ContactPhoneProvider, ContactProvider
from django.contrib.auth.models import Group
from apps.accounts.models import AppUser
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType


class Command(BaseCommand):
    help = "Crea los grupos Administradores y Vendedores y les asigna permisos sobre todas las aplicaciones existentes."

    def handle(self, *args, **options):
        sellers, _ = Group.objects.get_or_create(name="Vendedores")
        admins, _ = Group.objects.get_or_create(name="Administradores")

        user_appuser = ContentType.objects.get_for_model(model=AppUser)

        permissions_appuser = Permission.objects.filter(content_type=user_appuser)

        crm_organization = ContentType.objects.get_for_model(model=Organization)
        crm_company = ContentType.objects.get_for_model(model=Company)
        crm_contact = ContentType.objects.get_for_model(model=Contact)
        crm_contactemail = ContentType.objects.get_for_model(model=ContactEmail)
        crm_contactphone = ContentType.objects.get_for_model(model=ContactPhone)

        permissions_organization = Permission.objects.filter(content_type=crm_organization)
        permissions_company = Permission.objects.filter(content_type=crm_company)
        permissions_contact = Permission.objects.filter(content_type=crm_contact)
        permissions_contactemail = Permission.objects.filter(content_type=crm_contactemail)
        permissions_contactphone = Permission.objects.filter(content_type=crm_contactphone)

        catalogs_iva = ContentType.objects.get_for_model(model=Iva)
        catalogs_currency = ContentType.objects.get_for_model(model=Currency)
        catalogs_satcode = ContentType.objects.get_for_model(model=SatCode)
        catalogs_satunity = ContentType.objects.get_for_model(model=SatUnity)
        catalogs_productcategory = ContentType.objects.get_for_model(model=ProductCategory)
        catalogs_product = ContentType.objects.get_for_model(model=Product)

        permissions_iva = Permission.objects.filter(content_type=catalogs_iva)
        permissions_currency = Permission.objects.filter(content_type=catalogs_currency)
        permissions_satcode = Permission.objects.filter(content_type=catalogs_satcode)
        permissions_satunity = Permission.objects.filter(content_type=catalogs_satunity)
        permissions_product = Permission.objects.filter(content_type=catalogs_product)
        permissions_productcategory = Permission.objects.filter(content_type=catalogs_productcategory)

        sales_quote = ContentType.objects.get_for_model(model=Quote)
        sales_quoteitem = ContentType.objects.get_for_model(model=QuoteItem)
        sales_order = ContentType.objects.get_for_model(model=Order)
        sales_orderitem = ContentType.objects.get_for_model(model=OrderItem)
        sales_purchaseorder = ContentType.objects.get_for_model(model=PurchaseOrder)
        sales_purchaseorderitem = ContentType.objects.get_for_model(model=PurchaseOrderItem)
        sales_invoice = ContentType.objects.get_for_model(model=Invoice)
        sales_invoiceitem = ContentType.objects.get_for_model(model=InvoiceItem)
        sales_paymentmethod = ContentType.objects.get_for_model(model=PaymentMethod)
        sales_expense = ContentType.objects.get_for_model(model=Expense)
        sales_inventory = ContentType.objects.get_for_model(model=Inventory)
        sales_inventorymovement = ContentType.objects.get_for_model(model=InventoryMovement)

        permissions_quote = Permission.objects.filter(content_type=sales_quote)
        permissions_quoteitem = Permission.objects.filter(content_type=sales_quoteitem)
        permissions_order = Permission.objects.filter(content_type=sales_order)
        permissions_orderitem = Permission.objects.filter(content_type=sales_orderitem)
        permissions_purchaseorder = Permission.objects.filter(content_type=sales_purchaseorder)
        permissions_purchaseorderitem = Permission.objects.filter(content_type=sales_purchaseorderitem)
        permissions_invoice = Permission.objects.filter(content_type=sales_invoice)
        permissions_invoiceitem = Permission.objects.filter(content_type=sales_invoiceitem)
        permissions_paymentmethod = Permission.objects.filter(content_type=sales_paymentmethod)
        permissions_expense = Permission.objects.filter(content_type=sales_expense)
        permissions_inventory = Permission.objects.filter(content_type=sales_inventory)
        permissions_inventorymovement = Permission.objects.filter(content_type=sales_inventorymovement)

        providers_provider = ContentType.objects.get_for_model(model=Provider)
        providers_contactprovider = ContentType.objects.get_for_model(model=ContactProvider)
        providers_contactemailprovider = ContentType.objects.get_for_model(model=ContactEmailProvider)
        providers_contactphoneprovider = ContentType.objects.get_for_model(model=ContactPhoneProvider)

        permissions_provider = Permission.objects.filter(content_type=providers_provider)
        permissions_contactprovider = Permission.objects.filter(content_type=providers_contactprovider)
        permissions_contactemailprovider = Permission.objects.filter(content_type=providers_contactemailprovider)
        permissions_contactphoneprovider = Permission.objects.filter(content_type=providers_contactphoneprovider)

        admins.permissions.add(
            *permissions_organization,
            *permissions_company,
            *permissions_contact,
            *permissions_contactemail,
            *permissions_contactphone,

            *permissions_iva,
            *permissions_currency,
            *permissions_satcode,
            *permissions_satunity,
            *permissions_product,
            *permissions_productcategory,

            *permissions_quote,
            *permissions_quoteitem,
            *permissions_order,
            *permissions_orderitem,
            *permissions_purchaseorder,
            *permissions_purchaseorderitem,
            *permissions_invoice,
            *permissions_invoiceitem,
            *permissions_paymentmethod,
            *permissions_expense,
            *permissions_inventory,
            *permissions_inventorymovement,

            *permissions_appuser,

            *permissions_provider,
            *permissions_contactprovider,
            *permissions_contactemailprovider,
            *permissions_contactphoneprovider,
        )

        
        sellers.permissions.add(
            *permissions_organization,
            *permissions_company,
            *permissions_contact,
            *permissions_contactemail,
            *permissions_contactphone,

            *permissions_iva.filter(codename__icontains='view'),
            *permissions_currency.filter(codename__icontains='view'),
            *permissions_satcode.filter(codename__icontains='view'),
            *permissions_satunity.filter(codename__icontains='view'),
            *permissions_product.filter(codename__icontains='view'),
            *permissions_productcategory.filter(codename__icontains='view'),

            *permissions_appuser.filter(codename__icontains='view'),

            *permissions_quote.exclude(codename__in=['view_quote_history']),
            *permissions_quoteitem,
            *permissions_order,
            *permissions_orderitem,
            *permissions_invoice,
            *permissions_invoiceitem,
            *permissions_paymentmethod,
            *permissions_expense.filter(codename__icontains='view'),

            *permissions_provider.filter(codename__icontains='view'),
            *permissions_contactprovider.filter(codename__icontains='view'),
            *permissions_contactemailprovider.filter(codename__icontains='view'),
            *permissions_contactphoneprovider.filter(codename__icontains='view'),
        )

        self.stdout.write(self.style.SUCCESS('Grupos y permisos asignados exitosamente.'))