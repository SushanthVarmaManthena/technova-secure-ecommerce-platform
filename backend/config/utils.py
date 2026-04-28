import os
from django.utils import timezone
from threading import local

# Thread-local storage for upload context
_upload_context = local()


def set_upload_context(content_type):
    """
    Set the content type context for the current upload.
    This should be called before creating MediaImage instances.

    Args:
        content_type: The content type ('products', 'blogs', 'banners', etc.)
    """
    _upload_context.content_type = content_type


def get_upload_context():
    """
    Get the current upload context.

    Returns:
        str: The content type or 'general' if not set
    """
    return getattr(_upload_context, "content_type", "general")


def clear_upload_context():
    """Clear the upload context."""
    if hasattr(_upload_context, "content_type"):
        delattr(_upload_context, "content_type")


def get_upload_path(instance, filename):
    """
    Standardized upload path for media files organized by content type.
    Format: uploads/<app_label>/<model_name>/<content_type>/<filename>
    """
    ext = filename.split(".")[-1]
    filename = (
        f"{instance.pk}.{ext}" if hasattr(instance, "pk") and instance.pk else filename
    )

    app_label = instance._meta.app_label
    model_name = instance._meta.model_name

    # Determine content type based on context or usage
    content_type = get_content_type_for_instance(instance)

    return os.path.join("uploads", app_label, model_name, content_type, filename)


def get_content_type_for_instance(instance):
    """
    Determine content type for an instance.
    First checks upload context, then tries to infer from existing relationships,
    and finally attempts to infer from the calling context.
    """
    model_name = instance._meta.model_name

    # First, check if we have an explicit context set
    context_type = get_upload_context()
    if context_type != "general":
        return context_type

    # For existing instances, try to infer from relationships
    if model_name == "mediaimage" and hasattr(instance, "pk") and instance.pk:
        # Check various related models to determine usage
        try:
            if (
                hasattr(instance, "category_images")
                and instance.category_images.exists()
            ):
                return "catalog"
            elif (
                hasattr(instance, "variant_images") and instance.variant_images.exists()
            ):
                return "products"
            elif hasattr(instance, "blog_images") and instance.blog_images.exists():
                return "blogs"
            elif (
                hasattr(instance, "hero_banner_images")
                and instance.hero_banner_images.exists()
            ):
                return "banners"
            elif (
                hasattr(instance, "hero_slider_images")
                and instance.hero_slider_images.exists()
            ):
                return "sliders"
            elif hasattr(instance, "user_avatars") and instance.user_avatars.exists():
                return "profiles"
            elif hasattr(instance, "user_banners") and instance.user_banners.exists():
                return "profiles"
            elif (
                hasattr(instance, "seo_meta_images")
                and instance.seo_meta_images.exists()
            ):
                return "settings"
        except Exception:
            # If there's any error checking relationships, fall back to context detection
            pass

    # Try to infer from calling context by examining the stack trace
    content_type = _infer_content_type_from_stack()
    if content_type != "general":
        return content_type

    elif model_name == "mediafile":
        return "documents"

    # Default for new images or when context cannot be determined
    return "general"


def _infer_content_type_from_stack():
    """
    Infer content type by examining the call stack to see what's creating the image.
    This helps with seeding, fixtures, and admin uploads.
    """
    import inspect

    try:
        # Get the current call stack
        stack = inspect.stack()

        # Look through the stack for clues about what's creating this image
        for frame_info in stack:
            filename = frame_info.filename.lower()
            function_name = frame_info.function.lower()

            # Check for management commands or fixtures
            if "management" in filename and "command" in filename:
                if "seed" in filename or "fixture" in filename:
                    # For seeding commands, try to infer from local variables and context
                    try:
                        frame = frame_info.frame
                        local_vars = frame.f_locals

                        # Check for file path patterns in local variables
                        for var_name, var_value in local_vars.items():
                            if isinstance(var_value, str):
                                var_lower = var_value.lower()
                                # Check for path patterns
                                if (
                                    "images/products/" in var_lower
                                    or "product" in var_lower
                                ):
                                    return "products"
                                elif (
                                    "images/categories/" in var_lower
                                    or "categor" in var_lower
                                ):
                                    return "catalog"
                                elif "images/blog/" in var_lower or "blog" in var_lower:
                                    return "blogs"
                                elif (
                                    "images/banner/" in var_lower
                                    or "banner" in var_lower
                                    or "hero" in var_lower
                                ):
                                    return "banners"
                                elif (
                                    "images/slider/" in var_lower
                                    or "slider" in var_lower
                                ):
                                    return "sliders"
                                elif (
                                    "images/profile/" in var_lower
                                    or "avatar" in var_lower
                                    or "user" in var_lower
                                ):
                                    return "profiles"
                                elif (
                                    "images/setting/" in var_lower
                                    or "setting" in var_lower
                                    or "seo" in var_lower
                                ):
                                    return "settings"

                        # Check code context for patterns
                        code_context = frame_info.code_context
                        if code_context:
                            context_line = " ".join(code_context).lower()
                            if (
                                "images/products/" in context_line
                                or "create_products" in context_line
                            ):
                                return "products"
                            elif (
                                "images/categories/" in context_line
                                or "create_categories" in context_line
                            ):
                                return "catalog"
                            elif (
                                "images/blog/" in context_line
                                or "create_blog" in context_line
                            ):
                                return "blogs"
                            elif (
                                "images/banner/" in context_line
                                or "hero" in context_line
                                or "banner" in context_line
                            ):
                                return "banners"
                            elif (
                                "images/slider/" in context_line
                                or "slider" in context_line
                            ):
                                return "sliders"
                            elif "setting" in context_line or "seo" in context_line:
                                return "settings"
                    except:
                        pass

                    # Fallback: Try to infer from command name
                    if "product" in filename or "catalog" in filename:
                        return "products"
                    elif "blog" in filename:
                        return "blogs"
                    elif "user" in filename or "profile" in filename:
                        return "profiles"
                    elif "content" in filename or "banner" in filename:
                        return "banners"

            # Check for model creation patterns
            if "models.py" in filename:
                # Look at the code context to see what model is being created
                try:
                    code_context = frame_info.code_context
                    if code_context:
                        context_line = " ".join(code_context).lower()
                        if "product" in context_line:
                            return "products"
                        elif "blog" in context_line:
                            return "blogs"
                        elif "category" in context_line:
                            return "catalog"
                        elif "banner" in context_line or "hero" in context_line:
                            return "banners"
                        elif "slider" in context_line:
                            return "sliders"
                        elif "user" in context_line or "profile" in context_line:
                            return "profiles"
                        elif "setting" in context_line or "seo" in context_line:
                            return "settings"
                except:
                    pass

            # Check for admin interface
            if "admin" in filename:
                if "product" in filename or "catalog" in filename:
                    return "products"
                elif "blog" in filename:
                    return "blogs"
                elif "content" in filename:
                    return "banners"
                elif "user" in filename or "account" in filename:
                    return "profiles"

            # Check for serializers (API usage)
            if "serializer" in filename:
                if "product" in filename or "catalog" in filename:
                    return "products"
                elif "blog" in filename:
                    return "blogs"
                elif "content" in filename:
                    return "banners"

            # Check function names for clues
            if any(keyword in function_name for keyword in ["product", "catalog"]):
                return "products"
            elif "blog" in function_name:
                return "blogs"
            elif any(
                keyword in function_name for keyword in ["banner", "hero", "slider"]
            ):
                return "banners"
            elif any(
                keyword in function_name for keyword in ["user", "profile", "avatar"]
            ):
                return "profiles"
            elif any(keyword in function_name for keyword in ["setting", "seo"]):
                return "settings"
            elif "categor" in function_name:
                return "catalog"

    except Exception:
        # If stack inspection fails, fall back to general
        pass

    return "general"


def get_variant_upload_path(instance, filename):
    """
    Generate organized path for image variants by content type.
    Format: uploads/media_library/imagevariant/<content_type>/{size_name}/{uuid}_{size}.ext
    """
    ext = filename.split(".")[-1].lower()

    # Determine content type from parent image
    content_type = get_content_type_for_instance(instance.parent_image)

    # Use parent image ID for consistent naming
    parent_id = instance.parent_image.id
    size_suffix = f"_{instance.size_name}" if instance.size_name != "original" else ""
    filename = f"{parent_id}{size_suffix}.{ext}"

    return os.path.join(
        "uploads",
        "media_library",
        "imagevariant",
        content_type,
        instance.size_name,
        filename,
    )


# Content type mapping for common use cases
CONTENT_TYPE_MAPPING = {
    "product": "products",
    "blog": "blogs",
    "category": "catalog",
    "banner": "banners",
    "slider": "sliders",
    "profile": "profiles",
    "avatar": "profiles",
    "setting": "settings",
    "seo": "settings",
    "document": "documents",
    "file": "documents",
}


def normalize_content_type(content_type):
    """
    Normalize content type to standard format.

    Args:
        content_type: Raw content type string

    Returns:
        str: Normalized content type
    """
    if not content_type:
        return "general"

    content_type = content_type.lower().strip()
    return CONTENT_TYPE_MAPPING.get(content_type, content_type)
