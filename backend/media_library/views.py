"""
Media library API views for TechNova e-commerce platform.

This module provides admin API endpoints for uploading and managing
media files and images with enhanced variant support.
"""

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.http import Http404
from django.shortcuts import get_object_or_404
from .models import MediaFile, MediaImage, ImageVariant
from .serializers import (
    MediaFileSerializer,
    MediaImageSerializer,
    MediaImageCreateSerializer,
    MediaImageBulkCreateSerializer,
    MediaImageUpdateSerializer,
    MediaStatisticsSerializer,
    CleanupResultSerializer,
    ImageVariantSerializer,
)
from .services import MediaService, ImageVariantService


# ==================== Admin API Views - MediaFile ====================


class MediaFileCreateView(generics.CreateAPIView):
    """
    Admin endpoint to upload a new media file.

    POST /api/v1/media/admin/files/
    Requires admin authentication.
    Accepts multipart/form-data with a 'file' field.
    """

    serializer_class = MediaFileSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Create a new media file record via MediaService."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            media_file = MediaService.create_file(
                serializer.validated_data, user=request.user
            )
            output = self.get_serializer(media_file)
            headers = self.get_success_headers(output.data)
            return Response(
                output.data, status=status.HTTP_201_CREATED, headers=headers
            )
        except ValueError as e:
            return Response(
                {"error": "Validation failed", "details": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class MediaFileListAdminView(generics.ListAPIView):
    """
    Admin endpoint to list all media files.

    GET /api/v1/media/admin/files/
    Requires admin authentication.
    """

    serializer_class = MediaFileSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        """Return all media files."""
        return MediaService.get_all_files()


class MediaFileDetailAdminView(generics.RetrieveAPIView):
    """
    Admin endpoint to retrieve a media file by ID.

    GET /api/v1/media/admin/files/<uuid>/
    Requires admin authentication.
    """

    serializer_class = MediaFileSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return MediaFile.objects.all()


class MediaFileUpdateView(generics.UpdateAPIView):
    """
    Admin endpoint to update a media file.

    PUT /api/v1/media/admin/files/<uuid>/update/
    PATCH /api/v1/media/admin/files/<uuid>/update/
    Requires admin authentication.
    """

    serializer_class = MediaFileSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return MediaFile.objects.all()

    def update(self, request, *args, **kwargs):
        """Update a media file via MediaService."""
        media_file = self.get_object()
        serializer = self.get_serializer(
            media_file, data=request.data, partial=kwargs.get("partial", False)
        )
        serializer.is_valid(raise_exception=True)
        updated_file = MediaService.update_file(
            str(media_file.id), serializer.validated_data, user=request.user
        )
        output = self.get_serializer(updated_file)
        return Response(output.data)


class MediaFileDeleteView(generics.DestroyAPIView):
    """
    Admin endpoint to delete a media file.

    DELETE /api/v1/media/admin/files/<uuid>/delete/
    Requires admin authentication.
    """

    serializer_class = MediaFileSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return MediaFile.objects.all()

    def destroy(self, request, *args, **kwargs):
        """Delete a media file via MediaService."""
        media_file = self.get_object()
        MediaService.delete_file(str(media_file.id), user=request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ==================== Admin API Views - MediaImage ====================


class MediaImageCreateView(generics.ListCreateAPIView):
    """
    Admin endpoint to upload a new media image with automatic variant generation.

    GET /api/v1/media/admin/images/ - List all images
    POST /api/v1/media/admin/images/ - Create new image
    Requires admin authentication.
    Accepts multipart/form-data with an 'image' field.
    """

    permission_classes = [permissions.IsAdminUser]

    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method == "POST":
            return MediaImageCreateSerializer
        return MediaImageSerializer

    def get_queryset(self):
        """Return all media images for GET requests."""
        return MediaService.get_all_images()

    def create(self, request, *args, **kwargs):
        """Create a new media image record with variants via MediaService."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            # Extract generate_variants flag and content_type
            generate_variants = serializer.validated_data.pop("generate_variants", True)
            content_type = serializer.validated_data.pop("content_type", None)

            # Create image via service
            media_image = MediaService.create_image(
                serializer.validated_data,
                generate_variants=generate_variants,
                content_type=content_type,
                user=request.user,
            )

            # Return full representation with variants
            output = MediaImageSerializer(media_image)
            headers = self.get_success_headers(output.data)
            return Response(
                output.data, status=status.HTTP_201_CREATED, headers=headers
            )
        except ValueError as e:
            return Response(
                {"error": "Validation failed", "details": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class MediaImageBulkCreateView(generics.CreateAPIView):
    """
    Admin endpoint to upload multiple images in bulk.

    POST /api/v1/media/admin/images/bulk/
    Requires admin authentication.
    Accepts multipart/form-data with multiple 'images' fields.
    """

    serializer_class = MediaImageBulkCreateSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Create multiple media images in bulk."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            # Extract data from serializer
            images = serializer.validated_data["images"]
            alt_texts = serializer.validated_data.get("alt_texts", [])
            titles = serializer.validated_data.get("titles", [])
            generate_variants = serializer.validated_data.get("generate_variants", True)
            content_type = serializer.validated_data.get("content_type", None)

            # Prepare data for bulk creation
            images_data = []
            for i, image in enumerate(images):
                image_data = {
                    "image": image,
                    "alt_text": alt_texts[i] if i < len(alt_texts) else "",
                    "title": titles[i] if i < len(titles) else "",
                }
                images_data.append(image_data)

            # Create images via service
            media_images = MediaService.create_images_bulk(
                images_data,
                generate_variants=generate_variants,
                content_type=content_type,
                user=request.user,
            )

            # Return full representations with variants
            output = MediaImageSerializer(media_images, many=True)
            return Response(
                {"count": len(media_images), "images": output.data},
                status=status.HTTP_201_CREATED,
            )
        except ValueError as e:
            return Response(
                {"error": "Validation failed", "details": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class MediaImageListAdminView(generics.ListAPIView):
    """
    Admin endpoint to list all media images.

    GET /api/v1/media/admin/images/
    Requires admin authentication.
    """

    serializer_class = MediaImageSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        """Return all media images."""
        return MediaService.get_all_images()


class MediaImageDetailAdminView(generics.RetrieveAPIView):
    """
    Admin endpoint to retrieve a media image by ID.

    GET /api/v1/media/admin/images/<uuid>/
    Requires admin authentication.
    """

    serializer_class = MediaImageSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return MediaImage.objects.all()


class MediaImageUpdateView(generics.UpdateAPIView):
    """
    Admin endpoint to update a media image metadata.

    PUT /api/v1/media/admin/images/<uuid>/update/
    PATCH /api/v1/media/admin/images/<uuid>/update/
    Requires admin authentication.
    """

    serializer_class = MediaImageUpdateSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return MediaImage.objects.all()

    def update(self, request, *args, **kwargs):
        """Update a media image via MediaService."""
        media_image = self.get_object()
        serializer = self.get_serializer(
            media_image, data=request.data, partial=kwargs.get("partial", False)
        )
        serializer.is_valid(raise_exception=True)

        # Update via service
        updated_image = MediaService.update_image(
            str(media_image.id), serializer.validated_data, user=request.user
        )
        output = MediaImageSerializer(updated_image)
        return Response(output.data)


class MediaImageDeleteView(generics.DestroyAPIView):
    """
    Admin endpoint to delete a media image and all variants.

    DELETE /api/v1/media/admin/images/<uuid>/delete/
    Requires admin authentication.
    """

    serializer_class = MediaImageSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return MediaImage.objects.all()

    def destroy(self, request, *args, **kwargs):
        """Delete a media image and all variants via MediaService."""
        media_image = self.get_object()
        MediaService.delete_image(str(media_image.id), user=request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ==================== Variant-Specific Views ====================


class MediaImageVariantView(generics.RetrieveAPIView):
    """
    Admin endpoint to retrieve a specific image variant.

    GET /api/v1/media/admin/images/<uuid>/variants/<size_name>/
    Requires admin authentication.
    """

    serializer_class = ImageVariantSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_object(self):
        """Get specific variant or create on-demand."""
        image_id = self.kwargs["image_id"]
        size_name = self.kwargs["size_name"]

        try:
            media_image = MediaImage.objects.get(id=image_id)
        except MediaImage.DoesNotExist:
            raise Http404("MediaImage not found")

        # Try to get existing variant
        try:
            return ImageVariant.objects.get(
                parent_image=media_image, size_name=size_name
            )
        except ImageVariant.DoesNotExist:
            # Create on-demand if auto-generation is enabled
            variant = ImageVariantService.create_variant(media_image, size_name)
            if variant:
                return variant
            raise Http404("Variant not found and could not be created")


class RegenerateVariantsView(generics.GenericAPIView):
    """
    Admin endpoint to regenerate variants for an image.

    POST /api/v1/media/admin/images/<uuid>/regenerate-variants/
    """

    permission_classes = [permissions.IsAdminUser]
    lookup_field = "image_id"
    lookup_url_kwarg = "image_id"

    def get_queryset(self):
        return MediaImage.objects.all()

    def post(self, request, *args, **kwargs):
        """Regenerate variants for an image."""
        try:
            media_image = MediaImage.objects.get(id=kwargs["image_id"])
        except MediaImage.DoesNotExist:
            return Response(
                {"error": "MediaImage not found"}, status=status.HTTP_404_NOT_FOUND
            )

        size_names = request.data.get(
            "size_names"
        )  # Optional: specific sizes to regenerate

        try:
            variants = ImageVariantService.regenerate_variants(
                media_image, size_names, user=request.user
            )
            return Response(
                {
                    "message": f"Regenerated {len(variants)} variants",
                    "variants": ImageVariantSerializer(
                        list(variants.values()), many=True
                    ).data,
                }
            )
        except Exception as e:
            return Response(
                {"error": f"Failed to regenerate variants: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# ==================== Utility Views ====================


class MediaStatisticsView(generics.GenericAPIView):
    """
    Admin endpoint to get media library statistics.

    GET /api/v1/media/admin/statistics/
    """

    permission_classes = [permissions.IsAdminUser]
    serializer_class = MediaStatisticsSerializer

    def get(self, request, *args, **kwargs):
        """Get media library statistics."""
        stats = MediaService.get_media_statistics()
        serializer = self.get_serializer(stats)
        return Response(serializer.data)


class CleanupOrphanedFilesView(generics.GenericAPIView):
    """
    Admin endpoint to cleanup orphaned files and empty directories.

    POST /api/v1/media/admin/cleanup/
    """

    permission_classes = [permissions.IsAdminUser]
    serializer_class = CleanupResultSerializer

    def post(self, request, *args, **kwargs):
        """Cleanup orphaned files and empty directories."""
        dry_run = request.data.get("dry_run", False)

        try:
            result = MediaService.cleanup_orphaned_files(dry_run=dry_run)
            serializer = self.get_serializer(result)

            message = (
                "Cleanup completed" if not dry_run else "Cleanup simulation completed"
            )
            if result.get("directories_removed", 0) > 0:
                message += (
                    f" (removed {result['directories_removed']} empty directories)"
                )

            return Response({"message": message, "result": serializer.data})
        except Exception as e:
            return Response(
                {"error": f"Cleanup failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class CleanupEmptyDirectoriesView(generics.GenericAPIView):
    """
    Admin endpoint to cleanup only empty directories.

    POST /api/v1/media/admin/cleanup/directories/
    """

    permission_classes = [permissions.IsAdminUser]

    def post(self, request, *args, **kwargs):
        """Cleanup only empty directories."""
        dry_run = request.data.get("dry_run", False)

        try:
            from ..storage import MediaStorageManager

            storage_manager = MediaStorageManager()
            result = storage_manager.cleanup_empty_directories_only(dry_run=dry_run)

            message = (
                "Directory cleanup completed"
                if not dry_run
                else "Directory cleanup simulation completed"
            )

            return Response({"message": message, "result": result})
        except Exception as e:
            return Response(
                {"error": f"Directory cleanup failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
