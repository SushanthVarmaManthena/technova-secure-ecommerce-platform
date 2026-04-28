"""
Blog models for TechNova e-commerce platform.

This module defines the BlogCategory and Blog models for managing
editorial content, articles, and blog posts.
"""

import uuid
from django.db import models
from django.conf import settings
from media_library.models import MediaImage


class BlogCategory(models.Model):
    """
    Category for grouping blog posts.

    Attributes:
        id (UUID): Unique category identifier
        name (str): Category display name
        slug (str): URL-friendly unique identifier
        created_at (DateTime): Creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Blog Categories"
        indexes = [
            models.Index(fields=["slug"]),
        ]

    def __str__(self):
        """Return the category name."""
        return self.name


class Blog(models.Model):
    """
    Blog post model for editorial content.

    Supports rich content, categorization, tagging, author attribution,
    and SEO metadata. Posts can be flagged as featured, popular, or active.

    Attributes:
        id (UUID): Unique post identifier
        title (str): Post title
        slug (str): URL-friendly unique identifier
        content (str): Full post content
        image (ForeignKey): Featured image
        category (ForeignKey): Post category
        author (ForeignKey): Post author (User)
        tags (list): JSON list of tags
        is_active (bool): Whether the post is published
        is_featured (bool): Whether the post is featured
        is_popular (bool): Whether the post is marked as popular
        meta_title (str): SEO meta title
        meta_description (str): SEO meta description
        created_at (DateTime): Creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, db_index=True)
    content = models.TextField()
    image = models.ForeignKey(
        MediaImage,
        related_name="blog_images",
        on_delete=models.PROTECT,
    )
    category = models.ForeignKey(
        BlogCategory, related_name="blogs", on_delete=models.CASCADE
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="blogs", on_delete=models.CASCADE
    )
    tags = models.JSONField(default=list, blank=True)

    # Flags
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    is_popular = models.BooleanField(default=False)

    # SEO
    meta_title = models.CharField(max_length=255, null=True, blank=True)
    meta_description = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["is_active"]),
            models.Index(fields=["is_featured"]),
        ]

    def __str__(self):
        """Return the blog post title."""
        return self.title
