from apps.crm.models import Organization

def selected_organization(request):
    return {
        "selected_org": Organization.objects.filter(selected=True).first()
    }