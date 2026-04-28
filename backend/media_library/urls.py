from django.urls import path
from .views import (
    # Admin endpoints - MediaFile
    MediaFileCreateView,
    MediaFileListAdminView,
    MediaFileDetailAdminView,
    MediaFileUpdateView,
    MediaFileDeleteView,
    # Admin endpoints - MediaImage
    MediaImageCreateView,
    MediaImageBulkCreateView,
    MediaImageDetailAdminView,
    MediaImageUpdateView,
    MediaImageDeleteView,
    # Variant-specific views
    MediaImageVariantView,
    RegenerateVariantsView,
    # Utility views
    MediaStatisticsView,
    CleanupOrphanedFilesView,
    CleanupEmptyDirectoriesView,
)

urlpatterns = [
    # Admin endpoints - MediaFile
    path('admin/files/', MediaFileListAdminView.as_view(), name='media_file_list_admin'),
    path('admin/files/create/', MediaFileCreateView.as_view(), name='media_file_create'),
    path('admin/files/<uuid:id>/', MediaFileDetailAdminView.as_view(), name='media_file_detail_admin'),
    path('admin/files/<uuid:id>/update/', MediaFileUpdateView.as_view(), name='media_file_update'),
    path('admin/files/<uuid:id>/delete/', MediaFileDeleteView.as_view(), name='media_file_delete'),
    
    # Admin endpoints - MediaImage
    path('admin/images/', MediaImageCreateView.as_view(), name='media_image_list_create'),
    path('admin/images/bulk/', MediaImageBulkCreateView.as_view(), name='media_image_bulk_create'),
    path('admin/images/<uuid:id>/', MediaImageDetailAdminView.as_view(), name='media_image_detail_admin'),
    path('admin/images/<uuid:id>/update/', MediaImageUpdateView.as_view(), name='media_image_update'),
    path('admin/images/<uuid:id>/delete/', MediaImageDeleteView.as_view(), name='media_image_delete'),
    
    # Variant-specific endpoints
    path('admin/images/<uuid:image_id>/variants/<str:size_name>/', 
         MediaImageVariantView.as_view(), name='media_image_variant'),
    path('admin/images/<uuid:image_id>/regenerate-variants/', 
         RegenerateVariantsView.as_view(), name='regenerate_variants'),
    
    # Utility endpoints
    path('admin/statistics/', MediaStatisticsView.as_view(), name='media_statistics'),
    path('admin/cleanup/', CleanupOrphanedFilesView.as_view(), name='cleanup_orphaned_files'),
    path('admin/cleanup/directories/', CleanupEmptyDirectoriesView.as_view(), name='cleanup_empty_directories'),
]
