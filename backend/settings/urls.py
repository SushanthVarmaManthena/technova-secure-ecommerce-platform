from django.urls import path
from .views import (
    SeoSettingDetailView,
    HeaderSettingDetailView,
    SeoSettingCreateView,
    HeaderSettingCreateView,
)

urlpatterns = [
    path('seo/', SeoSettingDetailView.as_view(), name='seo_settings'),
    path('header/', HeaderSettingDetailView.as_view(), name='header_settings'),
    path('admin/seo/create/', SeoSettingCreateView.as_view(), name='seo_settings_create'),
    path('admin/header/create/', HeaderSettingCreateView.as_view(), name='header_settings_create'),
]
