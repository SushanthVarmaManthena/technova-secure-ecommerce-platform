"""
Review service for TechNova e-commerce platform.

This module provides business logic for product review management including
creation, retrieval, update, deletion, and approval workflows.
"""

import logging
from django.db.models import QuerySet, Avg, Count
from core.exceptions import NotFoundError
from core.logging import log_service_call
from ..models import Review

logger = logging.getLogger(__name__)


class ReviewService:
    """
    Service for managing product reviews.

    Provides methods for creating, retrieving, updating, and deleting
    reviews, as well as approval workflow and rating aggregation.
    """

    @staticmethod
    @log_service_call
    def create_review(data: dict, user) -> Review:
        """
        Create a new product review or update existing one.

        Args:
            data (dict): Review data including product, ratings,
                         comment, and optional is_approved flag
            user: User who is submitting the review

        Returns:
            Review: Created or updated review instance
        """
        product = data["product"]

        # Check if user already reviewed this product
        existing = Review.objects.filter(product=product, user=user).first()
        if existing:
            existing.ratings = data.get("ratings", 0)
            existing.comment = data.get("comment")
            existing.is_approved = data.get("is_approved", False)
            existing.save()
            logger.info(f"Updated existing review: {existing.id}")
            return existing

        logger.info(f"Creating review for product: {product.id}")

        review = Review.objects.create(
            product=product,
            user=user,
            ratings=data.get("ratings", 0),
            comment=data.get("comment"),
            is_approved=data.get("is_approved", False),
        )

        logger.info(f"Created review: {review.id}")
        return review

    @staticmethod
    @log_service_call
    def get_review_by_id(review_id: str) -> Review:
        """
        Get a review by its ID.

        Args:
            review_id (str): UUID of the review

        Returns:
            Review: Review instance

        Raises:
            NotFoundError: If review not found
        """
        logger.debug(f"Getting review by ID: {review_id}")
        try:
            return Review.objects.select_related("product", "user").get(id=review_id)
        except Review.DoesNotExist:
            raise NotFoundError(
                message="Review not found", details={"review_id": review_id}
            )

    @staticmethod
    @log_service_call
    def get_all_reviews() -> QuerySet:
        """
        Get all reviews ordered by creation date (newest first).

        Returns:
            QuerySet: All reviews
        """
        logger.debug("Getting all reviews")
        return Review.objects.select_related("product", "user").order_by("-created_at")

    @staticmethod
    @log_service_call
    def get_approved_reviews() -> QuerySet:
        """
        Get all approved reviews.

        Returns:
            QuerySet: Approved reviews only
        """
        logger.debug("Getting approved reviews")
        return (
            Review.objects.filter(is_approved=True)
            .select_related("product", "user")
            .order_by("-created_at")
        )

    @staticmethod
    @log_service_call
    def get_pending_reviews() -> QuerySet:
        """
        Get all pending (not approved) reviews.

        Returns:
            QuerySet: Pending reviews
        """
        logger.debug("Getting pending reviews")
        return (
            Review.objects.filter(is_approved=False)
            .select_related("product", "user")
            .order_by("-created_at")
        )

    @staticmethod
    @log_service_call
    def get_product_reviews(product_id: str) -> QuerySet:
        """
        Get all approved reviews for a specific product.

        Args:
            product_id (str): UUID of the product

        Returns:
            QuerySet: Approved reviews for the product
        """
        logger.debug(f"Getting reviews for product: {product_id}")
        return (
            Review.objects.filter(product_id=product_id, is_approved=True)
            .select_related("user")
            .order_by("-created_at")
        )

    @staticmethod
    @log_service_call
    def get_user_reviews(user_id: int) -> QuerySet:
        """
        Get all reviews by a specific user.

        Args:
            user_id (int): ID of the user

        Returns:
            QuerySet: Reviews by the user
        """
        logger.debug(f"Getting reviews for user: {user_id}")
        return (
            Review.objects.filter(user_id=user_id)
            .select_related("product")
            .order_by("-created_at")
        )

    @staticmethod
    @log_service_call
    def update_review(review_id: str, data: dict) -> Review:
        """
        Update an existing review.

        Args:
            review_id (str): UUID of the review to update
            data (dict): Updated review data

        Returns:
            Review: Updated review instance

        Raises:
            NotFoundError: If review not found
        """
        logger.info(f"Updating review: {review_id}")
        try:
            review = Review.objects.get(id=review_id)
        except Review.DoesNotExist:
            raise NotFoundError(
                message="Review not found", details={"review_id": review_id}
            )

        # Update fields
        allowed_fields = ["ratings", "comment", "is_approved"]

        for field in allowed_fields:
            if field in data:
                setattr(review, field, data[field])

        review.save()

        logger.info(f"Updated review: {review.id}")
        return review

    @staticmethod
    @log_service_call
    def approve_review(review_id: str) -> Review:
        """
        Approve a review.

        Args:
            review_id (str): UUID of the review to approve

        Returns:
            Review: Updated review instance

        Raises:
            Review.DoesNotExist: If review not found
        """
        logger.info(f"Approving review: {review_id}")

        review = Review.objects.get(id=review_id)
        review.is_approved = True
        review.save()

        logger.info(f"Approved review: {review.id}")

        try:
            from notifications.services.notification_service import NotificationService

            NotificationService.create_notification(
                user=review.user,
                title="Review Approved",
                message=f'Your review for "{review.product.title}" has been approved and is now visible.',
                notification_type="product",
            )
        except Exception as e:
            logger.warning(f"Could not send review approved notification: {e}")

        return review

    @staticmethod
    @log_service_call
    def delete_review(review_id: str) -> bool:
        """
        Delete a review.

        Args:
            review_id (str): UUID of the review to delete

        Returns:
            bool: True if deleted successfully

        Raises:
            NotFoundError: If review not found
        """
        logger.info(f"Deleting review: {review_id}")
        try:
            review = Review.objects.get(id=review_id)
        except Review.DoesNotExist:
            raise NotFoundError(
                message="Review not found", details={"review_id": review_id}
            )
        review.delete()

        logger.info(f"Deleted review: {review_id}")
        return True

    @staticmethod
    @log_service_call
    def get_product_average_rating(product_id: str) -> float:
        """
        Get the average rating for a product.

        Args:
            product_id (str): UUID of the product

        Returns:
            float: Average rating (0-5), returns 0 if no reviews
        """
        logger.debug(f"Getting average rating for product: {product_id}")

        result = Review.objects.filter(
            product_id=product_id, is_approved=True
        ).aggregate(Avg("ratings"))

        return result["ratings__avg"] or 0.0

    @staticmethod
    @log_service_call
    def get_product_rating_distribution(product_id: str) -> dict:
        """
        Get the distribution of ratings for a product.

        Args:
            product_id (str): UUID of the product

        Returns:
            dict: Distribution with keys 1-5 representing count per rating
        """
        logger.debug(f"Getting rating distribution for product: {product_id}")

        distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}

        reviews = (
            Review.objects.filter(product_id=product_id, is_approved=True)
            .values("ratings")
            .annotate(count=Count("id"))
        )

        for item in reviews:
            if item["ratings"] in distribution:
                distribution[item["ratings"]] = item["count"]

        return distribution
