"""
Blog category service for TechNova e-commerce platform.

This module provides business logic for blog category management
including creation and retrieval with post count annotations.
"""

from django.db import models
from ..models import BlogCategory


class BlogCategoryService:
    """
    Service for managing blog categories.

    Provides methods for creating categories and retrieving them
    with annotations for post counts.
    """

    @staticmethod
    def create_category(data):
        """
        Create a new blog category.

        Args:
            data (dict): Category data containing name and slug

        Returns:
            BlogCategory: Created blog category instance
        """
        return BlogCategory.objects.create(
            name=data["name"],
            slug=data["slug"],
        )

    @staticmethod
    def get_all_with_counts():
        """
        Get all blog categories annotated with active post counts.

        Returns:
            QuerySet: Blog categories ordered by name with post_count annotation
        """
        return BlogCategory.objects.annotate(
            post_count=models.Count("blogs", filter=models.Q(blogs__is_active=True))
        ).order_by("name")
