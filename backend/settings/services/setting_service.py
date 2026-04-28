from ..models import SeoSetting, HeaderSetting


class SettingService:
    @staticmethod
    def create_seo_settings(data):
        return SeoSetting.objects.create(
            site_name=data.get("site_name", "TechNova"),
            site_title=data.get("site_title"),
            metadescription=data.get("metadescription"),
            meta_keywords=data.get("meta_keywords"),
            meta_image=data.get("meta_image"),
            favicon=data.get("favicon"),
            email=data.get("email"),
            phone=data.get("phone"),
            address=data.get("address"),
        )

    @staticmethod
    def create_header_settings(data):
        return HeaderSetting.objects.create(
            header_logo=data["header_logo"],
            email_logo=data["email_logo"],
            footer_logo=data.get("footer_logo"),
        )

    @staticmethod
    def get_seo_settings():
        return SeoSetting.objects.first()

    @staticmethod
    def get_header_settings():
        return HeaderSetting.objects.first()
