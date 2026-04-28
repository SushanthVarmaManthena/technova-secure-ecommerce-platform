"""
URL configuration for authentication API endpoints (v1).
"""

from django.urls import path
from .auth_views import (
    RegisterView,
    VerifyEmailView,
    LoginView,
    VerifyMFAView,
    VerifyRiskCodeView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
    LogoutView,
    EnableMFAView,
    ConfirmMFAView,
    DisableMFAView,
    RegenerateBackupCodesView,
    EnableEmailMFAView,
    ConfirmEmailMFAView,
    SendEmailMFAView,
    RefreshTokenView,
    WebSocketTokenView,
)

app_name = 'auth'

urlpatterns = [
    # Registration and email verification
    path('register/', RegisterView.as_view(), name='register'),
    path('verify-email/', VerifyEmailView.as_view(), name='verify_email'),
    
    # Login and logout
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('token/refresh/', RefreshTokenView.as_view(), name='token_refresh'),
    path('ws-token/', WebSocketTokenView.as_view(), name='ws_token'),
    
    # MFA and risk verification
    path('verify-mfa/', VerifyMFAView.as_view(), name='verify_mfa'),
    path('verify-risk/', VerifyRiskCodeView.as_view(), name='verify_risk'),
    path('mfa/enable/', EnableMFAView.as_view(), name='enable_mfa'),
    path('mfa/confirm/', ConfirmMFAView.as_view(), name='confirm_mfa'),
    path('mfa/disable/', DisableMFAView.as_view(), name='disable_mfa'),
    path('mfa/backup-codes/regenerate/', RegenerateBackupCodesView.as_view(), name='regenerate_backup_codes'),
    path('mfa/email/enable/', EnableEmailMFAView.as_view(), name='enable_email_mfa'),
    path('mfa/email/confirm/', ConfirmEmailMFAView.as_view(), name='confirm_email_mfa'),
    path('mfa/email/send/', SendEmailMFAView.as_view(), name='send_email_mfa'),
    
    # Password reset
    path('password-reset/', PasswordResetRequestView.as_view(), name='password_reset'),
    path('password-reset-confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
]
