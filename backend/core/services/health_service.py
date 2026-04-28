"""
Health check service for TechNova backend.

This module provides health check functionality for monitoring
application and dependency status.
"""

import logging
from django.db import connection
from django.core.cache import cache
from django.conf import settings

logger = logging.getLogger(__name__)


class HealthCheckService:
    """
    Service for checking application and dependency health.

    Provides methods for checking database, Redis, Celery, and other
    service dependencies.
    """

    @staticmethod
    def check_database():
        """
        Check database connectivity.

        Returns:
            dict: Health check result with status and details

        Example:
            >>> result = HealthCheckService.check_database()
            >>> print(result['status'])
            'healthy'
        """
        try:
            # Execute a simple query
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()

            return {
                "status": "healthy",
                "service": "database",
                "message": "Database connection successful",
            }
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return {
                "status": "unhealthy",
                "service": "database",
                "message": f"Database connection failed: {str(e)}",
            }

    @staticmethod
    def check_redis():
        """
        Check Redis connectivity.

        Returns:
            dict: Health check result with status and details

        Example:
            >>> result = HealthCheckService.check_redis()
            >>> print(result['status'])
            'healthy'
        """
        try:
            # Try to set and get a test value
            test_key = "health_check_test"
            test_value = "ok"

            cache.set(test_key, test_value, 10)
            retrieved_value = cache.get(test_key)

            if retrieved_value == test_value:
                cache.delete(test_key)
                return {
                    "status": "healthy",
                    "service": "redis",
                    "message": "Redis connection successful",
                }
            else:
                return {
                    "status": "unhealthy",
                    "service": "redis",
                    "message": "Redis value mismatch",
                }
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            return {
                "status": "unhealthy",
                "service": "redis",
                "message": f"Redis connection failed: {str(e)}",
            }

    @staticmethod
    def check_celery():
        """
        Check Celery worker availability.

        Returns:
            dict: Health check result with status and details

        Example:
            >>> result = HealthCheckService.check_celery()
            >>> print(result['status'])
            'healthy'
        """
        try:
            from celery import current_app

            # Get active workers
            inspect = current_app.control.inspect()
            active_workers = inspect.active()

            if active_workers:
                worker_count = len(active_workers)
                return {
                    "status": "healthy",
                    "service": "celery",
                    "message": f"Celery workers available: {worker_count}",
                    "worker_count": worker_count,
                }
            else:
                return {
                    "status": "unhealthy",
                    "service": "celery",
                    "message": "No Celery workers available",
                    "worker_count": 0,
                }
        except Exception as e:
            logger.error(f"Celery health check failed: {e}")
            return {
                "status": "unhealthy",
                "service": "celery",
                "message": f"Celery check failed: {str(e)}",
            }

    @staticmethod
    def check_elasticsearch():
        """
        Check Elasticsearch connectivity.

        Returns:
            dict: Health check result with status and details

        Example:
            >>> result = HealthCheckService.check_elasticsearch()
            >>> print(result['status'])
            'healthy'
        """
        try:
            # Check if Elasticsearch is configured
            if not hasattr(settings, "ELASTICSEARCH_DSL"):
                return {
                    "status": "not_configured",
                    "service": "elasticsearch",
                    "message": "Elasticsearch not configured",
                }

            # Try to connect to Elasticsearch
            from elasticsearch import Elasticsearch

            es_config = getattr(settings, "ELASTICSEARCH_DSL", {})
            hosts = es_config.get("default", {}).get("hosts", ["localhost:9200"])

            es = Elasticsearch(hosts)

            if es.ping():
                cluster_health = es.cluster.health()
                return {
                    "status": "healthy",
                    "service": "elasticsearch",
                    "message": "Elasticsearch connection successful",
                    "cluster_status": cluster_health.get("status"),
                }
            else:
                return {
                    "status": "unhealthy",
                    "service": "elasticsearch",
                    "message": "Elasticsearch ping failed",
                }
        except ImportError:
            return {
                "status": "not_configured",
                "service": "elasticsearch",
                "message": "Elasticsearch library not installed",
            }
        except Exception as e:
            logger.error(f"Elasticsearch health check failed: {e}")
            return {
                "status": "unhealthy",
                "service": "elasticsearch",
                "message": f"Elasticsearch check failed: {str(e)}",
            }

    @staticmethod
    def get_overall_health():
        """
        Get overall application health status.

        Checks all dependencies and returns aggregated health status.

        Returns:
            dict: Overall health status with individual service checks

        Example:
            >>> health = HealthCheckService.get_overall_health()
            >>> print(health['status'])
            'healthy'
        """
        checks = {
            "database": HealthCheckService.check_database(),
            "redis": HealthCheckService.check_redis(),
            "celery": HealthCheckService.check_celery(),
        }

        # Check Elasticsearch if configured
        es_check = HealthCheckService.check_elasticsearch()
        if es_check["status"] != "not_configured":
            checks["elasticsearch"] = es_check

        # Determine overall status
        unhealthy_services = [
            service
            for service, result in checks.items()
            if result["status"] == "unhealthy"
        ]

        if unhealthy_services:
            overall_status = "unhealthy"
            message = f'Unhealthy services: {", ".join(unhealthy_services)}'
        else:
            overall_status = "healthy"
            message = "All services healthy"

        return {
            "status": overall_status,
            "message": message,
            "checks": checks,
            "timestamp": __import__("datetime").datetime.now().isoformat(),
        }

    @staticmethod
    def get_readiness():
        """
        Check if application is ready to serve requests.

        Returns:
            dict: Readiness status

        Example:
            >>> readiness = HealthCheckService.get_readiness()
            >>> print(readiness['ready'])
            True
        """
        # Check critical dependencies
        db_check = HealthCheckService.check_database()
        redis_check = HealthCheckService.check_redis()

        ready = db_check["status"] == "healthy" and redis_check["status"] == "healthy"

        return {
            "ready": ready,
            "checks": {"database": db_check, "redis": redis_check},
            "timestamp": __import__("datetime").datetime.now().isoformat(),
        }

    @staticmethod
    def get_liveness():
        """
        Check if application is alive (basic health check).

        Returns:
            dict: Liveness status

        Example:
            >>> liveness = HealthCheckService.get_liveness()
            >>> print(liveness['alive'])
            True
        """
        return {
            "alive": True,
            "message": "Application is running",
            "timestamp": __import__("datetime").datetime.now().isoformat(),
        }

    @staticmethod
    def get_metrics():
        """
        Get application metrics.

        Returns:
            dict: Application metrics including cache stats, database connections, etc.

        Example:
            >>> metrics = HealthCheckService.get_metrics()
            >>> print(metrics['cache']['hit_rate'])
            85.5
        """
        metrics = {"timestamp": __import__("datetime").datetime.now().isoformat()}

        # Get cache stats
        try:
            from core.cache import CacheService

            cache_stats = CacheService.get_cache_stats()
            metrics["cache"] = cache_stats
        except Exception as e:
            logger.error(f"Failed to get cache stats: {e}")
            metrics["cache"] = {"error": str(e)}

        # Get database connection info
        try:
            from django.db import connections

            db_connections = {}
            for alias in connections:
                conn = connections[alias]
                db_connections[alias] = {
                    "vendor": conn.vendor,
                    "is_usable": conn.is_usable(),
                }
            metrics["database"] = db_connections
        except Exception as e:
            logger.error(f"Failed to get database info: {e}")
            metrics["database"] = {"error": str(e)}

        # Get Celery stats
        try:
            celery_check = HealthCheckService.check_celery()
            metrics["celery"] = {
                "worker_count": celery_check.get("worker_count", 0),
                "status": celery_check["status"],
            }
        except Exception as e:
            logger.error(f"Failed to get Celery stats: {e}")
            metrics["celery"] = {"error": str(e)}

        return metrics
