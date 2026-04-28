"""
Global utilities for TechNova backend.

This module provides common utility functions used across the application,
including URL helpers and other shared functionality.
"""

from django.conf import settings


def get_absolute_url(url):
    """
    Convert a relative URL to an absolute URL.

    Args:
        url (str): Relative URL or None

    Returns:
        str: Absolute URL with domain or None

    Example:
        >>> get_absolute_url('/media/products/image.jpg')
        'http://localhost:8000/media/products/image.jpg'
        >>> get_absolute_url('http://example.com/image.jpg')
        'http://example.com/image.jpg'
        >>> get_absolute_url(None)
        None
    """
    if not url:
        return None
    if url.startswith("http://") or url.startswith("https://"):
        return url
    base_url = getattr(settings, "BASE_URL", "")
    if not base_url:
        return url
    return f"{base_url}{url}"


def get_paginated_response(queryset, serializer_class, request, page_size=10):
    """
    Return a paginated response for a queryset.

    Args:
        queryset: Django queryset to paginate
        serializer_class: Serializer class to use for serialization
        request: HTTP request object (for pagination params)
        page_size (int): Default page size

    Returns:
        dict: Paginated response with items, count, and pagination info

    Example:
        >>> get_paginated_response(
        ...     Product.objects.all(),
        ...     ProductSerializer,
        ...     request
        ... )
        {
        ...     'items': [...],
        ...     'count': 100,
        ...     'page': 1,
        ...     'total_pages': 10,
        ...     'page_size': 10
        ... }
    """
    from rest_framework.pagination import PageNumberPagination

    paginator = PageNumberPagination()
    paginator.page_size = int(request.query_params.get("page_size", page_size))

    # Limit max page size to prevent abuse
    if paginator.page_size > 100:
        paginator.page_size = 100

    page = paginator.paginate_queryset(queryset, request)

    if page is not None:
        serializer = serializer_class(page, many=True)
        return {
            "items": serializer.data,
            "count": paginator.page.paginator.count,
            "page": paginator.page.number,
            "total_pages": paginator.page.paginator.num_pages,
            "page_size": paginator.page_size,
        }

    # If no pagination needed, return all
    serializer = serializer_class(queryset, many=True)
    return {
        "items": serializer.data,
        "count": queryset.count(),
        "page": 1,
        "total_pages": 1,
        "page_size": queryset.count(),
    }
