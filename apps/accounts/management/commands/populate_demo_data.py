from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model

from apps.accounts.models import AppUser, UserType
from apps.crm.models import Organization, Company, Contact, ContactEmail, ContactPhone, ContactStatus
from apps.providers.models import Provider, ContactProvider, ContactEmailProvider, ContactPhoneProvider
from apps.catalogs.models import (
    Iva, Currency, SatCode, SatUnity, ProductCategory, Product
)
from apps.sales.models import Quote, QuoteItem, QuoteStatus

import random

class Command(BaseCommand):
    help = 'Popula la base de datos con datos de prueba realistas'

    def handle(self, *args, **options):
        self.stdout.write("Eliminando datos anteriores...")
        AppUser.objects.all().delete()
        ContactEmail.objects.all().delete()
        ContactPhone.objects.all().delete()
        Contact.objects.all().delete()
        Company.objects.all().delete()
        Organization.objects.all().delete()

        Provider.objects.all().delete()
        ContactEmailProvider.objects.all().delete()
        ContactPhoneProvider.objects.all().delete()
        ContactProvider.objects.all().delete()

        Product.objects.all().delete()
        ProductCategory.objects.all().delete()
        SatUnity.objects.all().delete()
        SatCode.objects.all().delete()
        Currency.objects.all().delete()
        Iva.objects.all().delete()

        QuoteItem.objects.all().delete()
        Quote.objects.all().delete()

        self.stdout.write("Creando usuarios...")

        admin = AppUser.objects.create_user(
            email="admin@example.com",
            first_name="Admin",
            last_name="Ejemplo",
            password="admin123",
            is_superuser=True,
            is_staff=True
        )

        vendedor = AppUser.objects.create_user(
            email="vendedor@example.com",
            first_name="Vendedora",
            last_name="Ejemplo",
            password="vendedor123"
        )

        self.stdout.write("Usuarios creados.")

        self.stdout.write("Creando organización y empresas...")
        org = Organization.objects.create(
            name="Grupo Comercial MX",
            address="Av. Insurgentes Sur 1234, CDMX",
            phone="5555555555",
            email="contacto@grupocomercial.mx",
            website="https://grupocomercial.mx",
            tax_id="GCM880101AAA",
            selected=True
        )

        empresa1 = Company.objects.create(
            name="Ferretería El Tornillo",
            organization=org,
            address="Calle Herramientas 100",
            phone="5544332211",
            email="ventas@eltornillo.com",
            tax_id="FTT990101AAA"
        )

        empresa2 = Company.objects.create(
            name="Papelería ABC",
            organization=org,
            address="Av. Útiles Escolares 456",
            phone="5577668899",
            email="info@papelabc.com",
            tax_id="PAB991201BBB"
        )

        self.stdout.write("Empresas creadas.")

        self.stdout.write("Creando contactos...")
        c1 = Contact.objects.create(
            first_name="Luis",
            last_name="Martínez",
            company=empresa1,
            position="Comprador",
            owner=vendedor,
            status=ContactStatus.Lead
        )
        ContactEmail.objects.create(contact=c1, email="luis@eltornillo.com")
        ContactPhone.objects.create(contact=c1, phone="5522334455")

        c2 = Contact.objects.create(
            first_name="Ana",
            last_name="Pérez",
            company=empresa2,
            position="Gerente de Compras",
            owner=vendedor,
            status=ContactStatus.Client
        )
        ContactEmail.objects.create(contact=c2, email="ana@papelabc.com")
        ContactPhone.objects.create(contact=c2, phone="5588776655")

        c3 = Contact.objects.create(
            first_name="Carlos",
            last_name="García",
            company=empresa2,
            position="Asistente",
            owner=admin,
            status=ContactStatus.Prospect
        )
        ContactEmail.objects.create(contact=c3, email="carlos@papelabc.com")
        ContactPhone.objects.create(contact=c3, phone="5511223344")

        self.stdout.write("Contactos creados.")

        self.stdout.write("Creando proveedores...")
        prov1 = Provider.objects.create(
            name="Distribuidora Central",
            phone="5566778899",
            email="ventas@distribuidoracentral.com",
            tax_id="DIC840101AAA"
        )

        prov2 = Provider.objects.create(
            name="Suministros Globales",
            phone="5512345678",
            email="contacto@suministrosglobales.com",
            tax_id="SUG830301BBB"
        )

        ContactProvider.objects.create(
            first_name="Paola",
            last_name="López",
            provider=prov1,
            position="Vendedora",
            owner=vendedor,
            status=ContactStatus.Client
        )

        ContactProvider.objects.create(
            first_name="Marco",
            last_name="Reyes",
            provider=prov2,
            position="Ejecutivo",
            owner=admin,
            status=ContactStatus.Prospect
        )

        self.stdout.write("Proveedores y contactos de proveedor creados.")

        self.stdout.write("Creando catálogos...")

        iva_0 = Iva.objects.create(percentage=0.00)
        iva_16 = Iva.objects.create(percentage=16.00)

        mxn = Currency.objects.create(name="Peso Mexicano", code="MXN")
        usd = Currency.objects.create(name="Dólar Estadounidense", code="USD")

        unidad_pieza = SatUnity.objects.create(code="H87", name="Pieza")
        unidad_kg = SatUnity.objects.create(code="KGM", name="Kilogramo")
        unidad_litro = SatUnity.objects.create(code="LTR", name="Litro")

        codigo_1 = SatCode.objects.create(code="10101504", name="Aceite de oliva")
        codigo_2 = SatCode.objects.create(code="10101701", name="Carne de res")
        codigo_3 = SatCode.objects.create(code="10142104", name="Refrescos")

        cat1 = ProductCategory.objects.create(name="Alimentos")
        cat2 = ProductCategory.objects.create(name="Bebidas")
        cat3 = ProductCategory.objects.create(name="Papelería")

        self.stdout.write("Creando productos...")
        p1 = Product.objects.create(
            sku="ACE001",
            name="Aceite de Oliva 1L",
            description="Aceite virgen extra de alta calidad.",
            iva=iva_16,
            code=codigo_1,
            unit=unidad_litro,
            purchase_price=60,
            sale_price=95,
            currency=mxn,
            category=cat1,
            provider=prov1
        )

        p2 = Product.objects.create(
            sku="RES001",
            name="Carne de Res Kg",
            description="Carne premium.",
            iva=iva_16,
            code=codigo_2,
            unit=unidad_kg,
            purchase_price=120,
            sale_price=190,
            currency=mxn,
            category=cat1,
            provider=prov2
        )

        p3 = Product.objects.create(
            sku="REF001",
            name="Refresco Cola 600ml",
            description="Refresco sabor cola.",
            iva=iva_16,
            code=codigo_3,
            unit=unidad_pieza,
            purchase_price=8,
            sale_price=15,
            currency=mxn,
            category=cat2,
            provider=prov2
        )

        p4 = Product.objects.create(
            sku="PAP001",
            name="Cuaderno Profesional",
            description="100 hojas rayadas",
            iva=iva_0,
            code=codigo_3,
            unit=unidad_pieza,
            purchase_price=20,
            sale_price=35,
            currency=mxn,
            category=cat3,
            provider=prov1
        )

        self.stdout.write("Creando cotización...")

        quote = Quote.objects.create(
            contact=c2,
            organization=org,
            created_by=vendedor,
            notes="Cotización para productos escolares",
            expiration_date=timezone.now() + timezone.timedelta(days=7),
            status=QuoteStatus.Sent
        )

        QuoteItem.objects.create(
            quote=quote,
            product=p4,
            quantity=10,
            unit_price=p4.sale_price,
            discount=10  # %
        )

        QuoteItem.objects.create(
            quote=quote,
            product=p3,
            quantity=5,
            unit_price=p3.sale_price,
            discount=5
        )

        self.stdout.write(self.style.SUCCESS("¡Datos demo creados exitosamente!"))
