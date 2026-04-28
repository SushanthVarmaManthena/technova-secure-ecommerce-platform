from django.urls import path
from .views import (
    # Public endpoints
    CategoryListView, 
    CategoryDetailView, 
    ProductListView, 
    ProductDetailView, 
    RelatedProductView,
    ReviewListView,
    CustomerReviewListView,
    ReviewCreateView,
    # Admin endpoints - Categories
    CategoryCreateView,
    CategoryUpdateView,
    CategoryDeleteView,
    CategoryTreeView,
    CategoryListAdminView,
    CategoryDetailAdminView,
    # Admin endpoints - Products
    ProductCreateView,
    ProductUpdateView,
    ProductDeleteView,
    ProductListAdminView,
    ProductDetailAdminView,
    # Admin endpoints - Variants
    ProductVariantCreateView,
    ProductVariantUpdateView,
    ProductVariantDeleteView,
    ProductVariantListView,
    # Admin endpoints - Reviews
    ReviewUpdateView,
    ReviewDeleteView,
    ReviewListAdminView,
    ReviewApproveView,
)

urlpatterns = [
    # Public endpoints
    path('categories/', CategoryListView.as_view(), name='category_list'),
    path('categories/<slug:slug>/', CategoryDetailView.as_view(), name='category_detail'),
    path('products/', ProductListView.as_view(), name='product_list'),
    path('products/s/<slug:slug>/', ProductDetailView.as_view(), name='product_detail_slug'),
    path('products/i/<uuid:id>/', ProductDetailView.as_view(), name='product_detail_id'),
    path('products/<uuid:pk>/related/', RelatedProductView.as_view(), name='product_related'),
    path('reviews/', ReviewListView.as_view(), name='review_list'),
    path('reviews/me/', CustomerReviewListView.as_view(), name='review_list_me'),
    path('reviews/create/', ReviewCreateView.as_view(), name='review_create'),
    
    # Admin endpoints - Categories
    path('admin/categories/all/', CategoryListAdminView.as_view(), name='category_list_admin'),
    path('admin/categories/create/', CategoryCreateView.as_view(), name='category_create'),
    path('admin/categories/<uuid:id>/', CategoryDetailAdminView.as_view(), name='category_detail_admin'),
    path('admin/categories/<uuid:id>/update/', CategoryUpdateView.as_view(), name='category_update'),
    path('admin/categories/<uuid:id>/delete/', CategoryDeleteView.as_view(), name='category_delete'),
    path('admin/categories/tree/', CategoryTreeView.as_view(), name='category_tree'),
    
    # Admin endpoints - Products
    path('admin/products/', ProductListAdminView.as_view(), name='product_list_admin'),
    path('admin/products/create/', ProductCreateView.as_view(), name='product_create'),
    path('admin/products/<uuid:id>/', ProductDetailAdminView.as_view(), name='product_detail_admin'),
    path('admin/products/<uuid:id>/update/', ProductUpdateView.as_view(), name='product_update'),
    path('admin/products/<uuid:id>/delete/', ProductDeleteView.as_view(), name='product_delete'),
    
    # Admin endpoints - Product Variants
    path('admin/variants/', ProductVariantListView.as_view(), name='variant_list'),
    path('admin/variants/create/', ProductVariantCreateView.as_view(), name='variant_create'),
    path('admin/variants/<uuid:id>/', ProductVariantListView.as_view(), name='variant_detail'),
    path('admin/variants/<uuid:id>/update/', ProductVariantUpdateView.as_view(), name='variant_update'),
    path('admin/variants/<uuid:id>/delete/', ProductVariantDeleteView.as_view(), name='variant_delete'),
    
    # Admin endpoints - Reviews
    path('admin/reviews/', ReviewListAdminView.as_view(), name='review_list_admin'),
    path('admin/reviews/<uuid:id>/', ReviewListAdminView.as_view(), name='review_detail_admin'),
    path('admin/reviews/<uuid:id>/update/', ReviewUpdateView.as_view(), name='review_update'),
    path('admin/reviews/<uuid:id>/delete/', ReviewDeleteView.as_view(), name='review_delete'),
    path('admin/reviews/<uuid:id>/approve/', ReviewApproveView.as_view(), name='review_approve'),
]
