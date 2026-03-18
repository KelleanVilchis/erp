from django.db import models
from apps.accounts.models import AppUser

class Organization(models.Model):
    name = models.CharField(max_length=255, unique=True, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    website = models.URLField(null=True, blank=True)
    tax_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    selected = models.BooleanField(default=False)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['id']
        permissions = [
            ("select_organization", "Puede seleccionar la organizacion que desee usar.")
        ]
        
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if self.tax_id == "":
            self.tax_id = None

        # Desactiva la selección de otras organizaciones si esta es seleccionada
        if self.selected:            
            Organization.objects.filter(selected=True).exclude(id=self.id).update(selected=False)

        super().save(*args, **kwargs)    
    
class Company(models.Model):
    name = models.CharField(max_length=255, unique=True)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    address = models.TextField(null=True, blank=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField(null=True, blank=True)
    website = models.URLField(null=True, blank=True)
    tax_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name

class ContactStatus(models.IntegerChoices):
    Lead = 1, "Lead"
    Prospect = 2, "Prospecto"
    Opportunity = 3, "Oportunidad"
    Client = 4, "Cliente"

class Contact(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True)
    position = models.CharField(max_length=100, null=True, blank=True)
    owner = models.ForeignKey(AppUser, on_delete=models.CASCADE, null=True, blank=True)
    status = models.SmallIntegerField(choices=ContactStatus.choices, default=ContactStatus.Lead)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class PhoneType(models.IntegerChoices):
    Mobile = 1, "Movíl"
    Work = 2, "Trabajo"
    Home = 3, "Casa"
    Other = 4, "Otro"

class ContactPhone(models.Model):
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20)
    phone_type = models.SmallIntegerField(choices=PhoneType.choices, default=PhoneType.Mobile)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.phone

class EmailType(models.IntegerChoices):
    Work = 1, "Trabajo"
    Personal = 2, "Personal"
    Other = 3, "Otro"
        
class ContactEmail(models.Model):
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE)
    email = models.EmailField()
    email_type = models.SmallIntegerField(choices=EmailType.choices, default=EmailType.Work)
    created_by = models.ForeignKey(AppUser, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.email
