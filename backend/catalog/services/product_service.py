"""
Product service for TechNova e-commerce platform.

This module provides business logic for product management including
creation of products and variants, filtering, and cache management.
"""

import logging
from django.db.models import Q, QuerySet, Count
from core.cache import cache_result, CacheService
from core.exceptions import NotFoundError
from core.logging import log_service_call
from ..models import Product, ProductVariant

logger = logging.getLogger(__name__)


class ProductService:
    """
    Service for managing catalog products and variants.

    Provides methods for creating products and variants, retrieving
    featured products (with caching), and filtering products by various criteria.
    """

    @staticmethod
    @log_service_call
    def create_product(data: dict) -> Product:
        """
        Create a new product and invalidate product caches.

        Args:
            data (dict): Product data including title, slug, price, category,
                         and optional fields like description, discounted_price,
                         quantity, flags, and SEO metadata

        Returns:
            Product: Created product instance
        """
        logger.info(f"Creating product: {data.get('title')}")

        product = Product.objects.create(
            title=data["title"],
            slug=data["slug"],
            description=data.get("description"),
            short_description=data.get("short_description"),
            price=data["price"],
            discounted_price=data.get("discounted_price"),
            stock_quantity=data.get("stock_quantity", 0),
            category=data["category"],
            is_featured=data.get("is_featured", False),
            is_new_arrival=data.get("is_new_arrival", True),
            is_best_seller=data.get("is_best_seller", False),
            is_active=data.get("is_active", True),
            meta_title=data.get("meta_title"),
            meta_description=data.get("meta_description"),
        )

        # Invalidate product caches
        CacheService.invalidate_pattern("product:*")
        logger.info(f"Created product: {product.id}")
        return product

    @staticmethod
    @log_service_call
    def get_product_by_id(product_id: str) -> Product:
        """
        Get a product by its ID.

        Args:
            product_id (str): UUID of the product

        Returns:
            Product: Product instance

        Raises:
            Product.DoesNotExist: If product not found
        """
        logger.debug(f"Getting product by ID: {product_id}")
        return (
            Product.objects.select_related("category")
            .prefetch_related("product_variants", "reviews")
            .get(id=product_id)
        )

    @staticmethod
    @log_service_call
    def get_product_by_slug(slug: str) -> Product:
        """
        Get a product by its slug.

        Args:
            slug (str): URL slug of the product

        Returns:
            Product: Product instance

        Raises:
            NotFoundError: If product not found
        """
        logger.debug(f"Getting product by slug: {slug}")
        try:
            return (
                Product.objects.select_related("category")
                .prefetch_related("product_variants", "reviews")
                .get(slug=slug)
            )
        except Product.DoesNotExist:
            raise NotFoundError(message="Product not found", details={"slug": slug})

    @staticmethod
    @log_service_call
    def get_related_products(product_id: str, limit: int = 4) -> QuerySet:
        """
        Get related products from the same category.

        Args:
            product_id (str): UUID of the product to find related products for
            limit (int): Maximum number of related products to return

        Returns:
            QuerySet: Related products from the same category
        """
        logger.debug(f"Getting related products for: {product_id}")
        try:
            product = Product.objects.get(id=product_id)
            return (
                Product.objects.filter(category=product.category, is_active=True)
                .exclude(id=product_id)
                .select_related("category")
                .prefetch_related("product_variants", "reviews")[:limit]
            )
        except Product.DoesNotExist:
            logger.warning(f"Product not found for related: {product_id}")
            return Product.objects.none()

    @staticmethod
    @log_service_call
    def update_product(product_id: str, data: dict) -> Product:
        """
        Update an existing product.

        Args:
            product_id (str): UUID of the product to update
            data (dict): Updated product data

        Returns:
            Product: Updated product instance

        Raises:
            Product.DoesNotExist: If product not found
        """
        logger.info(f"Updating product: {product_id}")
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            raise NotFoundError(
                message="Product not found", details={"product_id": product_id}
            )

        # Update fields
        allowed_fields = [
            "title",
            "slug",
            "sku",
            "description",
            "short_description",
            "price",
            "discounted_price",
            "stock_quantity",
            "category",
            "is_featured",
            "is_new_arrival",
            "is_best_seller",
            "is_active",
            "meta_title",
            "meta_description",
        ]

        for field in allowed_fields:
            if field in data:
                setattr(product, field, data[field])

        product.save()

        # Invalidate caches
        CacheService.invalidate_pattern("product:*")
        logger.info(f"Updated product: {product.id}")
        return product

    @staticmethod
    @log_service_call
    def delete_product(product_id: str) -> bool:
        """
        Delete a product.

        Args:
            product_id (str): UUID of the product to delete

        Returns:
            bool: True if deleted successfully

        Raises:
            NotFoundError: If product not found
        """
        logger.info(f"Deleting product: {product_id}")
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            raise NotFoundError(
                message="Product not found", details={"product_id": product_id}
            )
        product.delete()

        # Invalidate caches
        CacheService.invalidate_pattern("product:*")
        logger.info(f"Deleted product: {product_id}")
        return True

    @staticmethod
    @log_service_call
    def create_variant(data: dict) -> ProductVariant:
        """
        Create a new product variant and invalidate related product caches.

        Args:
            data (dict): Variant data including product, image, and optional
                         fields for sku, color, size, price_override, quantity,
                         and is_default

        Returns:
            ProductVariant: Created variant instance
        """
        logger.info(
            f"Creating variant for product: {data.get('product').id if data.get('product') else 'unknown'}"
        )

        variant = ProductVariant.objects.create(
            product=data["product"],
            sku=data.get("sku"),
            color=data.get("color"),
            size=data.get("size"),
            image=data["image"],
            price_override=data.get("price_override"),
            quantity=data.get("quantity", 0),
            is_default=data.get("is_default", False),
        )

        # Invalidate product caches
        CacheService.invalidate_pattern(f'product:{data["product"].id}:*')
        logger.info(f"Created variant: {variant.id}")
        return variant

    @staticmethod
    @log_service_call
    def get_variant_by_id(variant_id: str) -> ProductVariant:
        """
        Get a product variant by its ID.

        Args:
            variant_id (str): UUID of the variant

        Returns:
            ProductVariant: Variant instance

        Raises:
            NotFoundError: If variant not found
        """
        logger.debug(f"Getting variant by ID: {variant_id}")
        try:
            return ProductVariant.objects.select_related("product").get(id=variant_id)
        except ProductVariant.DoesNotExist:
            raise NotFoundError(
                message="Product variant not found", details={"variant_id": variant_id}
            )

    @staticmethod
    @log_service_call
    def update_variant(variant_id: str, data: dict) -> ProductVariant:
        """
        Update an existing product variant.

        Args:
            variant_id (str): UUID of the variant to update
            data (dict): Updated variant data

        Returns:
            ProductVariant: Updated variant instance

        Raises:
            ProductVariant.DoesNotExist: If variant not found
        """
        logger.info(f"Updating variant: {variant_id}")

        variant = ProductVariant.objects.get(id=variant_id)
        product_id = variant.product.id

        # Update fields
        allowed_fields = [
            "sku",
            "color",
            "size",
            "image",
            "price_override",
            "quantity",
            "is_default",
        ]

        for field in allowed_fields:
            if field in data:
                setattr(variant, field, data[field])

        variant.save()

        # Invalidate caches
        CacheService.invalidate_pattern(f"product:{product_id}:*")
        logger.info(f"Updated variant: {variant.id}")
        return variant

    @staticmethod
    @log_service_call
    def delete_variant(variant_id: str) -> bool:
        """
        Delete a product variant.

        Args:
            variant_id (str): UUID of the variant to delete

        Returns:
            bool: True if deleted successfully

        Raises:
            ProductVariant.DoesNotExist: If variant not found
        """
        logger.info(f"Deleting variant: {variant_id}")

        variant = ProductVariant.objects.get(id=variant_id)
        product_id = variant.product.id
        variant.delete()

        # Invalidate caches
        CacheService.invalidate_pattern(f"product:{product_id}:*")
        logger.info(f"Deleted variant: {variant_id}")
        return True

    @staticmethod
    @log_service_call
    @cache_result(ttl=300, key_prefix="product:featured")
    def get_featured_products() -> QuerySet:
        """
        Get featured products (cached for 5 minutes).

        Returns:
            QuerySet: Featured products with category and variants prefetched
        """
        return (
            Product.objects.filter(is_active=True, is_featured=True)
            .select_related("category")
            .prefetch_related("product_variants", "reviews")[:12]
        )

    @staticmethod
    @log_service_call
    def get_filtered_products(params: dict) -> QuerySet:
        """
        Get products with filtering, search, and sorting applied.

        Supports filtering by category slug, feature flags (is_featured,
        is_new_arrival, is_best_seller), price range, and full-text search.
        Results can be sorted by price (low/high) or newest first.

        Args:
            params (dict): Query parameters for filtering and sorting:
                - category (str): Category slug
                - is_featured (str): 'true' to filter featured products
                - is_new_arrival (str): 'true' to filter new arrivals
                - is_best_seller (str): 'true' to filter best sellers
                - min_price (str): Minimum price filter
                - max_price (str): Maximum price filter
                - search (str): Full-text search query
                - sort (str): Sort order ('price_low', 'price_high', 'newest')

        Returns:
            QuerySet: Filtered and sorted active products
        """
        logger.debug(f"Getting filtered products with params: {params}")
        queryset = (
            Product.objects.filter(is_active=True)
            .select_related("category")
            .prefetch_related("product_variants", "reviews")
        )

        # Filtering
        category_slug = params.get("category")
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        is_featured = params.get("is_featured")
        if is_featured:
            queryset = queryset.filter(is_featured=is_featured == "true")

        is_new_arrival = params.get("is_new_arrival")
        if is_new_arrival:
            queryset = queryset.filter(is_new_arrival=is_new_arrival == "true")

        is_best_seller = params.get("is_best_seller")
        if is_best_seller:
            queryset = queryset.filter(is_best_seller=is_best_seller == "true")

        min_price = params.get("min_price")
        max_price = params.get("max_price")
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        # Search
        search = params.get("search")
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(category__name__icontains=search)
            )

        # Ordering
        sort = params.get("sort")
        if sort == "price_low":
            queryset = queryset.order_by("price")
        elif sort == "price_high":
            queryset = queryset.order_by("-price")
        elif sort == "newest":
            queryset = queryset.order_by("-created_at")
        elif sort == "popular":
            queryset = queryset.annotate(
                review_count=Count("reviews", filter=Q(reviews__is_approved=True))
            ).order_by("-review_count")

        return queryset
