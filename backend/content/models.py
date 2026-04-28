"""
Content models for TechNova e-commerce platform.

This module defines models for homepage and marketing content including
hero banners, hero sliders, countdown timers, testimonials, and promotional banners.
"""

import uuid
from django.db import models
from catalog.models import Product
from media_library.models import MediaImage


class HeroBanner(models.Model):
    """
    Full-width hero banner for homepage or marketing pages.

    Displays a large image with optional title, subtitle, and CTA link.
    Can be linked to a specific product.

    Attributes:
        id (UUID): Unique banner identifier
        image (ForeignKey): Banner image
        title (str): Banner headline text
        subtitle (str): Optional subheadline text
        link (str): Optional Call-to-Action URL
        product (ForeignKey): Optional linked product
        is_active (bool): Whether the banner is displayed
        created_at (DateTime): Creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    image = models.ForeignKey(
        MediaImage,
        related_name="hero_banner_images",
        on_delete=models.PROTECT,
    )
    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=255, null=True, blank=True)
    link = models.CharField(max_length=255, null=True, blank=True)
    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL, null=True, blank=True
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        """Return the banner title."""
        return self.title


class HeroSlider(models.Model):
    """
    Carousel slide for homepage hero sliders.

    Part of a rotating slideshow displayed on the homepage.
    Slides are ordered by the order field and can be linked to products.

    Attributes:
        id (UUID): Unique slider identifier
        image (ForeignKey): Slide image
        title (str): Slide headline text
        subtitle (str): Optional subheadline text
        link (str): Optional CTA URL
        product (ForeignKey): Optional linked product
        order (int): Display order in the carousel
        is_active (bool): Whether the slide is active
        created_at (DateTime): Creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    image = models.ForeignKey(
        MediaImage,
        related_name="hero_slider_images",
        on_delete=models.PROTECT,
    )
    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=255, null=True, blank=True)
    link = models.CharField(max_length=255, null=True, blank=True)
    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL, null=True, blank=True
    )
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "-created_at"]
        indexes = [
            models.Index(fields=["is_active"]),
            models.Index(fields=["order"]),
        ]

    def __str__(self):
        """Return the slider title."""
        return self.title


class Countdown(models.Model):
    """
    Countdown timer for limited-time promotions linked to a product.

    Displays a countdown to an expiry date to create urgency for deals.

    Attributes:
        id (UUID): Unique countdown identifier
        expire_date (DateTime): When the countdown expires
        title (str): Promotion title
        product (ForeignKey): Product being promoted
        is_active (bool): Whether the countdown is active
        created_at (DateTime): Creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    expire_date = models.DateTimeField()
    title = models.CharField(max_length=255)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["is_active"]),
            models.Index(fields=["expire_date"]),
        ]

    def __str__(self):
        """Return the countdown title with expiry date."""
        return f"{self.title} - {self.expire_date}"


class Testimonial(models.Model):
    """
    Customer testimonials and reviews for homepage display.

    Stores customer feedback and testimonials to build trust and credibility.

    Attributes:
        id (UUID): Unique testimonial identifier
        review (str): The testimonial text/review content
        author_name (str): Name of the person giving the testimonial
        author_role (str): Job title or role of the author
        author_image (ForeignKey): Optional profile image of the author
        order (int): Display order for testimonials
        is_active (bool): Whether the testimonial is displayed
        created_at (DateTime): Creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    review = models.TextField()
    author_name = models.CharField(max_length=255)
    author_role = models.CharField(max_length=255)
    author_image = models.ForeignKey(
        MediaImage,
        related_name="testimonial_author_images",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "-created_at"]
        indexes = [
            models.Index(fields=["is_active"]),
            models.Index(fields=["order"]),
        ]

    def __str__(self):
        """Return the author name and truncated review."""
        return f"{self.author_name} - {self.review[:50]}..."


class PromotionalBanner(models.Model):
    """
    Promotional banners for marketing campaigns and special offers.

    Used in promotional sliders and marketing sections throughout the site.

    Attributes:
        id (UUID): Unique banner identifier
        title (str): Banner title/headline
        subtitle (str): Optional subtitle text
        description (str): Optional detailed description
        image (ForeignKey): Banner image
        link (str): Call-to-action URL
        button_text (str): Text for the CTA button
        background_color (str): Optional background color hex code
        text_color (str): Optional text color hex code
        discount (str): Optional discount text (e.g., "50% OFF")
        banner_type (str): Type of banner (large, small, featured)
        right_align (bool): Whether content should be right-aligned
        button_color (str): Optional button color classes
        order (int): Display order
        is_active (bool): Whether the banner is active
        created_at (DateTime): Creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    BANNER_TYPE_CHOICES = [
        ("large", "Large Banner"),
        ("small", "Small Banner"),
        ("featured", "Featured Banner"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    image = models.ForeignKey(
        MediaImage,
        related_name="promotional_banner_images",
        on_delete=models.PROTECT,
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Optional product this banner promotes",
    )
    link = models.CharField(max_length=500)
    button_text = models.CharField(max_length=100)
    background_color = models.CharField(
        max_length=7, null=True, blank=True, help_text="Hex color code (e.g., #F6F7FB)"
    )
    text_color = models.CharField(
        max_length=7, null=True, blank=True, help_text="Hex color code (e.g., #1C2434)"
    )
    discount = models.CharField(max_length=100, null=True, blank=True)
    banner_type = models.CharField(
        max_length=20, choices=BANNER_TYPE_CHOICES, default="small"
    )
    right_align = models.BooleanField(default=False)
    button_color = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="CSS classes for button styling",
    )
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "-created_at"]
        indexes = [
            models.Index(fields=["is_active"]),
            models.Index(fields=["banner_type"]),
            models.Index(fields=["order"]),
        ]

    def __str__(self):
        """Return the banner title and type."""
        return f"{self.title} ({self.get_banner_type_display()})"
