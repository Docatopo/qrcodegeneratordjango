from django.conf import settings
from django.http import HttpResponseForbidden

class ProtectMediaMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        # Only block access to protected media in production or for private files
        # Allow access in DEBUG mode for development convenience
        if not settings.DEBUG and settings.MEDIA_URL and path.startswith(settings.MEDIA_URL + 'videos/'):
            return HttpResponseForbidden()
        return self.get_response(request)
