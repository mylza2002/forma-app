from uuid import uuid4

from django.http import JsonResponse
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_handler
from rest_framework.views import set_rollback

from config.observability import observe
from config.security import protect

MEDIA = "application/problem+json"
PROBLEMS = {
    400: ("bad_request", "Solicitud inválida"),
    401: ("not_authenticated", "Autenticación requerida"),
    403: ("permission_denied", "Acceso denegado"),
    404: ("not_found", "Recurso no encontrado"),
    405: ("method_not_allowed", "Método no permitido"),
    406: ("not_acceptable", "Formato de respuesta no disponible"),
    409: ("conflict", "Conflicto de datos"),
    415: ("unsupported_media_type", "Tipo de contenido no admitido"),
    429: ("throttled", "Demasiadas solicitudes"),
    500: ("internal_error", "Error interno"),
    503: ("service_unavailable", "Servicio temporalmente no disponible"),
}


def problem(status, request_id, fields=None):
    code, title = PROBLEMS.get(status, ("request_failed", "Solicitud fallida"))
    if fields is not None:
        code, title = "validation_error", "Datos inválidos"
    return {
        "type": "urn:forma:problem:" + code,
        "title": title,
        "status": status,
        "detail": title,
        "instance": "urn:uuid:" + request_id,
        "request_id": request_id,
        "code": code,
        "message": title,
        "fields": fields or {},
    }


def exception_handler(exc, context):
    response = drf_handler(exc, context)
    if response is None:
        set_rollback()
        response = Response(status=500)
    fields = None
    if isinstance(exc, ValidationError):
        codes = exc.get_codes()
        fields = codes if isinstance(codes, dict) else {"non_field_errors": codes}
    request_id = getattr(context["request"], "request_id", None) or str(uuid4())
    response.data = problem(response.status_code, request_id, fields)
    response.content_type = MEDIA
    return response


def request_context(get_response):
    def middleware(request):
        request.request_id = str(uuid4())
        response = get_response(request)
        if request.path_info.startswith("/api/"):
            if response.status_code >= 400 and response.get("Content-Type") != MEDIA:
                response = JsonResponse(
                    problem(response.status_code, request.request_id),
                    status=response.status_code,
                    content_type=MEDIA,
                )
        response["X-Request-ID"] = request.request_id
        observe(request.request_id, response.status_code)
        return protect(response, request.path_info)

    return middleware
