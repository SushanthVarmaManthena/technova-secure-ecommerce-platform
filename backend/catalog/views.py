"""
Catalog API views for TechNova e-commerce platform.

This module provides API endpoints for listing, filtering, and retrieving
product catalog data including categories, products, variants, and reviews.
"""

import logging
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from .models import Category, Product, ProductVariant, Review
from .serializers import (
    CategorySerializer,
    ProductSerializer,
    ProductVariantSerializer,
    ReviewSerializer,
)
from .services import ProductService, CategoryService, ReviewService

logger = logging.getLogger(__name__)


class StandardPagination(PageNumberPagination):
    """Standard pagination class with configurable page size."""

    page_size = 12
    page_size_query_param = "page_size"
    max_page_size = 100


class CategoryListView(generics.ListAPIView):
    """
    List all product categories.

    Supports optional filtering to return only featured categories.

    GET /api/v1/catalog/categories/
    GET /api/v1/catalog/categories/?featured=true
    """

    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = StandardPagination

    def get_queryset(self):
        """Return categories, optionally filtered to featured only."""
        featured_only = self.request.query_params.get("featured") == "true"
        if featured_only:
            return CategoryService.get_featured_categories()
        return CategoryService.get_all_categories()


class CategoryDetailView(generics.RetrieveAPIView):
    """
    Retrieve a single category by slug.

    GET /api/v1/catalog/categories/<slug>/
    """

    serializer_class = CategorySerializer
    lookup_field = "slug"
    permission_classes = [permissions.AllowAny]

    def get_object(self):
        """Get category by slug via CategoryService."""
        slug = self.kwargs.get(self.lookup_field)
        return CategoryService.get_category_by_slug(slug)


class ProductListView(generics.ListAPIView):
    """
    List products with filtering, search, and sorting support.

    Supports filtering by category, feature flags, price range, and
    full-text search. Results can be sorted by price or creation date.

    GET /api/v1/catalog/products/
    GET /api/v1/catalog/products/?category=<slug>&search=<q>&sort=price_low
    """

    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = StandardPagination

    def get_queryset(self):
        """Return products filtered by query parameters."""
        return ProductService.get_filtered_products(self.request.query_params)


class ProductDetailView(generics.RetrieveAPIView):
    """
    Retrieve a single product by slug or ID.

    GET /api/v1/catalog/products/<slug>/  (by slug)
    GET /api/v1/catalog/products/<uuid>/ (by ID)
    """

    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_object(self):
        """Get product by slug or ID via ProductService."""
        # Check for UUID first (pk), then slug
        pk = self.kwargs.get("id")
        slug = self.kwargs.get("slug")

        if pk:
            return ProductService.get_product_by_id(str(pk))
        elif slug:
            return ProductService.get_product_by_slug(slug)
        else:
            from django.shortcuts import get_object_or_404
            from catalog.models import Product

            return get_object_or_404(Product)


class RelatedProductView(generics.ListAPIView):
    """
    List related products from the same category.

    Returns up to 4 products from the same category, excluding the
    specified product.

    GET /api/v1/catalog/products/<pk>/related/
    """

    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """Return related products from the same category via ProductService."""
        product_id = self.kwargs.get("pk")
        return ProductService.get_related_products(product_id)


class ReviewListView(generics.ListAPIView):
    """
    List approved product reviews.

    Can be filtered by product slug to show reviews for a specific product.

    GET /api/v1/catalog/reviews/
    GET /api/v1/catalog/reviews/?productSlug=<slug>
    """

    serializer_class = ReviewSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = StandardPagination

    def get_queryset(self):
        """Return approved reviews, optionally filtered by product slug."""
        slug = self.request.query_params.get("productSlug")
        queryset = Review.objects.filter(is_approved=True)
        if slug:
            queryset = queryset.filter(product__slug=slug)
        return queryset


class CustomerReviewListView(generics.ListAPIView):
    """
    List all reviews submitted by the authenticated user.

    GET /api/v1/catalog/reviews/me/
    """

    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardPagination

    def get_queryset(self):
        """Return reviews authored by the current user."""
        return Review.objects.filter(user=self.request.user).order_by("-created_at")


class ReviewCreateView(generics.CreateAPIView):
    """
    Create a new product review for the authenticated user.

    POST /api/v1/catalog/reviews/create/
    {
        "product": "<uuid>",
        "ratings": 5,
        "comment": "Great product!"
    }
    Requires authentication. Reviews are pending approval by default.
    """

    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        """Create a review with the current user as the reviewer."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data.copy()
        data.pop("user", None)
        review = ReviewService.create_review(data, user=request.user)
        output = self.get_serializer(review)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


# ==================== Admin API Views ====================


class CategoryCreateView(generics.CreateAPIView):
    """
    Admin endpoint to create a new product category.

    POST /api/v1/catalog/admin/categories/
    Requires admin authentication.
    """

    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Create a new category via CategoryService."""
        try:
            serializer = self.get_serializer(data=request.data)

            if not serializer.is_valid():
                logger.warning(f"Category validation failed: {serializer.errors}")
                return Response(
                    {"error": "Validation failed", "details": serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            category = CategoryService.create_category(serializer.validated_data)
            output = self.get_serializer(category)

            logger.info(f"Category created: {category.id}")

            headers = self.get_success_headers(output.data)
            return Response(
                output.data, status=status.HTTP_201_CREATED, headers=headers
            )

        except Exception as e:
            logger.error(f"Category create error: {str(e)}")
            raise


class CategoryUpdateView(generics.UpdateAPIView):
    """
    Admin endpoint to update a product category.

    PUT /api/v1/catalog/admin/categories/<uuid>/
    PATCH /api/v1/catalog/admin/categories/<uuid>/
    Requires admin authentication.
    """

    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return Category.objects.all()

    def update(self, request, *args, **kwargs):
        """Update a category via CategoryService."""
        category = self.get_object()
        serializer = self.get_serializer(
            category, data=request.data, partial=kwargs.get("partial", False)
        )
        serializer.is_valid(raise_exception=True)
        updated_category = CategoryService.update_category(
            str(category.id), serializer.validated_data
        )
        output = self.get_serializer(updated_category)
        return Response(output.data)


class CategoryDeleteView(generics.DestroyAPIView):
    """
    Admin endpoint to delete a product category.

    DELETE /api/v1/catalog/admin/categories/<uuid>/
    Requires admin authentication.
    """

    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return Category.objects.all()

    def destroy(self, request, *args, **kwargs):
        """Delete a category via CategoryService."""
        category = self.get_object()
        CategoryService.delete_category(str(category.id))
        return Response(status=status.HTTP_204_NO_CONTENT)


class CategoryTreeView(APIView):
    """
    Admin endpoint to get category tree structure.

    GET /api/v1/catalog/admin/categories/tree/
    Requires admin authentication.
    """

    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        """Get category tree via CategoryService."""
        tree = CategoryService.get_category_tree()
        return Response(tree)


class CategoryListAdminView(generics.ListAPIView):
    """
    Admin endpoint to list all categories (including inactive).

    GET /api/v1/catalog/admin/categories/all/
    Requires admin authentication.
    """

    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]
    pagination_class = StandardPagination

    def get_queryset(self):
        """Return all categories."""
        return Category.objects.all().order_by("name")


class CategoryDetailAdminView(generics.RetrieveAPIView):
    """
    Admin endpoint to retrieve a single category by ID.

    GET /api/v1/catalog/admin/categories/<uuid>/
    Requires admin authentication.
    """

    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return Category.objects.all()


class ProductCreateView(generics.CreateAPIView):
    """
    Admin endpoint to create a new product.

    POST /api/v1/catalog/admin/products/
    Requires admin authentication.
    """

    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Create a new product via ProductService."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = ProductService.create_product(serializer.validated_data)
        output = self.get_serializer(product)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class ProductUpdateView(generics.UpdateAPIView):
    """
    Admin endpoint to update a product.

    PUT /api/v1/catalog/admin/products/<uuid>/
    PATCH /api/v1/catalog/admin/products/<uuid>/
    Requires admin authentication.
    """

    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return Product.objects.all()

    def update(self, request, *args, **kwargs):
        """Update a product via ProductService."""
        product = self.get_object()
        serializer = self.get_serializer(
            product, data=request.data, partial=kwargs.get("partial", False)
        )
        serializer.is_valid(raise_exception=True)
        updated_product = ProductService.update_product(
            str(product.id), serializer.validated_data
        )
        output = self.get_serializer(updated_product)
        return Response(output.data)


class ProductDeleteView(generics.DestroyAPIView):
    """
    Admin endpoint to delete a product.

    DELETE /api/v1/catalog/admin/products/<uuid>/
    Requires admin authentication.
    """

    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return Product.objects.all()

    def destroy(self, request, *args, **kwargs):
        """Delete a product via ProductService."""
        product = self.get_object()
        ProductService.delete_product(str(product.id))
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductListAdminView(generics.ListAPIView):
    """
    Admin endpoint to list all products (including inactive).

    GET /api/v1/catalog/admin/products/
    Requires admin authentication.
    """

    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAdminUser]
    pagination_class = StandardPagination

    def get_queryset(self):
        """Return all products including inactive."""
        return (
            Product.objects.select_related("category")
            .prefetch_related("product_variants", "reviews")
            .all()
        )


class ProductDetailAdminView(generics.RetrieveAPIView):
    """
    Admin endpoint to retrieve a single product by ID.

    GET /api/v1/catalog/admin/products/<uuid>/
    Requires admin authentication.
    """

    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return (
            Product.objects.select_related("category")
            .prefetch_related("product_variants", "reviews")
            .all()
        )


class ProductVariantCreateView(generics.CreateAPIView):
    """
    Admin endpoint to create a new product variant.

    POST /api/v1/catalog/admin/variants/
    Requires admin authentication.
    """

    serializer_class = ProductVariantSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Create a new product variant via ProductService."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        variant = ProductService.create_variant(serializer.validated_data)
        output = self.get_serializer(variant)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class ProductVariantUpdateView(generics.UpdateAPIView):
    """
    Admin endpoint to update a product variant.

    PUT /api/v1/catalog/admin/variants/<uuid>/
    PATCH /api/v1/catalog/admin/variants/<uuid>/
    Requires admin authentication.
    """

    serializer_class = ProductVariantSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return ProductVariant.objects.all()

    def update(self, request, *args, **kwargs):
        """Update a variant via ProductService."""
        variant = self.get_object()
        serializer = self.get_serializer(
            variant, data=request.data, partial=kwargs.get("partial", False)
        )
        serializer.is_valid(raise_exception=True)
        updated_variant = ProductService.update_variant(
            str(variant.id), serializer.validated_data
        )
        output = self.get_serializer(updated_variant)
        return Response(output.data)


class ProductVariantDeleteView(generics.DestroyAPIView):
    """
    Admin endpoint to delete a product variant.

    DELETE /api/v1/catalog/admin/variants/<uuid>/
    Requires admin authentication.
    """

    serializer_class = ProductVariantSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return ProductVariant.objects.all()

    def destroy(self, request, *args, **kwargs):
        """Delete a variant via ProductService."""
        variant = self.get_object()
        ProductService.delete_variant(str(variant.id))
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductVariantListView(generics.ListAPIView):
    """
    Admin endpoint to list product variants.

    GET /api/v1/catalog/admin/variants/
    GET /api/v1/catalog/admin/variants/?product=<uuid>
    Requires admin authentication.
    """

    serializer_class = ProductVariantSerializer
    permission_classes = [permissions.IsAdminUser]
    pagination_class = StandardPagination

    def get_queryset(self):
        """Return variants, optionally filtered by product."""
        queryset = ProductVariant.objects.select_related("product").all()
        product_id = self.request.query_params.get("product")
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        return queryset


class ReviewUpdateView(generics.UpdateAPIView):
    """
    Admin endpoint to update a review.

    PUT /api/v1/catalog/admin/reviews/<uuid>/
    PATCH /api/v1/catalog/admin/reviews/<uuid>/
    Requires admin authentication.
    """

    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return Review.objects.all()

    def update(self, request, *args, **kwargs):
        """Update a review via ReviewService."""
        review = self.get_object()
        serializer = self.get_serializer(
            review, data=request.data, partial=kwargs.get("partial", False)
        )
        serializer.is_valid(raise_exception=True)
        updated_review = ReviewService.update_review(
            str(review.id), serializer.validated_data
        )
        output = self.get_serializer(updated_review)
        return Response(output.data)


class ReviewDeleteView(generics.DestroyAPIView):
    """
    Admin endpoint to delete a review.

    DELETE /api/v1/catalog/admin/reviews/<uuid>/
    Requires admin authentication.
    """

    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return Review.objects.all()

    def destroy(self, request, *args, **kwargs):
        """Delete a review via ReviewService."""
        review = self.get_object()
        ReviewService.delete_review(str(review.id))
        return Response(status=status.HTTP_204_NO_CONTENT)


class ReviewListAdminView(generics.ListAPIView):
    """
    Admin endpoint to list all reviews (including unapproved).

    GET /api/v1/catalog/admin/reviews/
    GET /api/v1/catalog/admin/reviews/?approved=true
    GET /api/v1/catalog/admin/reviews/?approved=false
    Requires admin authentication.
    """

    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAdminUser]
    pagination_class = StandardPagination

    def get_queryset(self):
        """Return all reviews, optionally filtered by approval status."""
        approved = self.request.query_params.get("approved")
        if approved == "true":
            return ReviewService.get_approved_reviews()
        elif approved == "false":
            return ReviewService.get_pending_reviews()
        return ReviewService.get_all_reviews()


class ReviewApproveView(APIView):
    """
    Admin endpoint to approve a review.

    POST /api/v1/catalog/admin/reviews/<uuid>/approve/
    Requires admin authentication.
    """

    permission_classes = [permissions.IsAdminUser]

    def post(self, request, review_id):
        """Approve a review via ReviewService."""
        review = ReviewService.approve_review(review_id)
        serializer = ReviewSerializer(review)
        return Response(serializer.data)
