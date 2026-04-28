"""
Blog API views for TechNova e-commerce platform.

This module provides API endpoints for listing and retrieving blog posts
and categories, as well as admin endpoints for creating new content.
"""

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .serializers import BlogSerializer, BlogCategorySerializer
from .services import BlogService, BlogCategoryService


class BlogListView(generics.ListAPIView):
    """
    List all published blog posts with optional filtering.

    Supports filtering by category slug, featured flag, popular flag,
    and full-text search via query parameter 'q'.

    GET /api/v1/blog/
    GET /api/v1/blog/?category=<slug>&is_featured=true&q=<search>
    """

    serializer_class = BlogSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """Return published blog posts filtered by query parameters."""
        return BlogService.get_published_posts(self.request.query_params)


class BlogDetailView(generics.RetrieveAPIView):
    """
    Retrieve a single published blog post by slug.

    GET /api/v1/blog/<slug>/
    """

    queryset = BlogService.get_published_posts({})
    serializer_class = BlogSerializer
    lookup_field = "slug"
    permission_classes = [permissions.AllowAny]


class BlogCategoryListView(generics.ListAPIView):
    """
    List all blog categories with their post counts.

    GET /api/v1/blog/categories/
    """

    serializer_class = BlogCategorySerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """Return all categories annotated with active post counts."""
        return BlogCategoryService.get_all_with_counts()


class RecentBlogListView(generics.ListAPIView):
    """
    List the most recent published blog posts.

    Returns the latest 3 blog posts ordered by creation date.

    GET /api/v1/blog/recent/
    """

    serializer_class = BlogSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """Return the most recent published posts."""
        return BlogService.get_recent_posts()


class BlogCategoryCreateView(generics.CreateAPIView):
    """
    Admin endpoint to create a new blog category.

    POST /api/v1/blog/categories/create/
    Requires admin authentication.
    """

    serializer_class = BlogCategorySerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Create a new blog category via BlogCategoryService."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = BlogCategoryService.create_category(serializer.validated_data)
        output = self.get_serializer(category)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class BlogCreateView(generics.CreateAPIView):
    """
    Admin endpoint to create a new blog post.

    POST /api/v1/blog/create/
    Requires admin authentication. The authenticated user is set as the author.
    """

    serializer_class = BlogSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Create a new blog post with the current user as author."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        blog = BlogService.create_post(serializer.validated_data, author=request.user)
        output = self.get_serializer(blog)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)
