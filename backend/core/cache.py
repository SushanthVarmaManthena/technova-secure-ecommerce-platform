"""
Caching service for TechNova backend.

This module provides caching utilities including decorators for result caching,
cache invalidation, and cache warming.
"""

import hashlib
import json
import logging
from functools import wraps
from django.core.cache import cache
from django.conf import settings

logger = logging.getLogger(__name__)


def cache_result(ttl=300, key_prefix=""):
    """
    Decorator to cache function results.

    Args:
        ttl (int): Time to live in seconds (default: 300)
        key_prefix (str): Prefix for cache key (default: "")

    Returns:
        Callable: Decorated function with caching

    Example:
        >>> @cache_result(ttl=600, key_prefix="product")
        ... def get_product(product_id):
        ...     return Product.objects.get(id=product_id)
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            key_parts = [key_prefix, func.__name__]

            # Add args to key (skip self for methods)
            start_idx = 1 if args and hasattr(args[0], func.__name__) else 0
            for arg in args[start_idx:]:
                key_parts.append(str(arg))

            # Add kwargs to key
            for k, v in sorted(kwargs.items()):
                key_parts.append(f"{k}:{v}")

            cache_key = hashlib.md5(":".join(key_parts).encode()).hexdigest()

            # Try to get from cache
            result = cache.get(cache_key)
            if result is not None:
                logger.debug(f"Cache hit for {func.__name__}: {cache_key}")
                return result

            # Execute function and cache result
            logger.debug(f"Cache miss for {func.__name__}: {cache_key}")
            result = func(*args, **kwargs)

            try:
                cache.set(cache_key, result, ttl)
            except Exception as e:
                logger.error(f"Failed to cache result for {func.__name__}: {e}")

            return result

        return wrapper

    return decorator


class CacheService:
    """
    Service for cache management operations.

    This class provides methods for cache invalidation, cache warming,
    and cache statistics retrieval.
    """

    @staticmethod
    def invalidate_pattern(pattern):
        """
        Invalidate all cache keys matching pattern.

        Args:
            pattern (str): Pattern to match (e.g., "product:*", "category:*")

        Returns:
            int: Number of keys deleted

        Note:
            Requires Redis backend with SCAN support

        Example:
            >>> CacheService.invalidate_pattern("product:*")
            42
        """
        try:
            from django_redis import get_redis_connection

            conn = get_redis_connection("default")

            cursor = 0
            deleted_count = 0

            while True:
                cursor, keys = conn.scan(cursor, match=pattern, count=100)
                if keys:
                    conn.delete(*keys)
                    deleted_count += len(keys)
                if cursor == 0:
                    break

            logger.info(
                f"Invalidated {deleted_count} cache keys matching pattern: {pattern}"
            )
            return deleted_count

        except Exception as e:
            logger.error(f"Failed to invalidate cache pattern {pattern}: {e}")
            return 0

    @staticmethod
    def invalidate_key(key):
        """
        Invalidate a specific cache key.

        Args:
            key (str): Cache key to invalidate

        Returns:
            bool: True if key was deleted, False otherwise

        Example:
            >>> CacheService.invalidate_key("product:123")
            True
        """
        try:
            cache.delete(key)
            logger.debug(f"Invalidated cache key: {key}")
            return True
        except Exception as e:
            logger.error(f"Failed to invalidate cache key {key}: {e}")
            return False

    @staticmethod
    def warm_cache():
        """
        Warm cache with frequently accessed data on application startup.

        This method should be called during application initialization
        to pre-populate the cache with critical data such as featured products
        and category trees.

        Example:
            >>> CacheService.warm_cache()
            # Logs: Starting cache warming...
            # Logs: Cached featured products
            # Logs: Cached category tree
            # Logs: Cache warming completed
        """
        logger.info("Starting cache warming...")

        try:
            # Import here to avoid circular imports
            from catalog.services.product_service import ProductService
            from catalog.services.category_service import CategoryService

            # Cache featured products
            try:
                ProductService.get_featured_products()
                logger.info("Cached featured products")
            except Exception as e:
                logger.error(f"Failed to cache featured products: {e}")

            # Cache category tree
            try:
                CategoryService.get_category_tree()
                logger.info("Cached category tree")
            except Exception as e:
                logger.error(f"Failed to cache category tree: {e}")

            logger.info("Cache warming completed")

        except Exception as e:
            logger.error(f"Cache warming failed: {e}")

    @staticmethod
    def get_cache_stats():
        """
        Get cache statistics including memory usage and hit/miss rates.

        Returns:
            dict: Cache statistics with keys:
                - used_memory: Human-readable memory usage
                - connected_clients: Number of connected clients
                - total_commands_processed: Total commands processed
                - keyspace_hits: Number of cache hits
                - keyspace_misses: Number of cache misses
                - hit_rate: Cache hit rate percentage

        Example:
            >>> stats = CacheService.get_cache_stats()
            >>> print(stats['hit_rate'])
            85.5
        """
        try:
            from django_redis import get_redis_connection

            conn = get_redis_connection("default")
            info = conn.info()

            hits = info.get("keyspace_hits", 0)
            misses = info.get("keyspace_misses", 0)
            total = hits + misses
            hit_rate = (hits / total * 100) if total > 0 else 0

            return {
                "used_memory": info.get("used_memory_human"),
                "connected_clients": info.get("connected_clients"),
                "total_commands_processed": info.get("total_commands_processed"),
                "keyspace_hits": hits,
                "keyspace_misses": misses,
                "hit_rate": round(hit_rate, 2),
            }
        except Exception as e:
            logger.error(f"Failed to get cache stats: {e}")
            return {}

    @staticmethod
    def clear_all():
        """
        Clear all cache entries.

        Returns:
            bool: True if cache was cleared successfully, False otherwise

        Warning:
            Use with caution in production! This will clear all cached data.

        Example:
            >>> CacheService.clear_all()
            True
        """
        try:
            cache.clear()
            logger.warning("Cleared all cache entries")
            return True
        except Exception as e:
            logger.error(f"Failed to clear cache: {e}")
            return False


def invalidate_on_save(model_name, key_pattern=None):
    """
    Decorator to invalidate cache when a model is saved.

    Args:
        model_name (str): Name of the model
        key_pattern (str): Cache key pattern to invalidate (optional)

    Returns:
        Callable: Decorated function with cache invalidation

    Example:
        >>> @invalidate_on_save('Product', 'product:*')
        ... def update_product(product_id, data):
        ...     product = Product.objects.get(id=product_id)
        ...     # Update product
        ...     product.save()
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)

            # Invalidate cache
            if key_pattern:
                CacheService.invalidate_pattern(key_pattern)
            else:
                # Default pattern based on model name
                CacheService.invalidate_pattern(f"{model_name.lower()}:*")

            return result

        return wrapper

    return decorator
