"""
Blog service for TechNova e-commerce platform.

This module provides business logic for blog post management including
creation, retrieval, and filtering of published posts.
"""

import logging
from django.db import models
from ..models import Blog

logger = logging.getLogger(__name__)


class BlogService:
    """
    Service for managing blog posts.

    Provides methods for creating posts, retrieving published posts
    with filtering support, and getting recent posts.
    """

    @staticmethod
    def create_post(data, author):
        """
        Create a new blog post.

        Args:
            data (dict): Post data including title, slug, content, image,
                         category, tags, flags, and SEO fields
            author (User): Author user instance

        Returns:
            Blog: Created blog post instance
        """
        logger.info(f"Creating blog post: {data.get('title')} by user {author.id}")
        post = Blog.objects.create(
            title=data["title"],
            slug=data["slug"],
            content=data["content"],
            image=data["image"],
            category=data["category"],
            author=author,
            tags=data.get("tags", []),
            is_active=data.get("is_active", True),
            is_featured=data.get("is_featured", False),
            is_popular=data.get("is_popular", False),
            meta_title=data.get("meta_title"),
            meta_description=data.get("meta_description"),
        )
        logger.info(f"Created blog post: {post.id}")
        return post

    @staticmethod
    def get_published_posts(params):
        """
        Get published blog posts with optional filtering.

        Supports filtering by search query, category slug, featured flag,
        and popular flag via query parameters.

        Args:
            params (dict): Query parameters for filtering:
                - q (str): Full-text search query
                - category (str): Category slug filter
                - is_featured (str): 'true' to filter featured posts
                - is_popular (str): 'true' to filter popular posts

        Returns:
            QuerySet: Filtered and ordered active blog posts
        """
        logger.debug(f"Fetching published posts with params: {params}")
        queryset = Blog.objects.filter(is_active=True).select_related(
            "category", "author"
        )

        search_query = params.get("q")
        if search_query:
            logger.debug(f"Applying search filter: {search_query}")
            queryset = queryset.filter(
                models.Q(title__icontains=search_query)
                | models.Q(content__icontains=search_query)
            )

        category_slug = params.get("category")
        if category_slug:
            logger.debug(f"Applying category filter: {category_slug}")
            queryset = queryset.filter(category__slug=category_slug)

        if params.get("is_featured") == "true":
            queryset = queryset.filter(is_featured=True)

        if params.get("is_popular") == "true":
            queryset = queryset.filter(is_popular=True)

        return queryset.order_by("-created_at")

    @staticmethod
    def get_recent_posts(limit=3):
        """
        Get the most recent published blog posts.

        Args:
            limit (int): Maximum number of posts to return (default: 3)

        Returns:
            QuerySet: Most recent active blog posts
        """
        logger.debug(f"Fetching {limit} recent posts")
        return Blog.objects.filter(is_active=True).order_by("-created_at")[:limit]
