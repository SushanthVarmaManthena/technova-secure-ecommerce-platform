"""
Catalog models for TechNova e-commerce platform.

This module defines the Category, Product, ProductVariant, and Review models
for managing the product catalog and customer reviews.
"""

import uuid
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from media_library.models import MediaImage


def validate_positive_price(value):
    """Validate that price is positive."""
    if value < 0:
        raise ValidationError("Price must be positive")


def validate_discount_price(value):
    """Validate that discount price is positive."""
    if value is not None and value < 0:
        raise ValidationError("Discount price must be positive")


class ActiveManager(models.Manager):
    """Manager that returns only active records."""

    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)


class FeaturedManager(models.Manager):
    """Manager that returns only featured records."""

    def get_queryset(self):
        return super().get_queryset().filter(is_featured=True, is_active=True)


class Category(models.Model):
    """
    Product category supporting hierarchical parent-child relationships.

    Attributes:
        id (UUID): Unique category identifier
        name (str): Category display name
        slug (str): URL-friendly unique identifier
        parent (ForeignKey): Optional parent category for hierarchy
        image (ForeignKey): Category image (optional)
        description (str): Category description (optional)
        is_featured (bool): Whether to highlight this category
        is_active (bool): Whether the category is active
        created_at (DateTime): Creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, db_index=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children",
    )
    image = models.ForeignKey(
        MediaImage,
        related_name="category_images",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    description = models.TextField(null=True, blank=True)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Custom managers
    objects = models.Manager()  # Default manager
    active = ActiveManager()  # Active categories only
    featured = FeaturedManager()  # Featured active categories

    class Meta:
        verbose_name_plural = "Categories"
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["is_featured", "is_active"]),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(name__isnull=False) & ~models.Q(name=""),
                name="category_name_not_empty",
            ),
        ]

    def __str__(self):
        """Return the category name."""
        return self.name

    def clean(self):
        """Validate that category doesn't have itself as parent."""
        if self.parent and self.parent.id == self.id:
            raise ValidationError("Category cannot be its own parent")


class Product(models.Model):
    """
    Product model representing an item available for purchase.

    Supports pricing with optional discounts, inventory tracking,
    categorization, feature flags, and SEO metadata.

    Attributes:
        id (UUID): Unique product identifier
        title (str): Product title
        slug (str): URL-friendly unique identifier
        sku (str): Stock-keeping unit identifier
        description (str): Full product description
        short_description (str): Summary description for listings
        price (Decimal): Standard price
        discounted_price (Decimal): Sale price (optional)
        stock_quantity (int): Available inventory count (renamed from quantity)
        category (ForeignKey): Product category
        is_featured (bool): Featured product flag
        is_new_arrival (bool): New arrival flag
        is_best_seller (bool): Best seller flag
        is_active (bool): Whether the product is published
        meta_title (str): SEO meta title
        meta_description (str): SEO meta description
        created_at (DateTime): Creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, db_index=True)
    sku = models.CharField(max_length=100, unique=True, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    short_description = models.TextField(null=True, blank=True)
    price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[validate_positive_price]
    )
    discounted_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_discount_price],
    )
    stock_quantity = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    category = models.ForeignKey(
        Category, related_name="products", on_delete=models.CASCADE
    )

    # Flags
    is_featured = models.BooleanField(default=False)
    is_new_arrival = models.BooleanField(default=True)
    is_best_seller = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    # SEO
    meta_title = models.CharField(max_length=255, null=True, blank=True)
    meta_description = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Custom managers
    objects = models.Manager()  # Default manager
    active = ActiveManager()  # Active products only
    featured = FeaturedManager()  # Featured active products

    class Meta:
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["sku"]),
            models.Index(fields=["is_featured", "is_active"]),
            models.Index(fields=["is_new_arrival", "is_active"]),
            models.Index(fields=["is_best_seller", "is_active"]),
            models.Index(fields=["price"]),
            models.Index(fields=["stock_quantity"]),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(price__gte=0), name="product_price_positive"
            ),
            models.CheckConstraint(
                check=models.Q(discounted_price__isnull=True)
                | models.Q(discounted_price__gte=0),
                name="product_discount_price_positive",
            ),
            models.CheckConstraint(
                check=models.Q(discounted_price__isnull=True)
                | models.Q(discounted_price__lt=models.F("price")),
                name="product_discount_less_than_price",
            ),
            models.CheckConstraint(
                check=models.Q(stock_quantity__gte=0), name="product_stock_non_negative"
            ),
        ]

    def __str__(self):
        """Return the product title."""
        return self.title

    def clean(self):
        """Validate product data."""
        if self.discounted_price and self.discounted_price >= self.price:
            raise ValidationError("Discounted price must be less than regular price")

    def get_effective_price(self):
        """Get the current effective price (discounted if available)."""
        return self.discounted_price if self.discounted_price else self.price

    def is_in_stock(self):
        """Check if product is in stock."""
        return self.stock_quantity > 0

    def is_low_stock(self, threshold=10):
        """Check if product stock is below threshold."""
        return 0 < self.stock_quantity <= threshold

    def reserve_inventory(self, quantity):
        """
        Reserve inventory for an order.

        Args:
            quantity: Amount to reserve

        Raises:
            ValidationError: If insufficient stock
        """
        if self.stock_quantity < quantity:
            raise ValidationError(
                f"Insufficient stock. Available: {self.stock_quantity}, Requested: {quantity}"
            )
        self.stock_quantity -= quantity
        self.save(update_fields=["stock_quantity"])

    def release_inventory(self, quantity):
        """
        Release reserved inventory (e.g., on order cancellation).

        Args:
            quantity: Amount to release
        """
        self.stock_quantity += quantity
        self.save(update_fields=["stock_quantity"])


class ProductVariant(models.Model):
    """
    Product variant representing a specific combination of color, size, and SKU.

    Allows a product to have multiple variants with optional price overrides
    and independent inventory tracking.

    Attributes:
        id (UUID): Unique variant identifier
        product (ForeignKey): Parent product
        sku (str): Stock-keeping unit identifier (unique, optional)
        color (str): Color variant (optional)
        size (str): Size variant (optional)
        image (ForeignKey): Variant-specific image
        price_override (Decimal): Override price for this variant (optional)
        quantity (int): Available inventory for this variant
        is_default (bool): Whether this is the default variant
        created_at (DateTime): Creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(
        Product, related_name="product_variants", on_delete=models.CASCADE
    )
    sku = models.CharField(max_length=100, unique=True, null=True, blank=True)
    color = models.CharField(max_length=50, null=True, blank=True)
    size = models.CharField(max_length=50, null=True, blank=True)
    image = models.ForeignKey(
        MediaImage,
        related_name="variant_images",
        on_delete=models.PROTECT,
    )
    price_override = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_positive_price],
    )
    quantity = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(price_override__isnull=True)
                | models.Q(price_override__gte=0),
                name="variant_price_override_positive",
            ),
            models.CheckConstraint(
                check=models.Q(quantity__gte=0), name="variant_quantity_non_negative"
            ),
        ]

    def __str__(self):
        """Return a descriptive string for the variant."""
        return f"{self.product.title} - {self.color} - {self.size}"


class ApprovedReviewManager(models.Manager):
    """Manager that returns only approved reviews."""

    def get_queryset(self):
        return super().get_queryset().filter(is_approved=True)


class Review(models.Model):
    """
    Customer review for a product.

    Supports ratings and text comments with an approval workflow
    to moderate content before it appears publicly.

    Attributes:
        id (UUID): Unique review identifier
        product (ForeignKey): Reviewed product
        user (ForeignKey): Reviewing user
        ratings (int): Star rating (1-5)
        comment (str): Review text
        is_approved (bool): Whether the review has been approved for display
        created_at (DateTime): Review creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(
        Product, related_name="reviews", on_delete=models.CASCADE
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="reviews", on_delete=models.CASCADE
    )
    ratings = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Custom managers
    objects = models.Manager()  # Default manager
    approved = ApprovedReviewManager()  # Approved reviews only

    class Meta:
        indexes = [
            models.Index(fields=["is_approved"]),
            models.Index(fields=["product", "is_approved"]),
            models.Index(fields=["ratings"]),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(ratings__gte=1) & models.Q(ratings__lte=5),
                name="review_rating_range",
            ),
            models.UniqueConstraint(
                fields=["product", "user"], name="one_review_per_user_per_product"
            ),
        ]

    def __str__(self):
        """Return a string describing this review."""
        return f"{self.user.email} review on {self.product.title}"
