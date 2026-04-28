"""
Content service for TechNova e-commerce platform.

This module provides business logic for managing homepage content
including hero banners, hero sliders, countdown timers, testimonials,
and promotional banners.
"""

import logging
from django.db.models import QuerySet
from core.exceptions import NotFoundError
from core.logging import log_service_call
from ..models import HeroBanner, HeroSlider, Countdown, Testimonial, PromotionalBanner

logger = logging.getLogger(__name__)


class ContentService:
    """
    Service for managing homepage and marketing content.

    Provides methods for creating, retrieving, updating, and deleting
    hero banners, hero sliders, and countdown timers.
    """

    # ==================== Hero Banner Methods ====================

    @staticmethod
    @log_service_call
    def create_hero_banner(data: dict):
        """
        Create a new hero banner.

        Args:
            data (dict): Banner data containing image, title, and optional
                         subtitle, link, product, and is_active fields

        Returns:
            HeroBanner: Created hero banner instance
        """
        logger.info(f"Creating hero banner: {data.get('title')}")

        banner = HeroBanner.objects.create(
            image=data["image"],
            title=data["title"],
            subtitle=data.get("subtitle"),
            link=data.get("link"),
            product=data.get("product"),
            is_active=data.get("is_active", True),
        )

        logger.info(f"Created hero banner: {banner.id}")
        return banner

    @staticmethod
    @log_service_call
    def get_hero_banner_by_id(banner_id: str):
        """
        Get a hero banner by its ID.

        Args:
            banner_id (str): UUID of the banner

        Returns:
            HeroBanner: Banner instance

        Raises:
            NotFoundError: If banner not found
        """
        logger.debug(f"Getting hero banner by ID: {banner_id}")
        try:
            return HeroBanner.objects.select_related("product").get(id=banner_id)
        except HeroBanner.DoesNotExist:
            raise NotFoundError(
                message="Hero banner not found", details={"banner_id": banner_id}
            )

    @staticmethod
    @log_service_call
    def get_all_hero_banners() -> QuerySet:
        """
        Get all hero banners.

        Returns:
            QuerySet: All HeroBanner instances
        """
        logger.debug("Getting all hero banners")
        return (
            HeroBanner.objects.select_related("product").all().order_by("-created_at")
        )

    @staticmethod
    @log_service_call
    def get_active_hero_banners() -> QuerySet:
        """
        Retrieve all active hero banners.

        Returns:
            QuerySet: Active HeroBanner instances with related product prefetched
        """
        logger.debug("Getting active hero banners")
        return HeroBanner.objects.filter(is_active=True).select_related("product")

    @staticmethod
    @log_service_call
    def update_hero_banner(banner_id: str, data: dict):
        """
        Update an existing hero banner.

        Args:
            banner_id (str): UUID of the banner to update
            data (dict): Updated banner data

        Returns:
            HeroBanner: Updated banner instance

        Raises:
            HeroBanner.DoesNotExist: If banner not found
        """
        logger.info(f"Updating hero banner: {banner_id}")
        try:
            banner = HeroBanner.objects.get(id=banner_id)
        except HeroBanner.DoesNotExist:
            raise NotFoundError(
                message="Hero banner not found", details={"banner_id": banner_id}
            )

        # Update fields
        allowed_fields = ["image", "title", "subtitle", "link", "product", "is_active"]
        for field in allowed_fields:
            if field in data:
                setattr(banner, field, data[field])

        banner.save()

        logger.info(f"Updated hero banner: {banner.id}")
        return banner

    @staticmethod
    @log_service_call
    def delete_hero_banner(banner_id: str) -> bool:
        """
        Delete a hero banner.

        Args:
            banner_id (str): UUID of the banner to delete

        Returns:
            bool: True if deleted successfully

        Raises:
            NotFoundError: If banner not found
        """
        logger.info(f"Deleting hero banner: {banner_id}")
        try:
            banner = HeroBanner.objects.get(id=banner_id)
        except HeroBanner.DoesNotExist:
            raise NotFoundError(
                message="Hero banner not found", details={"banner_id": banner_id}
            )
        banner.delete()

        logger.info(f"Deleted hero banner: {banner_id}")
        return True

    # ==================== Hero Slider Methods ====================

    @staticmethod
    @log_service_call
    def create_hero_slider(data: dict):
        """
        Create a new hero slider slide.

        Args:
            data (dict): Slider data containing image, title, and optional
                         subtitle, link, product, order, and is_active fields

        Returns:
            HeroSlider: Created hero slider instance
        """
        logger.info(f"Creating hero slider: {data.get('title')}")

        slider = HeroSlider.objects.create(
            image=data["image"],
            title=data["title"],
            subtitle=data.get("subtitle"),
            link=data.get("link"),
            product=data.get("product"),
            order=data.get("order", 0),
            is_active=data.get("is_active", True),
        )

        logger.info(f"Created hero slider: {slider.id}")
        return slider

    @staticmethod
    @log_service_call
    def get_hero_slider_by_id(slider_id: str):
        """
        Get a hero slider by its ID.

        Args:
            slider_id (str): UUID of the slider

        Returns:
            HeroSlider: Slider instance

        Raises:
            NotFoundError: If slider not found
        """
        logger.debug(f"Getting hero slider by ID: {slider_id}")
        try:
            return HeroSlider.objects.select_related("product").get(id=slider_id)
        except HeroSlider.DoesNotExist:
            raise NotFoundError(
                message="Hero slider not found", details={"slider_id": slider_id}
            )

    @staticmethod
    @log_service_call
    def get_all_hero_sliders() -> QuerySet:
        """
        Get all hero slider slides.

        Returns:
            QuerySet: All HeroSlider instances
        """
        logger.debug("Getting all hero sliders")
        return (
            HeroSlider.objects.select_related("product")
            .all()
            .order_by("order", "-created_at")
        )

    @staticmethod
    @log_service_call
    def get_active_hero_sliders() -> QuerySet:
        """
        Retrieve all active hero slider slides ordered by display order.

        Returns:
            QuerySet: Active HeroSlider instances with related product prefetched
        """
        logger.debug("Getting active hero sliders")
        return (
            HeroSlider.objects.filter(is_active=True)
            .select_related("product")
            .order_by("order")
        )

    @staticmethod
    @log_service_call
    def update_hero_slider(slider_id: str, data: dict):
        """
        Update an existing hero slider slide.

        Args:
            slider_id (str): UUID of the slider to update
            data (dict): Updated slider data

        Returns:
            HeroSlider: Updated slider instance

        Raises:
            HeroSlider.DoesNotExist: If slider not found
        """
        logger.info(f"Updating hero slider: {slider_id}")
        try:
            slider = HeroSlider.objects.get(id=slider_id)
        except HeroSlider.DoesNotExist:
            raise NotFoundError(
                message="Hero slider not found", details={"slider_id": slider_id}
            )

        # Update fields
        allowed_fields = [
            "image",
            "title",
            "subtitle",
            "link",
            "product",
            "order",
            "is_active",
        ]
        for field in allowed_fields:
            if field in data:
                setattr(slider, field, data[field])

        slider.save()

        logger.info(f"Updated hero slider: {slider.id}")
        return slider

    @staticmethod
    @log_service_call
    def delete_hero_slider(slider_id: str) -> bool:
        """
        Delete a hero slider slide.

        Args:
            slider_id (str): UUID of the slider to delete

        Returns:
            bool: True if deleted successfully

        Raises:
            HeroSlider.DoesNotExist: If slider not found
        """
        logger.info(f"Deleting hero slider: {slider_id}")
        try:
            slider = HeroSlider.objects.get(id=slider_id)
        except HeroSlider.DoesNotExist:
            raise NotFoundError(
                message="Hero slider not found", details={"slider_id": slider_id}
            )
        slider.delete()

        logger.info(f"Deleted hero slider: {slider_id}")
        return True

        slider = HeroSlider.objects.get(id=slider_id)
        slider.delete()

        logger.info(f"Deleted hero slider: {slider_id}")
        return True

    # ==================== Countdown Methods ====================

    @staticmethod
    @log_service_call
    def create_countdown(data: dict):
        """
        Create a new countdown timer.

        Args:
            data (dict): Countdown data containing expire_date, title, product,
                         and optional is_active field

        Returns:
            Countdown: Created countdown instance
        """
        logger.info(f"Creating countdown: {data.get('title')}")

        countdown = Countdown.objects.create(
            expire_date=data["expire_date"],
            title=data["title"],
            product=data["product"],
            is_active=data.get("is_active", True),
        )

        logger.info(f"Created countdown: {countdown.id}")
        return countdown

    @staticmethod
    @log_service_call
    def get_countdown_by_id(countdown_id: str):
        """
        Get a countdown timer by its ID.

        Args:
            countdown_id (str): UUID of the countdown

        Returns:
            Countdown: Countdown instance

        Raises:
            NotFoundError: If countdown not found
        """
        logger.debug(f"Getting countdown by ID: {countdown_id}")
        try:
            return Countdown.objects.select_related("product").get(id=countdown_id)
        except Countdown.DoesNotExist:
            raise NotFoundError(
                message="Countdown not found", details={"countdown_id": countdown_id}
            )

    @staticmethod
    @log_service_call
    def get_all_countdowns() -> QuerySet:
        """
        Get all countdown timers.

        Returns:
            QuerySet: All Countdown instances
        """
        logger.debug("Getting all countdowns")
        return Countdown.objects.select_related("product").all().order_by("-created_at")

    @staticmethod
    @log_service_call
    def get_active_countdowns() -> QuerySet:
        """
        Retrieve all active countdown timers.

        Returns:
            QuerySet: Active Countdown instances with related product prefetched
        """
        logger.debug("Getting active countdowns")
        return Countdown.objects.filter(is_active=True).select_related("product")

    @staticmethod
    @log_service_call
    def update_countdown(countdown_id: str, data: dict):
        """
        Update an existing countdown timer.

        Args:
            countdown_id (str): UUID of the countdown to update
            data (dict): Updated countdown data

        Returns:
            Countdown: Updated countdown instance

        Raises:
            Countdown.DoesNotExist: If countdown not found
        """
        logger.info(f"Updating countdown: {countdown_id}")
        try:
            countdown = Countdown.objects.get(id=countdown_id)
        except Countdown.DoesNotExist:
            raise NotFoundError(
                message="Countdown not found", details={"countdown_id": countdown_id}
            )

        countdown = Countdown.objects.get(id=countdown_id)

        # Update fields
        allowed_fields = ["expire_date", "title", "product", "is_active"]
        for field in allowed_fields:
            if field in data:
                setattr(countdown, field, data[field])

        countdown.save()

        logger.info(f"Updated countdown: {countdown.id}")
        return countdown

    @staticmethod
    @log_service_call
    def delete_countdown(countdown_id: str) -> bool:
        """
        Delete a countdown timer.

        Args:
            countdown_id (str): UUID of the countdown to delete

        Returns:
            bool: True if deleted successfully

        Raises:
            NotFoundError: If countdown not found
        """
        logger.info(f"Deleting countdown: {countdown_id}")
        try:
            countdown = Countdown.objects.get(id=countdown_id)
        except Countdown.DoesNotExist:
            raise NotFoundError(
                message="Countdown not found", details={"countdown_id": countdown_id}
            )
        countdown.delete()

        logger.info(f"Deleted countdown: {countdown_id}")
        return True

    # ==================== Testimonial Methods ====================

    @staticmethod
    @log_service_call
    def get_active_testimonials() -> QuerySet:
        """
        Retrieve all active testimonials ordered by display order.

        Returns:
            QuerySet: Active Testimonial instances
        """
        logger.debug("Getting active testimonials")
        return Testimonial.objects.filter(is_active=True).order_by(
            "order", "-created_at"
        )

    @staticmethod
    @log_service_call
    def get_all_testimonials() -> QuerySet:
        """
        Get all testimonials.

        Returns:
            QuerySet: All Testimonial instances
        """
        logger.debug("Getting all testimonials")
        return Testimonial.objects.all().order_by("order", "-created_at")

    # ==================== Promotional Banner Methods ====================

    @staticmethod
    @log_service_call
    def get_active_promotional_banners() -> QuerySet:
        """
        Retrieve all active promotional banners ordered by display order.

        Returns:
            QuerySet: Active PromotionalBanner instances with product and variants prefetched
        """
        logger.debug("Getting active promotional banners")
        return (
            PromotionalBanner.objects.filter(is_active=True)
            .select_related("product")
            .prefetch_related("product__product_variants")
            .order_by("order", "-created_at")
        )

    @staticmethod
    @log_service_call
    def get_featured_promotional_banners() -> QuerySet:
        """
        Retrieve featured promotional banners for the promotional slider.
        Returns banners of type 'featured' or 'small' for slider display.

        Returns:
            QuerySet: Featured PromotionalBanner instances with product and variants prefetched
        """
        logger.debug("Getting featured promotional banners")
        return (
            PromotionalBanner.objects.filter(
                is_active=True, banner_type__in=["featured", "small"]
            )
            .select_related("product")
            .prefetch_related("product__product_variants")
            .order_by("order", "-created_at")[:5]
        )  # Limit to 5 for slider

    @staticmethod
    @log_service_call
    def get_promotional_banners_by_type(banner_type: str) -> QuerySet:
        """
        Retrieve promotional banners by type.

        Args:
            banner_type (str): Type of banner ('large', 'small', 'featured')

        Returns:
            QuerySet: PromotionalBanner instances of specified type with product and variants prefetched
        """
        logger.debug(f"Getting promotional banners by type: {banner_type}")
        return (
            PromotionalBanner.objects.filter(is_active=True, banner_type=banner_type)
            .select_related("product")
            .prefetch_related("product__product_variants")
            .order_by("order", "-created_at")
        )
