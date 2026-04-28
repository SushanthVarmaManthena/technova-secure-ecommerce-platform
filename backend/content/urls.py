from django.urls import path
from .views import (
    # Public endpoints
    HeroBannerListView,
    HeroSliderListView,
    CountdownListView,
    TestimonialListView,
    PromotionalBannerListView,
    FeaturedPromotionsView,
    # Admin endpoints - Hero Banner
    HeroBannerCreateView,
    HeroBannerListAdminView,
    HeroBannerDetailAdminView,
    HeroBannerUpdateView,
    HeroBannerDeleteView,
    # Admin endpoints - Hero Slider
    HeroSliderCreateView,
    HeroSliderListAdminView,
    HeroSliderDetailAdminView,
    HeroSliderUpdateView,
    HeroSliderDeleteView,
    # Admin endpoints - Countdown
    CountdownCreateView,
    CountdownListAdminView,
    CountdownDetailAdminView,
    CountdownUpdateView,
    CountdownDeleteView,
)

urlpatterns = [
    # Public endpoints
    path('hero-banners/', HeroBannerListView.as_view(), name='hero_banner_list'),
    path('hero-sliders/', HeroSliderListView.as_view(), name='hero_slider_list'),
    path('countdowns/', CountdownListView.as_view(), name='countdown_list'),
    path('testimonials/', TestimonialListView.as_view(), name='testimonial_list'),
    path('promotional-banners/', PromotionalBannerListView.as_view(), name='promotional_banner_list'),
    path('featured-promotions/', FeaturedPromotionsView.as_view(), name='featured_promotions'),
    
    # Admin endpoints - Hero Banner
    path('admin/hero-banners/', HeroBannerListAdminView.as_view(), name='hero_banner_list_admin'),
    path('admin/hero-banners/create/', HeroBannerCreateView.as_view(), name='hero_banner_create'),
    path('admin/hero-banners/<uuid:id>/', HeroBannerDetailAdminView.as_view(), name='hero_banner_detail_admin'),
    path('admin/hero-banners/<uuid:id>/update/', HeroBannerUpdateView.as_view(), name='hero_banner_update'),
    path('admin/hero-banners/<uuid:id>/delete/', HeroBannerDeleteView.as_view(), name='hero_banner_delete'),
    
    # Admin endpoints - Hero Slider
    path('admin/hero-sliders/', HeroSliderListAdminView.as_view(), name='hero_slider_list_admin'),
    path('admin/hero-sliders/create/', HeroSliderCreateView.as_view(), name='hero_slider_create'),
    path('admin/hero-sliders/<uuid:id>/', HeroSliderDetailAdminView.as_view(), name='hero_slider_detail_admin'),
    path('admin/hero-sliders/<uuid:id>/update/', HeroSliderUpdateView.as_view(), name='hero_slider_update'),
    path('admin/hero-sliders/<uuid:id>/delete/', HeroSliderDeleteView.as_view(), name='hero_slider_delete'),
    
    # Admin endpoints - Countdown
    path('admin/countdowns/', CountdownListAdminView.as_view(), name='countdown_list_admin'),
    path('admin/countdowns/create/', CountdownCreateView.as_view(), name='countdown_create'),
    path('admin/countdowns/<uuid:id>/', CountdownDetailAdminView.as_view(), name='countdown_detail_admin'),
    path('admin/countdowns/<uuid:id>/update/', CountdownUpdateView.as_view(), name='countdown_update'),
    path('admin/countdowns/<uuid:id>/delete/', CountdownDeleteView.as_view(), name='countdown_delete'),
]
