from django.db import models
from apps.providers.models import Provider
from apps.accounts.models import AppUser

class Iva(models.Model):
    percentage = models.DecimalField(max_digits=5, decimal_places=2)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.percentage}"
    

class Currency(models.Model): 
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=20)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name}"
    

class SatCode(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name}"
    

class SatUnity(models.Model):
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.code}"
    

class ProductCategory(models.Model):
    name = models.CharField(max_length=255, unique=True, null=True, blank=True)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name}"
    

class Product(models.Model):
    sku = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255, unique=True, null=True, blank=True)
    description = models.TextField(blank=True, null=True)
    iva = models.ForeignKey(Iva, on_delete=models.CASCADE)
    code = models.ForeignKey(SatCode,max_length=255, on_delete=models.CASCADE)  
    unit = models.ForeignKey(SatUnity, on_delete=models.CASCADE)  
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)
    sale_price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.ForeignKey(Currency, on_delete=models.CASCADE)
    category = models.ForeignKey(ProductCategory, on_delete=models.SET_NULL, null=True, blank=True)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name}"
    

    def save(self, *args, **kwargs):
        from apps.sales.models import Inventory
        super().save(*args, **kwargs)
        
        if not Inventory.objects.filter(product=self).exists():
            Inventory.objects.create(product=self, quantity=0)

    

class ProductProvider(models.Model):
    code = models.CharField(max_length=50, unique=True)
    provider = models.ForeignKey(Provider, null=True, blank=True, on_delete=models.SET_NULL)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, null=True, blank=True)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('provider', 'product')

    def __str__(self):
        return f"{self.provider} - {self.product} - {self.code}"