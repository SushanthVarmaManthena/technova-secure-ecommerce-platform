from rest_framework import serializers
from .models import SeoSetting, HeaderSetting
from core.utils import get_absolute_url


class SeoSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SeoSetting
        fields = (
            "id",
            "site_name",
            "site_title",
            "metadescription",
            "meta_keywords",
            "meta_image",
            "favicon",
            "email",
            "phone",
            "address",
            "created_at",
            "updated_at",
        )

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["meta_image"] = (
            get_absolute_url(instance.meta_image.url) if instance.meta_image else None
        )
        data["favicon"] = (
            get_absolute_url(instance.favicon.url) if instance.favicon else None
        )
        return data


class HeaderSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeaderSetting
        fields = (
            "id",
            "header_logo",
            "email_logo",
            "footer_logo",
            "created_at",
            "updated_at",
        )

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["header_logo"] = (
            get_absolute_url(instance.header_logo.url) if instance.header_logo else None
        )
        data["email_logo"] = (
            get_absolute_url(instance.email_logo.url) if instance.email_logo else None
        )
        data["footer_logo"] = (
            get_absolute_url(instance.footer_logo.url) if instance.footer_logo else None
        )
        return data
