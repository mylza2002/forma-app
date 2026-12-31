from django.conf import settings
from django.middleware.csrf import CsrfViewMiddleware


def api_csrf(get_response):
    def check(request):
        if request.path_info.startswith("/api/"):
            rejection = enforce_api_csrf(request)
            if rejection is not None:
                return rejection
        return get_response(request)

    return check


def enforce_api_csrf(request):
    # DRF delegates CSRF to authentication. Enforce it before authentication exists.
    return CsrfViewMiddleware(lambda req: None).process_view(
        request, enforce_api_csrf, (), {}
    )


def protect(response, path):
    policy = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
    if settings.API_DOCS_ENABLED and path.startswith("/api/docs/"):
        policy += "; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data:"
    response["Content-Security-Policy"] = policy
    response["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response["X-Content-Type-Options"] = "nosniff"
    response["X-Frame-Options"] = "DENY"
    response["Referrer-Policy"] = "no-referrer"
    response["Cache-Control"] = "no-store"
    return response
