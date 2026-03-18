from django.db import models
from apps.accounts.models import AppUser
from apps.crm.models import ContactStatus, PhoneType, EmailType
# Create your models here.
class Provider(models.Model):
    name = models.CharField(max_length=255)
    address = models.TextField(null=True, blank=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField(null=True, blank=True)
    tax_id = models.CharField(max_length=20, unique=True, null=True, blank=True, default="None")
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name}"
    

class ContactProvider(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, null=True, blank=True)
    position = models.CharField(max_length=100, null=True, blank=True)
    owner = models.ForeignKey(AppUser, on_delete=models.CASCADE, null=True, blank=True)
    status = models.SmallIntegerField(choices=ContactStatus.choices, default=ContactStatus.Lead)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class ContactPhoneProvider(models.Model):
    contact = models.ForeignKey(ContactProvider, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20)
    phone_type = models.SmallIntegerField(choices=PhoneType.choices, default=PhoneType.Mobile)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.phone

        
class ContactEmailProvider(models.Model):
    contact = models.ForeignKey(ContactProvider, on_delete=models.CASCADE)
    email = models.EmailField()
    email_type = models.SmallIntegerField(choices=EmailType.choices, default=EmailType.Work)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.email