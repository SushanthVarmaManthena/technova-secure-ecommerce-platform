"""
Django app configuration for core module.
"""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    """
    Configuration for the core application.
    
    This app provides core infrastructure including custom exceptions,
    logging utilities, caching services, and middleware.
    """
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'
    verbose_name = 'Core Infrastructure'
