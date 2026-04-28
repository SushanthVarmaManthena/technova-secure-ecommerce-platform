from django.urls import path
from .views import (
    BlogListView, 
    BlogDetailView, 
    BlogCategoryListView, 
    RecentBlogListView,
    BlogCategoryCreateView,
    BlogCreateView,
)

urlpatterns = [
    path('', BlogListView.as_view(), name='blog_list'),
    path('recent/', RecentBlogListView.as_view(), name='blog_recent'),
    path('categories/', BlogCategoryListView.as_view(), name='blog_category_list'),
    path('admin/categories/create/', BlogCategoryCreateView.as_view(), name='blog_category_create'),
    path('admin/posts/create/', BlogCreateView.as_view(), name='blog_create'),
    path('<slug:slug>/', BlogDetailView.as_view(), name='blog_detail'),
]
