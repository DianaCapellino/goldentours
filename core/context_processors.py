from .models import SECTIONS


def agency_context(request):
    nav_perms = {}
    user = getattr(request, 'user', None)
    if user and user.is_authenticated:
        if user.is_superuser or user.is_agency_admin:
            nav_perms = {section: True for section, _ in SECTIONS}
        else:
            for perm in user.section_permissions.all():
                nav_perms[perm.section] = perm.can_view or perm.can_edit
    return {
        'agency': getattr(request, 'agency', None),
        'nav_perms': nav_perms,
    }
