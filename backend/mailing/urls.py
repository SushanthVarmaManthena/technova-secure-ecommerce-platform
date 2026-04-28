from django.urls import path
from .views import EmailLogCreateView

urlpatterns = [
    path('admin/email-logs/create/', EmailLogCreateView.as_view(), name='email_log_create'),
]
