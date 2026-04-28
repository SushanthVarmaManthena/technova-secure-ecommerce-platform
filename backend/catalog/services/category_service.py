"""
Category service for TechNova e-commerce platform.

This module provides business logic for category management including
creation, retrieval, update, deletion, and hierarchy operations.
"""

import logging
from django.db.models import QuerySet
from core.exceptions import NotFoundError
from core.logging import log_service_call
from ..models import Category

logger = logging.getLogger(__name__)


class CategoryService:
    """
    Service for managing product categories.

    Provides methods for creating, retrieving, updating, and deleting
    categories with support for hierarchical parent-child relationships.
    """

    @staticmethod
    def create_category(data: dict) -> Category:
        """
        Create a new category.

        Args:
            data (dict): Category data including name, slug, parent,
                        image, description, is_featured, and is_active

        Returns:
            Category: Created category instance

        Example:
            >>> data = {
            ...     'name': 'Electronics',
            ...     'slug': 'electronics',
            ...     'parent': parent_category,
            ...     'is_featured': True
            ... }
            >>> category = CategoryService.create_category(data)
        """
        logger.info(f"Creating category: {data.get('name')}")

        category = Category.objects.create(
            name=data["name"],
            slug=data["slug"],
            parent=data.get("parent"),
            image=data.get("image"),
            description=data.get("description"),
            is_featured=data.get("is_featured", False),
            is_active=data.get("is_active", True),
        )

        logger.info(f"Created category: {category.id}")
        return category

    @staticmethod
    def get_category_by_id(category_id: str) -> Category:
        """
        Get a category by its ID.

        Args:
            category_id (str): UUID of the category

        Returns:
            Category: Category instance

        Raises:
            NotFoundError: If category not found
        """
        logger.debug(f"Getting category by ID: {category_id}")
        try:
            return Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            raise NotFoundError(
                message="Category not found", details={"category_id": category_id}
            )

    @staticmethod
    def get_category_by_slug(slug: str) -> Category:
        """
        Get a category by its slug.

        Args:
            slug (str): Slug of the category

        Returns:
            Category: Category instance

        Raises:
            NotFoundError: If category not found
        """
        logger.debug(f"Getting category by slug: {slug}")
        try:
            return Category.objects.get(slug=slug)
        except Category.DoesNotExist:
            raise NotFoundError(message="Category not found", details={"slug": slug})

    @staticmethod
    def get_all_categories() -> QuerySet:
        """
        Get all categories ordered by name.

        Returns:
            QuerySet: All categories
        """
        logger.debug("Getting all categories")
        return Category.objects.all().order_by("name")

    @staticmethod
    def get_active_categories() -> QuerySet:
        """
        Get all active categories ordered by name.

        Returns:
            QuerySet: Active categories only
        """
        logger.debug("Getting active categories")
        return Category.objects.filter(is_active=True).order_by("name")

    @staticmethod
    def get_featured_categories() -> QuerySet:
        """
        Get featured active categories.

        Returns:
            QuerySet: Featured active categories
        """
        logger.debug("Getting featured categories")
        return Category.objects.filter(is_featured=True, is_active=True).order_by(
            "name"
        )

    @staticmethod
    def get_root_categories() -> QuerySet:
        """
        Get categories without a parent (root level categories).

        Returns:
            QuerySet: Root categories
        """
        logger.debug("Getting root categories")
        return Category.objects.filter(parent__isnull=True, is_active=True).order_by(
            "name"
        )

    @staticmethod
    def get_subcategories(parent_id: str) -> QuerySet:
        """
        Get subcategories of a parent category.

        Args:
            parent_id (str): UUID of the parent category

        Returns:
            QuerySet: Subcategories
        """
        logger.debug(f"Getting subcategories for parent: {parent_id}")
        return Category.objects.filter(parent_id=parent_id, is_active=True).order_by(
            "name"
        )

    @staticmethod
    def update_category(category_id: str, data: dict) -> Category:
        """
        Update an existing category.

        Args:
            category_id (str): UUID of the category to update
            data (dict): Updated category data

        Returns:
            Category: Updated category instance

        Raises:
            NotFoundError: If category not found
        """
        logger.info(f"Updating category: {category_id}")
        try:
            category = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            raise NotFoundError(
                message="Category not found", details={"category_id": category_id}
            )

        # Update fields
        for field in [
            "name",
            "slug",
            "parent",
            "image",
            "description",
            "is_featured",
            "is_active",
        ]:
            if field in data:
                setattr(category, field, data[field])

        category.save()

        logger.info(f"Updated category: {category.id}")
        return category

    @staticmethod
    def delete_category(category_id: str) -> bool:
        """
        Delete a category.

        Args:
            category_id (str): UUID of the category to delete

        Returns:
            bool: True if deleted successfully

        Raises:
            NotFoundError: If category not found
        """
        logger.info(f"Deleting category: {category_id}")
        try:
            category = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            raise NotFoundError(
                message="Category not found", details={"category_id": category_id}
            )
        category.delete()

        logger.info(f"Deleted category: {category_id}")
        return True

    @staticmethod
    def get_category_tree() -> list:
        """
        Get all categories organized in a tree structure.

        Returns:
            list: List of categories with their children nested
        """
        logger.debug("Building category tree")

        root_categories = Category.objects.filter(
            parent__isnull=True, is_active=True
        ).order_by("name")

        def build_tree(category: Category) -> dict:
            """Recursively build category tree."""
            children = Category.objects.filter(
                parent=category, is_active=True
            ).order_by("name")
            return {
                "id": str(category.id),
                "name": category.name,
                "slug": category.slug,
                "children": [build_tree(child) for child in children],
            }

        return [build_tree(cat) for cat in root_categories]
