"""
Content API views for TechNova e-commerce platform.

This module provides API endpoints for retrieving and creating homepage
content including hero banners, hero sliders, countdown timers, testimonials,
and promotional banners.
"""

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import HeroBanner, HeroSlider, Countdown, Testimonial, PromotionalBanner
from .serializers import (
    HeroBannerSerializer,
    HeroSliderSerializer,
    CountdownSerializer,
    TestimonialSerializer,
    PromotionalBannerSerializer,
)
from .services import ContentService


# ==================== Public API Views ====================


class HeroBannerListView(generics.ListAPIView):
    """
    List all active hero banners.

    GET /api/v1/content/hero-banners/
    """

    serializer_class = HeroBannerSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """Return all currently active hero banners."""
        return ContentService.get_active_hero_banners()


class HeroSliderListView(generics.ListAPIView):
    """
    List all active hero slider slides, ordered by their display order.

    GET /api/v1/content/hero-sliders/
    """

    serializer_class = HeroSliderSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """Return all currently active hero slider slides."""
        return ContentService.get_active_hero_sliders()


class CountdownListView(generics.ListAPIView):
    """
    List all active countdown timers.

    GET /api/v1/content/countdowns/
    """

    serializer_class = CountdownSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """Return all currently active countdown timers."""
        return ContentService.get_active_countdowns()


class TestimonialListView(generics.ListAPIView):
    """
    List all active testimonials, ordered by their display order.

    GET /api/v1/content/testimonials/
    """

    serializer_class = TestimonialSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """Return all currently active testimonials."""
        return ContentService.get_active_testimonials()


class PromotionalBannerListView(generics.ListAPIView):
    """
    List all active promotional banners, ordered by their display order.

    GET /api/v1/content/promotional-banners/
    """

    serializer_class = PromotionalBannerSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """Return all currently active promotional banners."""
        return ContentService.get_active_promotional_banners()


class FeaturedPromotionsView(generics.ListAPIView):
    """
    List featured promotional banners for the promotional slider.

    GET /api/v1/content/featured-promotions/
    """

    serializer_class = PromotionalBannerSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """Return featured promotional banners."""
        return ContentService.get_featured_promotional_banners()


# ==================== Admin API Views - Hero Banner ====================


class HeroBannerCreateView(generics.CreateAPIView):
    """
    Admin endpoint to create a new hero banner.

    POST /api/v1/content/admin/hero-banners/
    Requires admin authentication.
    """

    serializer_class = HeroBannerSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Create a new hero banner via ContentService."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        banner = ContentService.create_hero_banner(serializer.validated_data)
        output = self.get_serializer(banner)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class HeroBannerListAdminView(generics.ListAPIView):
    """
    Admin endpoint to list all hero banners (including inactive).

    GET /api/v1/content/admin/hero-banners/all/
    Requires admin authentication.
    """

    serializer_class = HeroBannerSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        """Return all hero banners."""
        return ContentService.get_all_hero_banners()


class HeroBannerDetailAdminView(generics.RetrieveAPIView):
    """
    Admin endpoint to retrieve a hero banner by ID.

    GET /api/v1/content/admin/hero-banners/<uuid>/
    Requires admin authentication.
    """

    serializer_class = HeroBannerSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return HeroBanner.objects.all()


class HeroBannerUpdateView(generics.UpdateAPIView):
    """
    Admin endpoint to update a hero banner.

    PUT /api/v1/content/admin/hero-banners/<uuid>/update/
    PATCH /api/v1/content/admin/hero-banners/<uuid>/update/
    Requires admin authentication.
    """

    serializer_class = HeroBannerSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return HeroBanner.objects.all()

    def update(self, request, *args, **kwargs):
        """Update a hero banner via ContentService."""
        banner = self.get_object()
        serializer = self.get_serializer(
            banner, data=request.data, partial=kwargs.get("partial", False)
        )
        serializer.is_valid(raise_exception=True)
        updated_banner = ContentService.update_hero_banner(
            str(banner.id), serializer.validated_data
        )
        output = self.get_serializer(updated_banner)
        return Response(output.data)


class HeroBannerDeleteView(generics.DestroyAPIView):
    """
    Admin endpoint to delete a hero banner.

    DELETE /api/v1/content/admin/hero-banners/<uuid>/delete/
    Requires admin authentication.
    """

    serializer_class = HeroBannerSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return HeroBanner.objects.all()

    def destroy(self, request, *args, **kwargs):
        """Delete a hero banner via ContentService."""
        banner = self.get_object()
        ContentService.delete_hero_banner(str(banner.id))
        return Response(status=status.HTTP_204_NO_CONTENT)


# ==================== Admin API Views - Hero Slider ====================


class HeroSliderCreateView(generics.CreateAPIView):
    """
    Admin endpoint to create a new hero slider slide.

    POST /api/v1/content/admin/hero-sliders/
    Requires admin authentication.
    """

    serializer_class = HeroSliderSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Create a new hero slider slide via ContentService."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        slider = ContentService.create_hero_slider(serializer.validated_data)
        output = self.get_serializer(slider)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class HeroSliderListAdminView(generics.ListAPIView):
    """
    Admin endpoint to list all hero slider slides (including inactive).

    GET /api/v1/content/admin/hero-sliders/all/
    Requires admin authentication.
    """

    serializer_class = HeroSliderSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        """Return all hero slider slides."""
        return ContentService.get_all_hero_sliders()


class HeroSliderDetailAdminView(generics.RetrieveAPIView):
    """
    Admin endpoint to retrieve a hero slider by ID.

    GET /api/v1/content/admin/hero-sliders/<uuid>/
    Requires admin authentication.
    """

    serializer_class = HeroSliderSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return HeroSlider.objects.all()


class HeroSliderUpdateView(generics.UpdateAPIView):
    """
    Admin endpoint to update a hero slider slide.

    PUT /api/v1/content/admin/hero-sliders/<uuid>/update/
    PATCH /api/v1/content/admin/hero-sliders/<uuid>/update/
    Requires admin authentication.
    """

    serializer_class = HeroSliderSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return HeroSlider.objects.all()

    def update(self, request, *args, **kwargs):
        """Update a hero slider via ContentService."""
        slider = self.get_object()
        serializer = self.get_serializer(
            slider, data=request.data, partial=kwargs.get("partial", False)
        )
        serializer.is_valid(raise_exception=True)
        updated_slider = ContentService.update_hero_slider(
            str(slider.id), serializer.validated_data
        )
        output = self.get_serializer(updated_slider)
        return Response(output.data)


class HeroSliderDeleteView(generics.DestroyAPIView):
    """
    Admin endpoint to delete a hero slider slide.

    DELETE /api/v1/content/admin/hero-sliders/<uuid>/delete/
    Requires admin authentication.
    """

    serializer_class = HeroSliderSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return HeroSlider.objects.all()

    def destroy(self, request, *args, **kwargs):
        """Delete a hero slider via ContentService."""
        slider = self.get_object()
        ContentService.delete_hero_slider(str(slider.id))
        return Response(status=status.HTTP_204_NO_CONTENT)


# ==================== Admin API Views - Countdown ====================


class CountdownCreateView(generics.CreateAPIView):
    """
    Admin endpoint to create a new countdown timer.

    POST /api/v1/content/admin/countdowns/
    Requires admin authentication.
    """

    serializer_class = CountdownSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Create a new countdown timer via ContentService."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        countdown = ContentService.create_countdown(serializer.validated_data)
        output = self.get_serializer(countdown)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class CountdownListAdminView(generics.ListAPIView):
    """
    Admin endpoint to list all countdown timers (including inactive).

    GET /api/v1/content/admin/countdowns/all/
    Requires admin authentication.
    """

    serializer_class = CountdownSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        """Return all countdown timers."""
        return ContentService.get_all_countdowns()


class CountdownDetailAdminView(generics.RetrieveAPIView):
    """
    Admin endpoint to retrieve a countdown timer by ID.

    GET /api/v1/content/admin/countdowns/<uuid>/
    Requires admin authentication.
    """

    serializer_class = CountdownSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return Countdown.objects.all()


class CountdownUpdateView(generics.UpdateAPIView):
    """
    Admin endpoint to update a countdown timer.

    PUT /api/v1/content/admin/countdowns/<uuid>/update/
    PATCH /api/v1/content/admin/countdowns/<uuid>/update/
    Requires admin authentication.
    """

    serializer_class = CountdownSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return Countdown.objects.all()

    def update(self, request, *args, **kwargs):
        """Update a countdown via ContentService."""
        countdown = self.get_object()
        serializer = self.get_serializer(
            countdown, data=request.data, partial=kwargs.get("partial", False)
        )
        serializer.is_valid(raise_exception=True)
        updated_countdown = ContentService.update_countdown(
            str(countdown.id), serializer.validated_data
        )
        output = self.get_serializer(updated_countdown)
        return Response(output.data)


class CountdownDeleteView(generics.DestroyAPIView):
    """
    Admin endpoint to delete a countdown timer.

    DELETE /api/v1/content/admin/countdowns/<uuid>/delete/
    Requires admin authentication.
    """

    serializer_class = CountdownSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return Countdown.objects.all()

    def destroy(self, request, *args, **kwargs):
        """Delete a countdown via ContentService."""
        countdown = self.get_object()
        ContentService.delete_countdown(str(countdown.id))
        return Response(status=status.HTTP_204_NO_CONTENT)
