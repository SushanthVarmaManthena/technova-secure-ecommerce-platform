"""
URL configuration for accounts app (user profile and admin management endpoints).

Authentication endpoints (login, register, MFA, etc.) live under api/v1/auth/
via accounts/auth_urls.py.
"""

from django.urls import path
from .views import (
    UserDetailView,
    ChangePasswordView,
    UserProfileView,
    AddressListCreateView,
    AddressDetailView,
    AddressSetDefaultView,
    AdminUserCreateView,
    AdminUserListView,
    AdminUserDetailView,
    AdminUserActivateView,
    AdminUserDeactivateView,
    AdminUserUnlockView,
    AdminUserRoleView,
    AdminUserStaffView,
    AdminUserStatsView,
    AdminBulkUserActionView,
)

urlpatterns = [
    # Authenticated user profile
    path("me/", UserDetailView.as_view(), name="user_detail"),
    path("change-password/", ChangePasswordView.as_view(), name="change_password"),
    path("profile/", UserProfileView.as_view(), name="user_profile"),

    # Addresses
    path("addresses/", AddressListCreateView.as_view(), name="address_list_create"),
    path("addresses/<uuid:pk>/", AddressDetailView.as_view(), name="address_detail"),
    path("addresses/<uuid:pk>/set-default/", AddressSetDefaultView.as_view(), name="address_set_default"),

    # Admin – user management
    path("admin/users/", AdminUserListView.as_view(), name="admin_user_list"),
    path("admin/users/create/", AdminUserCreateView.as_view(), name="admin_user_create"),
    path("admin/users/bulk/", AdminBulkUserActionView.as_view(), name="admin_user_bulk"),
    path("admin/users/<uuid:pk>/", AdminUserDetailView.as_view(), name="admin_user_detail"),
    path("admin/users/<uuid:pk>/activate/", AdminUserActivateView.as_view(), name="admin_user_activate"),
    path("admin/users/<uuid:pk>/deactivate/", AdminUserDeactivateView.as_view(), name="admin_user_deactivate"),
    path("admin/users/<uuid:pk>/unlock/", AdminUserUnlockView.as_view(), name="admin_user_unlock"),
    path("admin/users/<uuid:pk>/roles/", AdminUserRoleView.as_view(), name="admin_user_roles"),
    path("admin/users/<uuid:pk>/staff/", AdminUserStaffView.as_view(), name="admin_user_staff"),
    path("admin/stats/", AdminUserStatsView.as_view(), name="admin_user_stats"),
]
