from django import template
from django.utils.html import format_html
from urllib.parse import quote
from django.utils.html import escape

register = template.Library()

@register.filter
def avatar(user):

    initials = ""
    
    if not hasattr(user, 'first_name') or not hasattr(user, 'last_name') or not hasattr(user, 'username'):
        initials = user.split(" ")[0][0].upper() + user.split(" ")[1][0].upper()
    else:        
        if not user.first_name and not user.last_name:
            initials = f"{user.username[0].upper()}{user.username[1].upper()}"
        else:    
            initials = f"{user.first_name[0].upper()}{user.last_name[0].upper()}"
    
    # Generar el SVG
    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" style="border-radius: 50%;">
        <rect width="100" height="100" fill="#3498db" />
        <text x="50%" y="50%" alignment-baseline="middle" text-anchor="middle" fill="white" font-size="40" font-family="Arial, sans-serif">
            {escape(initials)}
        </text>
    </svg>
    """
    # Retornar como Data URI
    return f"data:image/svg+xml;utf8,{quote(svg.strip())}"