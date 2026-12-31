from django.conf import settings
from django.urls import path
from django.views.static import serve
from drf_spectacular.views import SpectacularJSONAPIView, SpectacularSwaggerView

from apps.core.api.views import Live, Ready

urlpatterns = [
    path("api/v1/health/live/", Live.as_view(), name="health-live"),
    path("api/v1/health/ready/", Ready.as_view(), name="health-ready"),
]

if settings.API_DOCS_ENABLED:
    urlpatterns += [
        path("api/schema/", SpectacularJSONAPIView.as_view(), name="schema"),
        path(
            "api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"
        ),
    ]
    for asset in (
        "swagger-ui.css",
        "swagger-ui-bundle.js",
        "swagger-ui-standalone-preset.js",
    ):
        urlpatterns.append(
            path(
                f"api/docs/assets/{asset}",
                serve,
                {"document_root": "/srv/swagger", "path": asset},
            )
        )
