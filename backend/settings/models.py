import uuid
from django.db import models
from media_library.models import MediaImage


class SeoSetting(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    site_name = models.CharField(max_length=255, default="TechNova")
    site_title = models.CharField(max_length=255, null=True, blank=True)
    metadescription = models.TextField(null=True, blank=True)
    meta_keywords = models.CharField(max_length=255, null=True, blank=True)
    meta_image = models.ForeignKey(
        MediaImage,
        related_name="seo_meta_images",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    favicon = models.ForeignKey(
        MediaImage,
        related_name="seo_favicons",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    # Contact Info
    email = models.EmailField(null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    address = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.site_name


class HeaderSetting(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    header_logo = models.ForeignKey(
        MediaImage,
        related_name="header_logos",
        on_delete=models.PROTECT,
    )
    email_logo = models.ForeignKey(
        MediaImage,
        related_name="email_logos",
        on_delete=models.PROTECT,
    )
    footer_logo = models.ForeignKey(
        MediaImage,
        related_name="footer_logos",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
