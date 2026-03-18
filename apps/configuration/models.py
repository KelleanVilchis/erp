from django.db import models
from django.core.exceptions import ValidationError
# Create your models here.

class Configuration(models.Model):
    name = models.CharField(max_length=100, unique=True, )
    value = models.TextField()

    def __str__(self):
        return f"{self.name.replace('_', ' ').capitalize()}"

    def save(self, *args, **kwargs):
        from apps.sales.models import DocumentType, DocumentSecuence, Quote, Order, Invoice

        if self.name == "cotización_inicial":
            doc_sec = DocumentSecuence.objects.get(document_type=DocumentType.Quote)
            try:
                quote_end = Quote.objects.order_by('-id').first()
            except Quote.DoesNotExist:
                quote_end = None
            new_value = int(self.value)
            doc_sec.current_number = int(self.value)
            doc_sec.save()
            super().save(*args, **kwargs)
        elif self.name == "orden_inicial":
            doc_sec = DocumentSecuence.objects.get(document_type=DocumentType.Order)
            try:
                order_end = Order.objects.order_by('-id').first()
            except Order.DoesNotExist:
                order_end = None
            new_value = int(self.value)
            doc_sec.current_number = int(self.value)
            doc_sec.save()
            super().save(*args, **kwargs)
        elif self.name == "factura_inicial":
            doc_sec = DocumentSecuence.objects.get(document_type=DocumentType.Invoice)
            try:
                invoice_end = Invoice.objects.order_by('-id').first()
            except Invoice.DoesNotExist:
                invoice_end = None
            new_value = int(self.value)
            doc_sec.current_number = int(self.value)
            doc_sec.save()
            super().save(*args, **kwargs)