from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema
from rest_framework import serializers
from rest_framework.exceptions import APIException
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.availability import Unavailable, check_dependencies


class HealthSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["ok"])


class ProblemSerializer(serializers.Serializer):
    type = serializers.CharField()
    title = serializers.CharField()
    status = serializers.IntegerField()
    detail = serializers.CharField()
    instance = serializers.CharField()
    code = serializers.CharField()
    message = serializers.CharField()
    fields = serializers.DictField()
    request_id = serializers.UUIDField()


class NotReady(APIException):
    status_code = 503


REQUEST_ID = OpenApiParameter(
    "X-Request-ID",
    OpenApiTypes.UUID,
    OpenApiParameter.HEADER,
    response=True,
    required=True,
)
RESPONSES = {
    200: HealthSerializer,
    (406, "application/problem+json"): ProblemSerializer,
    (500, "application/problem+json"): ProblemSerializer,
}


class Live(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="health_live", parameters=[REQUEST_ID], responses=RESPONSES
    )
    def get(self, request):
        """Comprueba el proceso HTTP sin consultar dependencias."""
        return Response({"status": "ok"})


class Ready(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="health_ready",
        parameters=[REQUEST_ID],
        responses={**RESPONSES, (503, "application/problem+json"): ProblemSerializer},
    )
    def get(self, request):
        """Comprueba PostgreSQL, el esquema y Redis."""
        try:
            check_dependencies(schema=True)
        except Unavailable as exc:
            raise NotReady() from exc
        return Response({"status": "ok"})
