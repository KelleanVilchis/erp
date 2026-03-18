from celery import shared_task
from django.core.mail import EmailMultiAlternatives
from apps.sales.models import Quote, QuoteItem, QuoteStatus, PurchaseOrder, PurchaseOrderItem, PurchaseOrderStatus
from apps.crm.models import ContactEmail
from apps.providers.models import ContactEmailProvider, ContactProvider
from django.template.loader import render_to_string
from datetime import datetime
from django.conf import settings
from weasyprint import HTML
import os

@shared_task
def send_quote_task(quote_id, email_id):
    try:
        quote = Quote.objects.get(id=quote_id)
        contact = ContactEmail.objects.get(id=email_id)
    except (Quote.DoesNotExist, ContactEmail.DoesNotExist):
        return "Cotización o contacto no existen."
    
    subject = f"Cotización: {quote.id}"
    from_email = 'noreply@tudominio.com'
    to_email = contact.email

    quoteitem = QuoteItem.objects.filter(quote=quote)
    total_quote = sum(q.unit_price * q.quantity for q in quoteitem)

    nombre_archivo = f"cotizacion_{quote.id}_{quote.organization}.pdf"
    ruta_archivo = os.path.join(settings.MEDIA_ROOT, 'pdfs', nombre_archivo)
    os.makedirs(os.path.dirname(ruta_archivo), exist_ok=True)

    context = {
        'productos': quoteitem,
        'company': quote.contact.company,
        'organization': quote.organization,
        'total_quote': total_quote,
        'quote': quote
    }

    html_content = render_to_string('mjml/quote/mjml-correos.html', context)
    pdf_content = render_to_string('mjml/quote/quote-pdf.html', context)

    HTML(string=pdf_content).write_pdf(target=ruta_archivo)

    email = EmailMultiAlternatives(
        subject=subject,
        body="Adjunto encontrarás la cotización solicitada.",
        from_email=from_email,
        to=[to_email]
    )

    email.attach_alternative(html_content, "text/html")

    with open(ruta_archivo, 'rb') as f:
        email.attach(nombre_archivo, f.read(), 'application/pdf')

    email.send()
    quote.status = QuoteStatus.Sent
    quote.save()

    return f"Cotización enviada a {to_email}"


@shared_task
def send_purchaseorder_task(purchaseorder_id, email_id):
    try:
        purchaseorder = PurchaseOrder.objects.get(id=purchaseorder_id)
        contact = ContactEmailProvider.objects.get(id=email_id)
    except (PurchaseOrder.DoesNotExist, ContactEmailProvider.DoesNotExist):
        return "Orden de Compra o contacto no existen."
    
    subject = f"Orden de Compra: {purchaseorder.id}"
    from_email = 'noreply@tudominio.com'
    to_email = contact.email

    purchaseorderitem = PurchaseOrderItem.objects.filter(purchase_order=purchaseorder)
    total_purchaseorder = sum(po.unit_price * po.quantity for po in purchaseorderitem)

    nombre_archivo = f"Orden_Compra_{purchaseorder.id}_{purchaseorder.organization}.pdf"
    ruta_archivo = os.path.join(settings.MEDIA_ROOT, 'pdfs', nombre_archivo)
    os.makedirs(os.path.dirname(ruta_archivo), exist_ok=True)

    context = {
        'productos': purchaseorderitem,
        'organization': purchaseorder.organization,
        'provider': purchaseorder.provider,
        'total_purchaseorder': total_purchaseorder,
        'purchaseorder': purchaseorder
    }

    html_content = render_to_string('mjml/purchaseorder/mjml-correos.html', context)
    pdf_content = render_to_string('mjml/purchaseorder/purchaseorder-pdf.html', context)

    HTML(string=pdf_content).write_pdf(target=ruta_archivo)

    email = EmailMultiAlternatives(
        subject=subject,
        body="Adjunto encontrarás la orden de compra solicitada.",
        from_email=from_email,
        to=[to_email]
    )

    email.attach_alternative(html_content, "text/html")

    with open(ruta_archivo, 'rb') as f:
        email.attach(nombre_archivo, f.read(), 'application/pdf')

    email.send()
    purchaseorder.status = PurchaseOrderStatus.Sent
    purchaseorder.save()

    return f"Orden de Compra enviada a {to_email}"