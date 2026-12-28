from django.db.models import QuerySet
from rest_framework.pagination import PageNumberPagination


class Page(PageNumberPagination):
    page_size_query_param = "page_size"
    max_page_size = 100

    def paginate_queryset(self, queryset, request, view=None):
        if isinstance(queryset, QuerySet):
            query = queryset.query
            order = query.order_by
            if not order and query.default_ordering:
                order = queryset.model._meta.ordering or ()
            if "?" in order:
                raise ValueError("Random ordering cannot be paginated")
            queryset = queryset.order_by(*order, "pk")
        return super().paginate_queryset(queryset, request, view)
