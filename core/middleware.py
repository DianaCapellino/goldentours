from django.http import Http404
from .models import Agency

# Paths that are not agency-scoped
EXEMPT_PREFIXES = ('/admin/', '/static/', '/media/', '/__debug__/', '/favicon.ico')


class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.agency = None
        path = request.path_info

        if path != '/' and not any(path.startswith(p) for p in EXEMPT_PREFIXES):
            slug = path.strip('/').split('/')[0]
            if slug:
                try:
                    request.agency = Agency.objects.get(slug=slug, active=True)
                except Agency.DoesNotExist:
                    raise Http404(f"Agency '{slug}' not found.")

        return self.get_response(request)
