"""
Enhanced seed command for TechNova e-commerce platform.

This command creates comprehensive seed data matching the frontend structure,
including products, categories, hero content, blog posts, and media files.
"""

import os
import shutil
from decimal import Decimal
from datetime import datetime, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from django.utils import timezone
from django.conf import settings
from django.core.files import File

# Import models
from catalog.models import Category, Product, ProductVariant, Review
from content.models import HeroBanner, HeroSlider, Countdown
from blog.models import Blog, BlogCategory
from settings.models import SeoSetting, HeaderSetting
from media_library.models import MediaImage
from orders.models import Coupon

User = get_user_model()


class Command(BaseCommand):
    help = "Seeds the database with comprehensive data matching frontend structure"

    def __init__(self):
        super().__init__()
        self.assets_dir = os.path.join(settings.BASE_DIR, "assets")
        self.media_dir = settings.MEDIA_ROOT
        self.created_images = {}

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing data before seeding",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            self.clear_data()

        self.stdout.write("Starting comprehensive data seeding...")

        # Ensure media directory exists
        os.makedirs(self.media_dir, exist_ok=True)

        # Copy and create media files
        self.copy_media_files()

        # Create users
        admin_user = self.create_users()

        # Create categories with images
        categories = self.create_categories()

        # Create products with variants and images
        products = self.create_products(categories)

        # Create reviews
        self.create_reviews(products, admin_user)

        # Create hero content
        self.create_hero_content(products)

        # Create coupons
        self.create_coupons()

        # Create blog content
        self.create_blog_content(admin_user)

        # Create settings
        self.create_settings()

        self.stdout.write(self.style.SUCCESS("Successfully seeded comprehensive data!"))

    def clear_data(self):
        """Clear existing data in reverse dependency order."""
        self.stdout.write("Clearing existing data...")

        # Settings reference MediaImage via PROTECT — clear first
        from settings.models import SeoSetting, HeaderSetting

        HeaderSetting.objects.all().delete()
        SeoSetting.objects.all().delete()

        Review.objects.all().delete()
        ProductVariant.objects.all().delete()
        Product.objects.all().delete()
        Category.objects.all().delete()
        HeroSlider.objects.all().delete()
        HeroBanner.objects.all().delete()
        Countdown.objects.all().delete()
        Blog.objects.all().delete()
        BlogCategory.objects.all().delete()
        Coupon.objects.all().delete()

        # Delete ALL media files in uploads directory to avoid duplicates/leftovers
        uploads_dir = os.path.join(self.media_dir, "uploads")
        if os.path.exists(uploads_dir):
            self.stdout.write("Deleting all media files in uploads directory...")
            # Remove all files and subdirectories
            for item in os.listdir(uploads_dir):
                item_path = os.path.join(uploads_dir, item)
                if os.path.isfile(item_path):
                    os.remove(item_path)
                elif os.path.isdir(item_path):
                    shutil.rmtree(item_path)
            # Recreate empty uploads directory
            os.makedirs(uploads_dir, exist_ok=True)

        # Also delete any files directly in media directory (not in uploads)
        for item in os.listdir(self.media_dir):
            item_path = os.path.join(self.media_dir, item)
            if os.path.isfile(item_path):
                os.remove(item_path)

        # Clear MediaImage records
        MediaImage.objects.all().delete()

        self.stdout.write("Cleared existing data and media files.")

    def copy_media_files(self):
        """Copy images from assets into MediaImage objects via Django's ImageField.

        Using File() ensures get_upload_path is invoked, so the stored path
        follows the canonical uploads/<app>/<model>/<content_type>/<uuid>.<ext>
        format organized by content type.
        """
        from config.utils import set_upload_context, clear_upload_context

        self.stdout.write("Copying media files...")

        if not os.path.exists(self.assets_dir):
            self.stdout.write(
                self.style.WARNING(f"Assets directory not found: {self.assets_dir}")
            )
            return

        for root, dirs, files in os.walk(self.assets_dir):
            for filename in files:
                if filename.lower().endswith(
                    (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")
                ):
                    src_path = os.path.join(root, filename)
                    rel_path = os.path.relpath(src_path, self.assets_dir)

                    label = (
                        filename.split(".")[0]
                        .replace("-", " ")
                        .replace("_", " ")
                        .title()
                    )

                    # Determine content type from file path
                    content_type = self._infer_content_type_from_path(rel_path)

                    # Set upload context before creating the image
                    set_upload_context(content_type)

                    # Open the source file and save it through the ImageField so
                    # get_upload_path generates the correct storage path.
                    with open(src_path, "rb") as f:
                        media_image = MediaImage(
                            alt_text=label,
                            title=label,
                        )
                        media_image.image.save(filename, File(f), save=True)

                    # Clear context after creating the image
                    clear_upload_context()

                    self.created_images[rel_path] = media_image

        self.stdout.write(f"Copied {len(self.created_images)} media files.")

    def _infer_content_type_from_path(self, file_path):
        """
        Infer content type from file path structure.

        Args:
            file_path: Relative path from assets directory

        Returns:
            str: Content type for organizing uploads
        """
        path_lower = file_path.lower()

        # Check path patterns
        if "images/products/" in path_lower or "/products/" in path_lower:
            return "products"
        elif "images/categories/" in path_lower or "/categories/" in path_lower:
            return "catalog"
        elif "images/blog/" in path_lower or "/blog/" in path_lower:
            return "blogs"
        elif (
            "images/banner/" in path_lower
            or "/banner/" in path_lower
            or "hero" in path_lower
        ):
            return "banners"
        elif "images/slider/" in path_lower or "/slider/" in path_lower:
            return "sliders"
        elif (
            "images/profile/" in path_lower
            or "/profile/" in path_lower
            or "avatar" in path_lower
        ):
            return "profiles"
        elif (
            "images/setting/" in path_lower
            or "/setting/" in path_lower
            or "logo" in path_lower
        ):
            return "settings"
        elif "images/content/" in path_lower or "/content/" in path_lower:
            return "banners"
        elif "images/countdown/" in path_lower or "/countdown/" in path_lower:
            return "banners"  # Countdown images are typically used in banners
        elif "images/sellers/" in path_lower or "/sellers/" in path_lower:
            return "products"  # Seller images are typically product-related
        elif "images/shapes/" in path_lower or "/shapes/" in path_lower:
            return "banners"  # Shape images are typically used in banners/backgrounds
        elif "images/icons/" in path_lower or "/icons/" in path_lower:
            return "settings"  # Icons are typically used in settings/UI
        elif "images/backgrounds/" in path_lower or "/backgrounds/" in path_lower:
            return "banners"  # Background images are typically used in banners
        elif "images/hero/" in path_lower or "/hero/" in path_lower:
            return "banners"  # Hero images are banners
        elif "images/promo/" in path_lower or "/promo/" in path_lower:
            return "banners"  # Promo images are banners
        elif "images/arrivals/" in path_lower or "/arrivals/" in path_lower:
            return "products"  # New arrivals are product-related
        elif "images/users/" in path_lower or "/users/" in path_lower:
            return "profiles"  # User images are profiles
        elif "images/cart/" in path_lower or "/cart/" in path_lower:
            return "settings"  # Cart images are UI/settings
        elif "images/checkout/" in path_lower or "/checkout/" in path_lower:
            return "settings"  # Checkout images are UI/settings
        elif "images/payment/" in path_lower or "/payment/" in path_lower:
            return "settings"  # Payment images are UI/settings
        elif "images/quickview/" in path_lower or "/quickview/" in path_lower:
            return "products"  # Quickview images are product-related
        else:
            # Default fallback
            return "general"

    def get_image(self, path):
        """Get MediaImage object by path."""
        # First try exact path
        image = self.created_images.get(path)
        if image is not None:
            return image

        # Try different extensions if exact path not found
        base_path = path.rsplit(".", 1)[0] if "." in path else path
        extensions = [".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"]

        for ext in extensions:
            alt_path = base_path + ext
            image = self.created_images.get(alt_path)
            if image is not None:
                return image

        # If still not found, log warning
        self.stdout.write(self.style.WARNING(f"Missing image: {path}"))
        return None

    def create_users(self):
        """Create admin and test users."""
        self.stdout.write("Creating users...")

        # Create admin user
        admin_email = "admin@technova.com"
        admin_user, created = User.objects.get_or_create(
            email=admin_email,
            defaults={
                "first_name": "Admin",
                "last_name": "User",
                "is_verified": True,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin_user.set_password("adminpassword")
            admin_user.save()

        # Create test users for reviews
        test_users = [
            {"email": "john@example.com", "first_name": "John", "last_name": "Doe"},
            {"email": "jane@example.com", "first_name": "Jane", "last_name": "Smith"},
            {"email": "mike@example.com", "first_name": "Mike", "last_name": "Johnson"},
            {
                "email": "sarah@example.com",
                "first_name": "Sarah",
                "last_name": "Williams",
            },
            {"email": "tom@example.com", "first_name": "Tom", "last_name": "Brown"},
        ]

        for user_data in test_users:
            user, created = User.objects.get_or_create(
                email=user_data["email"],
                defaults={
                    "first_name": user_data["first_name"],
                    "last_name": user_data["last_name"],
                    "is_verified": True,
                },
            )
            if created:
                user.set_password("testpassword")
                user.save()

        self.stdout.write("Created users.")
        return admin_user

    def create_categories(self):
        """Create product categories with images."""
        self.stdout.write("Creating categories...")

        categories_data = [
            {
                "name": "Smartphones",
                "slug": "smartphones",
                "description": "Latest smartphones with cutting-edge technology",
                "is_featured": True,
                "image_path": "images/categories/category-smartphones.jpg",
            },
            {
                "name": "Laptops",
                "slug": "laptops",
                "description": "High-performance laptops for work and gaming",
                "is_featured": True,
                "image_path": "images/categories/category-laptops.webp",
            },
            {
                "name": "Audio",
                "slug": "audio",
                "description": "Premium headphones, earbuds, and speakers",
                "is_featured": True,
                "image_path": "images/categories/category-audio.webp",
            },
            {
                "name": "Gaming",
                "slug": "gaming",
                "description": "Gaming controllers, keyboards, and accessories",
                "is_featured": True,
                "image_path": "images/categories/category-gaming.jpg",
            },
            {
                "name": "Smart Home",
                "slug": "smart-home",
                "description": "Smart home devices and automation",
                "is_featured": True,
                "image_path": "images/categories/category-smart-home.jpg",
            },
            {
                "name": "Wearables",
                "slug": "wearables",
                "description": "Smartwatches and fitness trackers",
                "is_featured": True,
                "image_path": "images/categories/category-wearables.webp",
            },
            {
                "name": "Networking",
                "slug": "networking",
                "description": "Routers and networking equipment",
                "is_featured": False,
                "image_path": "images/categories/category-networking.webp",
            },
            {
                "name": "Cameras",
                "slug": "cameras",
                "description": "Digital cameras and action cameras",
                "is_featured": False,
                "image_path": "images/categories/category-cameras.jpg",
            },
        ]

        created_categories = {}
        for cat_data in categories_data:
            image = self.get_image(cat_data["image_path"])

            category, created = Category.objects.get_or_create(
                slug=cat_data["slug"],
                defaults={
                    "name": cat_data["name"],
                    "description": cat_data["description"],
                    "is_featured": cat_data["is_featured"],
                    "image": image,
                },
            )
            created_categories[cat_data["name"]] = category

        self.stdout.write(f"Created {len(created_categories)} categories.")
        return created_categories

    def create_products(self, categories):
        """Create products with variants and detailed information."""
        self.stdout.write("Creating products...")

        products_data = [
            # ── Smartphones (4 products) ─────────────────────────────────────
            {
                "title": "Samsung Galaxy S25 Ultra",
                "slug": "samsung-galaxy-s25-ultra",
                "short_description": "Flagship smartphone with advanced AI features",
                "description": "Experience the pinnacle of mobile technology with the Galaxy S25 Ultra. Features a stunning 6.8-inch Dynamic AMOLED display, powerful Snapdragon processor, and revolutionary AI-powered camera system.",
                "price": Decimal("1199.99"),
                "discounted_price": Decimal("999.99"),
                "stock_quantity": 45,
                "sku": "SGS25U-001",
                "category": "Smartphones",
                "is_featured": True,
                "is_new_arrival": True,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Titanium Black",
                        "size": "256GB",
                        "image_path": "images/products/smartphone-black-samsung-s25-ultra.jpg",
                        "is_default": True,
                        "quantity": 25,
                    },
                    {
                        "color": "Titanium Gray",
                        "size": "256GB",
                        "image_path": "images/products/smartphone-gray-samsung-s25-ultra.jpg",
                        "is_default": False,
                        "quantity": 20,
                    },
                ],
            },
            {
                "title": "iPhone 16 Pro",
                "slug": "iphone-16-pro",
                "short_description": "Apple's most advanced iPhone with A18 Pro chip",
                "description": "The iPhone 16 Pro delivers exceptional performance with the A18 Pro chip, ProMotion display, and advanced camera system with 5x optical zoom.",
                "price": Decimal("999.99"),
                "stock_quantity": 60,
                "sku": "IPH16P-002",
                "category": "Smartphones",
                "is_featured": True,
                "is_new_arrival": True,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Space Black",
                        "size": "256GB",
                        "image_path": "images/products/smartphone-black-iphone16-pro.jpg",
                        "is_default": True,
                        "quantity": 20,
                    },
                    {
                        "color": "Desert Titanium",
                        "size": "256GB",
                        "image_path": "images/products/smartphone-titanium-iphone16-pro.jpg",
                        "is_default": False,
                        "quantity": 20,
                    },
                    {
                        "color": "White Titanium",
                        "size": "256GB",
                        "image_path": "images/products/smartphone-white-iphone16-pro.jpg",
                        "is_default": False,
                        "quantity": 20,
                    },
                ],
            },
            {
                "title": "Google Pixel 9 Pro",
                "slug": "google-pixel-9-pro",
                "short_description": "Google's flagship with advanced AI photography",
                "description": "The Pixel 9 Pro combines Google's best AI technology with exceptional camera capabilities, featuring Magic Eraser, Night Sight, and real-time translation.",
                "price": Decimal("799.99"),
                "discounted_price": Decimal("699.99"),
                "stock_quantity": 40,
                "sku": "GPX9P-003",
                "category": "Smartphones",
                "is_featured": False,
                "is_new_arrival": True,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Obsidian",
                        "size": "128GB",
                        "image_path": "images/products/smartphone-black-pixel9-pro.jpg",
                        "is_default": True,
                        "quantity": 20,
                    },
                    {
                        "color": "Porcelain",
                        "size": "128GB",
                        "image_path": "images/products/smartphone-white-pixel9-pro.jpg",
                        "is_default": False,
                        "quantity": 20,
                    },
                ],
            },
            {
                "title": "OnePlus 13",
                "slug": "oneplus-13",
                "short_description": "Flagship killer with blazing fast charging",
                "description": "The OnePlus 13 delivers flagship performance at a competitive price, featuring 100W fast charging, smooth 120Hz display, and powerful Snapdragon processor.",
                "price": Decimal("699.99"),
                "stock_quantity": 35,
                "sku": "OP13-004",
                "category": "Smartphones",
                "is_featured": False,
                "is_new_arrival": False,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Black Eclipse",
                        "size": "256GB",
                        "image_path": "images/products/smartphone-black-oneplus13.jpg",
                        "is_default": True,
                        "quantity": 20,
                    },
                    {
                        "color": "Arctic Dawn",
                        "size": "256GB",
                        "image_path": "images/products/smartphone-white-oneplus13.jpg",
                        "is_default": False,
                        "quantity": 15,
                    },
                ],
            },
            # ── Laptops (4 products) ─────────────────────────────────────────
            {
                "title": 'MacBook Pro 14" M4',
                "slug": "macbook-pro-14-m4",
                "short_description": "Apple's powerful laptop with M4 chip",
                "description": 'The MacBook Pro 14" with M4 chip delivers incredible performance for creative professionals, featuring a stunning Liquid Retina XDR display and all-day battery life.',
                "price": Decimal("1999.99"),
                "stock_quantity": 30,
                "sku": "MBP14M4-005",
                "category": "Laptops",
                "is_featured": True,
                "is_new_arrival": True,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Space Black",
                        "size": "512GB",
                        "image_path": "images/products/laptop-black-macbook-pro-14.jpg",
                        "is_default": True,
                        "quantity": 15,
                    },
                    {
                        "color": "Silver",
                        "size": "512GB",
                        "image_path": "images/products/laptop-silver-macbook-pro-14.jpg",
                        "is_default": False,
                        "quantity": 15,
                    },
                ],
            },
            {
                "title": "Dell XPS 15",
                "slug": "dell-xps-15",
                "short_description": "Premium Windows laptop with stunning display",
                "description": "The Dell XPS 15 combines power and elegance with a 15.6-inch OLED display, Intel Core i7 processor, and premium build quality.",
                "price": Decimal("1499.99"),
                "discounted_price": Decimal("1299.99"),
                "stock_quantity": 25,
                "sku": "DXPS15-006",
                "category": "Laptops",
                "is_featured": False,
                "is_new_arrival": False,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Platinum Silver",
                        "size": "512GB",
                        "image_path": "images/products/laptop-silver-dell-xps15.jpg",
                        "is_default": True,
                        "quantity": 15,
                    },
                    {
                        "color": "Graphite",
                        "size": "512GB",
                        "image_path": "images/products/laptop-black-dell-xps15.jpg",
                        "is_default": False,
                        "quantity": 10,
                    },
                ],
            },
            {
                "title": "ASUS ROG Zephyrus G16",
                "slug": "asus-rog-zephyrus-g16",
                "short_description": "Powerful gaming laptop with RTX 4080",
                "description": "The ROG Zephyrus G16 is a gaming powerhouse featuring NVIDIA RTX 4080, Intel Core i9, and a stunning 240Hz display in a sleek chassis.",
                "price": Decimal("1799.99"),
                "stock_quantity": 20,
                "sku": "ROGZ16-007",
                "category": "Laptops",
                "is_featured": True,
                "is_new_arrival": False,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Eclipse Gray",
                        "size": "1TB",
                        "image_path": "images/products/laptop-gray-asus-rog-zephyrus.jpg",
                        "is_default": True,
                        "quantity": 10,
                    },
                    {
                        "color": "Platinum White",
                        "size": "1TB",
                        "image_path": "images/products/laptop-white-asus-rog-zephyrus.jpg",
                        "is_default": False,
                        "quantity": 10,
                    },
                ],
            },
            {
                "title": "Lenovo ThinkPad X1 Carbon",
                "slug": "lenovo-thinkpad-x1-carbon",
                "short_description": "Business laptop with legendary durability",
                "description": "The ThinkPad X1 Carbon is the ultimate business laptop, featuring military-grade durability, exceptional keyboard, and all-day battery life.",
                "price": Decimal("1399.99"),
                "discounted_price": Decimal("1199.99"),
                "stock_quantity": 30,
                "sku": "TPX1C-008",
                "category": "Laptops",
                "is_featured": False,
                "is_new_arrival": False,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Deep Black",
                        "size": "512GB",
                        "image_path": "images/products/laptop-black-thinkpad-x1.jpg",
                        "is_default": True,
                        "quantity": 30,
                    },
                ],
            },
            # ── Audio (4 products) ───────────────────────────────────────────
            {
                "title": "Sony WH-1000XM6",
                "slug": "sony-wh-1000xm6",
                "short_description": "Industry-leading noise cancelling headphones",
                "description": "The Sony WH-1000XM6 delivers exceptional sound quality with industry-leading noise cancellation, 30-hour battery life, and premium comfort.",
                "price": Decimal("349.99"),
                "discounted_price": Decimal("299.99"),
                "stock_quantity": 50,
                "sku": "SNWH6-009",
                "category": "Audio",
                "is_featured": True,
                "is_new_arrival": True,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Black",
                        "size": "Standard",
                        "image_path": "images/products/headphones-black-sony-xm6.jpg",
                        "is_default": True,
                        "quantity": 30,
                    },
                    {
                        "color": "Platinum Silver",
                        "size": "Standard",
                        "image_path": "images/products/headphones-silver-sony-xm6.jpg",
                        "is_default": False,
                        "quantity": 20,
                    },
                ],
            },
            {
                "title": "Apple AirPods Pro 3",
                "slug": "apple-airpods-pro-3",
                "short_description": "Premium wireless earbuds with spatial audio",
                "description": "AirPods Pro 3 feature adaptive audio, personalized spatial audio, and seamless integration with Apple devices for the ultimate listening experience.",
                "price": Decimal("249.99"),
                "stock_quantity": 70,
                "sku": "APP3-010",
                "category": "Audio",
                "is_featured": False,
                "is_new_arrival": True,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "White",
                        "size": "Standard",
                        "image_path": "images/products/earbuds-white-airpods-pro3.jpg",
                        "is_default": True,
                        "quantity": 70,
                    },
                ],
            },
            {
                "title": "Bose QuietComfort Ultra Earbuds",
                "slug": "bose-quietcomfort-ultra-earbuds",
                "short_description": "Premium earbuds with world-class noise cancellation",
                "description": "Bose QuietComfort Ultra Earbuds deliver immersive audio with breakthrough spatial audio and world-class noise cancellation technology.",
                "price": Decimal("299.99"),
                "discounted_price": Decimal("249.99"),
                "stock_quantity": 40,
                "sku": "BQCUE-011",
                "category": "Audio",
                "is_featured": False,
                "is_new_arrival": False,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Black",
                        "size": "Standard",
                        "image_path": "images/products/earbuds-black-bose-qc-ultra.jpg",
                        "is_default": True,
                        "quantity": 20,
                    },
                    {
                        "color": "White",
                        "size": "Standard",
                        "image_path": "images/products/earbuds-white-bose-qc-ultra.jpg",
                        "is_default": False,
                        "quantity": 20,
                    },
                ],
            },
            {
                "title": "JBL Charge 6",
                "slug": "jbl-charge-6",
                "short_description": "Portable Bluetooth speaker with powerbank",
                "description": "The JBL Charge 6 delivers powerful sound with deep bass, 20-hour battery life, and can charge your devices on the go.",
                "price": Decimal("179.99"),
                "stock_quantity": 55,
                "sku": "JBLC6-012",
                "category": "Audio",
                "is_featured": False,
                "is_new_arrival": False,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Blue",
                        "size": "Standard",
                        "image_path": "images/products/speaker-blue-jbl-charge6.jpg",
                        "is_default": True,
                        "quantity": 20,
                    },
                    {
                        "color": "Black",
                        "size": "Standard",
                        "image_path": "images/products/speaker-black-jbl-charge6.jpg",
                        "is_default": False,
                        "quantity": 20,
                    },
                    {
                        "color": "Red",
                        "size": "Standard",
                        "image_path": "images/products/speaker-red-jbl-charge6.jpg",
                        "is_default": False,
                        "quantity": 15,
                    },
                ],
            },
            # ── Gaming (4 products) ──────────────────────────────────────────
            {
                "title": "PlayStation 5 DualSense Controller",
                "slug": "playstation-5-dualsense-controller",
                "short_description": "Next-gen gaming controller with haptic feedback",
                "description": "Experience gaming like never before with the DualSense controller's haptic feedback, adaptive triggers, and built-in microphone for immersive gameplay.",
                "price": Decimal("69.99"),
                "stock_quantity": 80,
                "sku": "PS5DS-013",
                "category": "Gaming",
                "is_featured": True,
                "is_new_arrival": False,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "White",
                        "size": "Standard",
                        "image_path": "images/products/controller-white-ps5-dualsense.jpg",
                        "is_default": True,
                        "quantity": 30,
                    },
                    {
                        "color": "Midnight Black",
                        "size": "Standard",
                        "image_path": "images/products/controller-black-ps5-dualsense.jpg",
                        "is_default": False,
                        "quantity": 30,
                    },
                    {
                        "color": "Cosmic Red",
                        "size": "Standard",
                        "image_path": "images/products/controller-red-ps5-dualsense.jpg",
                        "is_default": False,
                        "quantity": 20,
                    },
                ],
            },
            {
                "title": "Razer DeathAdder V3 Pro",
                "slug": "razer-deathadder-v3-pro",
                "short_description": "Professional wireless gaming mouse",
                "description": "The DeathAdder V3 Pro delivers ultimate precision with Focus Pro 30K sensor, 90-hour battery life, and ergonomic design for competitive gaming.",
                "price": Decimal("149.99"),
                "discounted_price": Decimal("119.99"),
                "stock_quantity": 45,
                "sku": "RZDAV3-014",
                "category": "Gaming",
                "is_featured": False,
                "is_new_arrival": True,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Black",
                        "size": "Standard",
                        "image_path": "images/products/mouse-black-razer-deathadder-v3.jpg",
                        "is_default": True,
                        "quantity": 25,
                    },
                    {
                        "color": "White",
                        "size": "Standard",
                        "image_path": "images/products/mouse-white-razer-deathadder-v3.jpg",
                        "is_default": False,
                        "quantity": 20,
                    },
                ],
            },
            {
                "title": "Corsair K100 RGB Keyboard",
                "slug": "corsair-k100-rgb-keyboard",
                "short_description": "Premium mechanical gaming keyboard",
                "description": "The K100 RGB features Cherry MX Speed switches, per-key RGB lighting, and a durable aluminum frame for the ultimate typing and gaming experience.",
                "price": Decimal("229.99"),
                "discounted_price": Decimal("189.99"),
                "stock_quantity": 35,
                "sku": "CSK100-015",
                "category": "Gaming",
                "is_featured": False,
                "is_new_arrival": False,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Black",
                        "size": "Full Size",
                        "image_path": "images/products/keyboard-black-corsair-k100.jpg",
                        "is_default": True,
                        "quantity": 35,
                    },
                ],
            },
            {
                "title": "SteelSeries Arctis Nova Pro",
                "slug": "steelseries-arctis-nova-pro",
                "short_description": "Premium gaming headset with Hi-Res audio",
                "description": "The Arctis Nova Pro delivers studio-quality Hi-Res audio with active noise cancellation and premium comfort for extended gaming sessions.",
                "price": Decimal("349.99"),
                "stock_quantity": 30,
                "sku": "SSNP-016",
                "category": "Gaming",
                "is_featured": True,
                "is_new_arrival": False,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Black",
                        "size": "Standard",
                        "image_path": "images/products/headset-black-steelseries-arctis-nova.jpg",
                        "is_default": True,
                        "quantity": 15,
                    },
                    {
                        "color": "White",
                        "size": "Standard",
                        "image_path": "images/products/headset-white-steelseries-arctis-nova.jpg",
                        "is_default": False,
                        "quantity": 15,
                    },
                ],
            },
            # ── Smart Home (4 products) ──────────────────────────────────────
            {
                "title": "Philips Hue Starter Kit",
                "slug": "philips-hue-starter-kit",
                "short_description": "Smart lighting system with millions of colors",
                "description": "Transform your home with Philips Hue smart lights. Control millions of colors, set schedules, and create the perfect ambiance from your smartphone.",
                "price": Decimal("199.99"),
                "discounted_price": Decimal("169.99"),
                "stock_quantity": 40,
                "sku": "PHSK-017",
                "category": "Smart Home",
                "is_featured": True,
                "is_new_arrival": True,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "White",
                        "size": "3-Bulb Kit",
                        "image_path": "images/products/smarthome-white-philips-hue-kit.jpg",
                        "is_default": True,
                        "quantity": 40,
                    },
                ],
            },
            {
                "title": "Amazon Echo Show 10",
                "slug": "amazon-echo-show-10",
                "short_description": "Smart display with motion tracking",
                "description": "The Echo Show 10 features a 10.1-inch HD screen that moves with you, built-in Zigbee hub, and premium sound for the ultimate smart home experience.",
                "price": Decimal("249.99"),
                "stock_quantity": 35,
                "sku": "AESH10-018",
                "category": "Smart Home",
                "is_featured": False,
                "is_new_arrival": False,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Charcoal",
                        "size": "10.1 inch",
                        "image_path": "images/products/smarthome-black-echo-show10.jpg",
                        "is_default": True,
                        "quantity": 20,
                    },
                    {
                        "color": "Glacier White",
                        "size": "10.1 inch",
                        "image_path": "images/products/smarthome-white-echo-show10.jpg",
                        "is_default": False,
                        "quantity": 15,
                    },
                ],
            },
            {
                "title": "Nest Learning Thermostat 4th Gen",
                "slug": "nest-learning-thermostat-4th-gen",
                "short_description": "AI-powered smart thermostat",
                "description": "The Nest Learning Thermostat learns your schedule and preferences to automatically adjust temperature, saving energy while keeping you comfortable.",
                "price": Decimal("279.99"),
                "stock_quantity": 25,
                "sku": "NLT4-019",
                "category": "Smart Home",
                "is_featured": False,
                "is_new_arrival": True,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Stainless Steel",
                        "size": "Standard",
                        "image_path": "images/products/smarthome-silver-nest-thermostat.jpg",
                        "is_default": True,
                        "quantity": 15,
                    },
                    {
                        "color": "Black",
                        "size": "Standard",
                        "image_path": "images/products/smarthome-black-nest-thermostat.jpg",
                        "is_default": False,
                        "quantity": 10,
                    },
                ],
            },
            {
                "title": "Ring Video Doorbell Pro 2",
                "slug": "ring-video-doorbell-pro-2",
                "short_description": "Advanced video doorbell with 3D motion detection",
                "description": "The Ring Video Doorbell Pro 2 features 1536p HD video, 3D motion detection, and advanced pre-roll technology for complete home security.",
                "price": Decimal("249.99"),
                "discounted_price": Decimal("199.99"),
                "stock_quantity": 30,
                "sku": "RVDP2-020",
                "category": "Smart Home",
                "is_featured": False,
                "is_new_arrival": False,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Satin Nickel",
                        "size": "Standard",
                        "image_path": "images/products/smarthome-silver-ring-doorbell-pro2.jpg",
                        "is_default": True,
                        "quantity": 30,
                    },
                ],
            },
            # ── Wearables (4 products) ───────────────────────────────────────
            {
                "title": "Apple Watch Series 10",
                "slug": "apple-watch-series-10",
                "short_description": "Most advanced Apple Watch with health monitoring",
                "description": "The Apple Watch Series 10 features advanced health monitoring, faster performance, and a larger, brighter display for the ultimate smartwatch experience.",
                "price": Decimal("399.99"),
                "stock_quantity": 60,
                "sku": "AWS10-021",
                "category": "Wearables",
                "is_featured": True,
                "is_new_arrival": True,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Midnight",
                        "size": "45mm",
                        "image_path": "images/products/smartwatch-black-apple-watch-s10.jpg",
                        "is_default": True,
                        "quantity": 20,
                    },
                    {
                        "color": "Starlight",
                        "size": "45mm",
                        "image_path": "images/products/smartwatch-silver-apple-watch-s10.jpg",
                        "is_default": False,
                        "quantity": 20,
                    },
                    {
                        "color": "Rose Gold",
                        "size": "41mm",
                        "image_path": "images/products/smartwatch-gold-apple-watch-s10.jpg",
                        "is_default": False,
                        "quantity": 20,
                    },
                ],
            },
            {
                "title": "Samsung Galaxy Watch 7",
                "slug": "samsung-galaxy-watch-7",
                "short_description": "Advanced smartwatch with comprehensive health tracking",
                "description": "The Galaxy Watch 7 offers comprehensive health tracking, sleep monitoring, and seamless integration with Samsung devices for a complete wellness experience.",
                "price": Decimal("299.99"),
                "discounted_price": Decimal("249.99"),
                "stock_quantity": 45,
                "sku": "SGW7-022",
                "category": "Wearables",
                "is_featured": False,
                "is_new_arrival": False,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Cream",
                        "size": "44mm",
                        "image_path": "images/products/smartwatch-white-galaxy-watch7.jpg",
                        "is_default": True,
                        "quantity": 15,
                    },
                    {
                        "color": "Green",
                        "size": "40mm",
                        "image_path": "images/products/smartwatch-green-galaxy-watch7.jpg",
                        "is_default": False,
                        "quantity": 15,
                    },
                    {
                        "color": "Silver",
                        "size": "44mm",
                        "image_path": "images/products/smartwatch-silver-galaxy-watch7.jpg",
                        "is_default": False,
                        "quantity": 15,
                    },
                ],
            },
            {
                "title": "Garmin Fenix 8 Solar",
                "slug": "garmin-fenix-8-solar",
                "short_description": "Rugged GPS smartwatch with solar charging",
                "description": "The Fenix 8 Solar is built for adventure with solar charging, multi-GNSS support, and advanced training metrics for serious athletes and outdoor enthusiasts.",
                "price": Decimal("899.99"),
                "stock_quantity": 20,
                "sku": "GF8S-023",
                "category": "Wearables",
                "is_featured": True,
                "is_new_arrival": False,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Carbon Gray",
                        "size": "47mm",
                        "image_path": "images/products/smartwatch-gray-garmin-fenix8.jpg",
                        "is_default": True,
                        "quantity": 10,
                    },
                    {
                        "color": "Sapphire",
                        "size": "51mm",
                        "image_path": "images/products/smartwatch-blue-garmin-fenix8.jpg",
                        "is_default": False,
                        "quantity": 10,
                    },
                ],
            },
            {
                "title": "Fitbit Charge 6",
                "slug": "fitbit-charge-6",
                "short_description": "Advanced fitness tracker with built-in GPS",
                "description": "The Fitbit Charge 6 offers comprehensive fitness tracking, built-in GPS, heart rate monitoring, and up to 7 days of battery life.",
                "price": Decimal("159.99"),
                "discounted_price": Decimal("129.99"),
                "stock_quantity": 50,
                "sku": "FBC6-024",
                "category": "Wearables",
                "is_featured": False,
                "is_new_arrival": True,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Black",
                        "size": "Small/Large",
                        "image_path": "images/products/smartwatch-black-fitbit-charge6.jpg",
                        "is_default": True,
                        "quantity": 30,
                    },
                    {
                        "color": "Coral",
                        "size": "Small/Large",
                        "image_path": "images/products/smartwatch-coral-fitbit-charge6.jpg",
                        "is_default": False,
                        "quantity": 20,
                    },
                ],
            },
            # ── Networking (3 products) ──────────────────────────────────────
            {
                "title": "ASUS ROG Rapture GT-BE98",
                "slug": "asus-rog-rapture-gt-be98",
                "short_description": "Ultimate gaming router with WiFi 7",
                "description": "The ROG Rapture GT-BE98 delivers ultimate gaming performance with WiFi 7, quad-band connectivity, and advanced gaming features for lag-free online gaming.",
                "price": Decimal("699.99"),
                "stock_quantity": 15,
                "sku": "ROGGT98-025",
                "category": "Networking",
                "is_featured": True,
                "is_new_arrival": True,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Black",
                        "size": "Standard",
                        "image_path": "images/products/router-black-asus-rog-rapture.jpg",
                        "is_default": True,
                        "quantity": 15,
                    },
                ],
            },
            {
                "title": "TP-Link Deco XE75 Pro Mesh",
                "slug": "tp-link-deco-xe75-pro-mesh",
                "short_description": "WiFi 6E mesh system for whole home coverage",
                "description": "The Deco XE75 Pro provides seamless WiFi 6E coverage throughout your home with AI-driven mesh technology and advanced security features.",
                "price": Decimal("349.99"),
                "discounted_price": Decimal("299.99"),
                "stock_quantity": 25,
                "sku": "TPDXE75-026",
                "category": "Networking",
                "is_featured": False,
                "is_new_arrival": False,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "White",
                        "size": "3-Pack",
                        "image_path": "images/products/router-white-tplink-deco-xe75.jpg",
                        "is_default": True,
                        "quantity": 25,
                    },
                ],
            },
            {
                "title": "Netgear Nighthawk RS700S",
                "slug": "netgear-nighthawk-rs700s",
                "short_description": "WiFi 7 router with ultra-fast speeds",
                "description": "The Nighthawk RS700S delivers blazing-fast WiFi 7 speeds up to 19Gbps with advanced QoS and security features for demanding home networks.",
                "price": Decimal("499.99"),
                "stock_quantity": 20,
                "sku": "NGNRS700-027",
                "category": "Networking",
                "is_featured": False,
                "is_new_arrival": False,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Black",
                        "size": "Standard",
                        "image_path": "images/products/router-black-netgear-nighthawk-rs700.jpg",
                        "is_default": True,
                        "quantity": 20,
                    },
                ],
            },
            # ── Cameras (3 products) ─────────────────────────────────────────
            {
                "title": "Sony A7C II",
                "slug": "sony-a7c-ii",
                "short_description": "Compact full-frame mirrorless camera",
                "description": "The Sony A7C II combines full-frame performance in a compact body with advanced AI autofocus, 4K video recording, and exceptional image quality.",
                "price": Decimal("2499.99"),
                "discounted_price": Decimal("2199.99"),
                "stock_quantity": 12,
                "sku": "SNXA7C2-028",
                "category": "Cameras",
                "is_featured": True,
                "is_new_arrival": True,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Silver",
                        "size": "Body Only",
                        "image_path": "images/products/camera-silver-sony-a7c2.jpg",
                        "is_default": True,
                        "quantity": 6,
                    },
                    {
                        "color": "Black",
                        "size": "Body Only",
                        "image_path": "images/products/camera-black-sony-a7c2.jpg",
                        "is_default": False,
                        "quantity": 6,
                    },
                ],
            },
            {
                "title": "GoPro Hero 13 Black",
                "slug": "gopro-hero-13-black",
                "short_description": "Ultimate action camera with 5.3K video",
                "description": "Capture your adventures in stunning 5.3K video with the Hero 13 Black, featuring improved stabilization, longer battery life, and rugged durability.",
                "price": Decimal("399.99"),
                "stock_quantity": 30,
                "sku": "GPH13B-029",
                "category": "Cameras",
                "is_featured": False,
                "is_new_arrival": False,
                "is_best_seller": True,
                "variants": [
                    {
                        "color": "Black",
                        "size": "Standard",
                        "image_path": "images/products/camera-black-gopro-hero13.jpg",
                        "is_default": True,
                        "quantity": 30,
                    },
                ],
            },
            {
                "title": "DJI Osmo Pocket 3",
                "slug": "dji-osmo-pocket-3",
                "short_description": "Ultra-compact handheld camera with gimbal",
                "description": "The DJI Osmo Pocket 3 delivers professional-quality footage in an ultra-compact form factor with 3-axis mechanical gimbal and 4K/120fps recording.",
                "price": Decimal("519.99"),
                "discounted_price": Decimal("449.99"),
                "stock_quantity": 18,
                "sku": "DJIOP3-030",
                "category": "Cameras",
                "is_featured": False,
                "is_new_arrival": True,
                "is_best_seller": False,
                "variants": [
                    {
                        "color": "Midnight Black",
                        "size": "Standard",
                        "image_path": "images/products/camera-black-dji-osmo-pocket3.jpg",
                        "is_default": True,
                        "quantity": 18,
                    },
                ],
            },
        ]

        created_products = {}
        variant_counter = 1
        for prod_data in products_data:
            category = categories[prod_data["category"]]

            product, created = Product.objects.get_or_create(
                slug=prod_data["slug"],
                defaults={
                    "title": prod_data["title"],
                    "short_description": prod_data["short_description"],
                    "description": prod_data["description"],
                    "price": prod_data["price"],
                    "discounted_price": prod_data.get("discounted_price"),
                    "stock_quantity": prod_data["stock_quantity"],
                    "sku": prod_data["sku"],
                    "category": category,
                    "is_featured": prod_data["is_featured"],
                    "is_new_arrival": prod_data["is_new_arrival"],
                    "is_best_seller": prod_data["is_best_seller"],
                    "is_active": True,
                },
            )

            # Create variants
            for variant_data in prod_data["variants"]:
                image = self.get_image(variant_data["image_path"])

                # Skip creating variant if image is required but missing
                if image is None:
                    self.stdout.write(
                        self.style.WARNING(
                            f"Skipping variant {variant_data['color']} for {prod_data['title']} - missing image: {variant_data['image_path']}"
                        )
                    )
                    continue

                ProductVariant.objects.get_or_create(
                    product=product,
                    color=variant_data["color"],
                    size=variant_data["size"],
                    defaults={
                        "image": image,
                        "quantity": variant_data["quantity"],
                        "is_default": variant_data["is_default"],
                        "sku": f"{prod_data['sku']}-V{variant_counter:03d}",
                    },
                )
                variant_counter += 1

            created_products[prod_data["title"]] = product

        self.stdout.write(f"Created {len(created_products)} products with variants.")
        return created_products

    def create_reviews(self, products, admin_user):
        """Create product reviews."""
        self.stdout.write("Creating reviews...")

        reviews_data = [
            # Samsung Galaxy S25 Ultra
            {
                "product": "Samsung Galaxy S25 Ultra",
                "user_email": "john@example.com",
                "ratings": 5,
                "comment": "Amazing flagship phone! The AI features are incredible and the camera quality is outstanding.",
                "is_approved": True,
            },
            {
                "product": "Samsung Galaxy S25 Ultra",
                "user_email": "jane@example.com",
                "ratings": 4,
                "comment": "Great phone overall, but the price is quite high. The S Pen functionality is excellent.",
                "is_approved": True,
            },
            # iPhone 16 Pro
            {
                "product": "iPhone 16 Pro",
                "user_email": "mike@example.com",
                "ratings": 5,
                "comment": "Best iPhone yet! The A18 Pro chip is blazing fast and the camera system is phenomenal.",
                "is_approved": True,
            },
            {
                "product": "iPhone 16 Pro",
                "user_email": "sarah@example.com",
                "ratings": 5,
                "comment": "Seamless integration with my other Apple devices. The ProMotion display is buttery smooth.",
                "is_approved": True,
            },
            # Sony WH-1000XM6
            {
                "product": "Sony WH-1000XM6",
                "user_email": "tom@example.com",
                "ratings": 5,
                "comment": "Industry-leading noise cancellation! Perfect for flights and commuting.",
                "is_approved": True,
            },
            {
                "product": "Sony WH-1000XM6",
                "user_email": "john@example.com",
                "ratings": 5,
                "comment": "Sound quality is exceptional. The 30-hour battery life is a game changer.",
                "is_approved": True,
            },
            # MacBook Pro 14" M4
            {
                "product": 'MacBook Pro 14" M4',
                "user_email": "jane@example.com",
                "ratings": 5,
                "comment": "Incredible performance for video editing. The M4 chip handles everything I throw at it.",
                "is_approved": True,
            },
            {
                "product": 'MacBook Pro 14" M4',
                "user_email": "mike@example.com",
                "ratings": 4,
                "comment": "Great laptop but expensive. The display quality is stunning though.",
                "is_approved": True,
            },
            # PlayStation 5 DualSense Controller
            {
                "product": "PlayStation 5 DualSense Controller",
                "user_email": "sarah@example.com",
                "ratings": 5,
                "comment": "The haptic feedback is revolutionary! Gaming feels so much more immersive.",
                "is_approved": True,
            },
            {
                "product": "PlayStation 5 DualSense Controller",
                "user_email": "tom@example.com",
                "ratings": 5,
                "comment": "Best controller I've ever used. The adaptive triggers are amazing.",
                "is_approved": True,
            },
            # Apple Watch Series 10
            {
                "product": "Apple Watch Series 10",
                "user_email": "john@example.com",
                "ratings": 5,
                "comment": "Perfect fitness companion. The health monitoring features are incredibly accurate.",
                "is_approved": True,
            },
            {
                "product": "Apple Watch Series 10",
                "user_email": "jane@example.com",
                "ratings": 4,
                "comment": "Love the larger display and faster performance. Battery life could be better.",
                "is_approved": True,
            },
            # Dell XPS 15
            {
                "product": "Dell XPS 15",
                "user_email": "mike@example.com",
                "ratings": 4,
                "comment": "Excellent Windows laptop with beautiful OLED display. Great for productivity.",
                "is_approved": True,
            },
            # Bose QuietComfort Ultra Earbuds
            {
                "product": "Bose QuietComfort Ultra Earbuds",
                "user_email": "sarah@example.com",
                "ratings": 5,
                "comment": "Best noise cancelling earbuds on the market. Sound quality is pristine.",
                "is_approved": True,
            },
            # Razer DeathAdder V3 Pro
            {
                "product": "Razer DeathAdder V3 Pro",
                "user_email": "tom@example.com",
                "ratings": 5,
                "comment": "Perfect gaming mouse. The precision and ergonomics are unmatched.",
                "is_approved": True,
            },
            # Samsung Galaxy Watch 7
            {
                "product": "Samsung Galaxy Watch 7",
                "user_email": "john@example.com",
                "ratings": 4,
                "comment": "Great smartwatch with comprehensive health tracking. Works perfectly with my Galaxy phone.",
                "is_approved": True,
            },
        ]

        for review_data in reviews_data:
            product = products[review_data["product"]]
            user = User.objects.get(email=review_data["user_email"])

            Review.objects.get_or_create(
                product=product,
                user=user,
                defaults={
                    "ratings": review_data["ratings"],
                    "comment": review_data["comment"],
                    "is_approved": review_data["is_approved"],
                },
            )

        self.stdout.write(f"Created {len(reviews_data)} reviews.")

    def create_hero_content(self, products):
        """Create hero sliders, banners, and countdown content."""
        self.stdout.write("Creating hero content...")

        # Hero Sliders
        slider_data = [
            {
                "title": "Latest Smartphone Technology",
                "subtitle": "Discover the Samsung Galaxy S25 Ultra with AI features",
                "product": "Samsung Galaxy S25 Ultra",
                "image_path": "images/products/smartphone-black-samsung-s25-ultra.webp",
                "order": 1,
            },
            {
                "title": "Premium Audio Experience",
                "subtitle": "Sony WH-1000XM6 with industry-leading noise cancellation",
                "product": "Sony WH-1000XM6",
                "image_path": "images/products/headphones-black-large.png",
                "order": 2,
            },
        ]

        for slider in slider_data:
            image = self.get_image(slider["image_path"])
            product = products[slider["product"]]

            HeroSlider.objects.get_or_create(
                title=slider["title"],
                defaults={
                    "subtitle": slider["subtitle"],
                    "image": image,
                    "product": product,
                    "order": slider["order"],
                    "is_active": True,
                },
            )

        # Hero Banners
        banner_data = [
            {
                "title": "Gaming Gear Collection",
                "subtitle": "Professional gaming equipment for serious gamers",
                "product": "PlayStation 5 DualSense Controller",
                "image_path": "images/countdown/abstract-black-white-bg.png",
            },
        ]

        for banner in banner_data:
            image = self.get_image(banner["image_path"])
            product = products[banner["product"]]

            HeroBanner.objects.get_or_create(
                title=banner["title"],
                defaults={
                    "subtitle": banner["subtitle"],
                    "image": image,
                    "product": product,
                    "is_active": True,
                },
            )

        # Countdown
        countdown_product = products["Sony WH-1000XM6"]
        expire_date = timezone.now() + timedelta(days=7)

        Countdown.objects.get_or_create(
            title="Flash Sale - Limited Time",
            defaults={
                "product": countdown_product,
                "expire_date": expire_date,
                "is_active": True,
            },
        )

        self.stdout.write("Created hero content.")

    def create_coupons(self):
        """Create discount coupons."""
        self.stdout.write("Creating coupons...")

        coupons_data = [
            {
                "code": "WELCOME20",
                "name": "Welcome Discount",
                "discount_type": "percentage",
                "discount_value": Decimal("20.00"),
                "max_redemptions": 100,
                "min_order_amount": Decimal("50.00"),
                "expires_at": timezone.now() + timedelta(days=30),
            },
            {
                "code": "TECH30",
                "name": "Tech Sale",
                "discount_type": "percentage",
                "discount_value": Decimal("30.00"),
                "max_redemptions": 50,
                "min_order_amount": Decimal("100.00"),
                "expires_at": timezone.now() + timedelta(days=14),
            },
            {
                "code": "FREESHIP",
                "name": "Free Shipping",
                "discount_type": "fixed",
                "discount_value": Decimal("15.00"),
                "max_redemptions": 200,
                "min_order_amount": Decimal("75.00"),
                "expires_at": timezone.now() + timedelta(days=60),
            },
        ]

        for coupon_data in coupons_data:
            Coupon.objects.get_or_create(code=coupon_data["code"], defaults=coupon_data)

        self.stdout.write(f"Created {len(coupons_data)} coupons.")

    def create_blog_content(self, admin_user):
        """Create blog categories and posts."""
        self.stdout.write("Creating blog content...")

        # Blog Categories
        blog_categories = [
            {"name": "Technology", "slug": "technology"},
            {"name": "Gaming", "slug": "gaming"},
            {"name": "Smart Home", "slug": "smart-home"},
        ]

        created_blog_categories = {}
        for cat_data in blog_categories:
            category, created = BlogCategory.objects.get_or_create(
                slug=cat_data["slug"], defaults={"name": cat_data["name"]}
            )
            created_blog_categories[cat_data["name"]] = category

        # Blog Posts
        blog_posts = [
            {
                "title": "Top 10 Smartphones of 2024: A Comprehensive Review",
                "slug": "top-10-smartphones-2024-comprehensive-review",
                "content": "<p>The smartphone market in 2024 has been dominated by incredible innovations in AI, camera technology, and performance. From the Samsung Galaxy S25 Ultra's revolutionary AI features to the iPhone 16 Pro's advanced A18 Pro chip, this year has delivered exceptional devices.</p><p>Our comprehensive review covers the latest flagship smartphones, focusing on performance, camera quality, battery life, and overall value for money. Whether you're looking for the best camera phone or the most powerful processor, we've got you covered.</p>",
                "category": "Technology",
                "image_path": "images/products/headphones-blue-large.png",
                "tags": ["smartphones", "technology", "2024", "reviews", "flagship"],
                "is_featured": True,
                "meta_title": "Best Smartphones 2024 - Complete Review Guide | TechNova",
                "meta_description": "Discover the top 10 smartphones of 2024 with our comprehensive review guide covering the latest innovations in mobile technology and AI features.",
            },
            {
                "title": "Gaming Setup Essentials: Controllers, Keyboards, and More",
                "slug": "gaming-setup-essentials-controllers-keyboards-more",
                "content": "<p>Building the perfect gaming setup requires the right combination of controllers, keyboards, mice, and headsets. In this comprehensive guide, we explore the essential components that can elevate your gaming experience to professional levels.</p><p>From the revolutionary haptic feedback of the PlayStation 5 DualSense controller to the precision of the Razer DeathAdder V3 Pro mouse, learn what makes the difference between casual and competitive gaming setups.</p>",
                "category": "Gaming",
                "image_path": "images/products/controller-black-red-large.png",
                "tags": ["gaming", "controllers", "keyboards", "setup", "esports"],
                "is_featured": False,
                "meta_title": "Ultimate Gaming Setup Guide - Controllers and Accessories | TechNova",
                "meta_description": "Complete guide to building the perfect gaming setup with the right controllers, keyboards, and accessories for competitive gaming.",
            },
            {
                "title": "Smart Home Revolution: The Future of Connected Living",
                "slug": "smart-home-revolution-future-connected-living",
                "content": "<p>Transform your home into a smart, connected ecosystem with the latest in home automation technology. From Philips Hue smart lighting systems to the Amazon Echo Show 10's motion-tracking display, discover how technology is revolutionizing modern living.</p><p>We review the latest smart home devices and provide practical tips for creating an efficient, secure, and convenient smart home environment that adapts to your lifestyle.</p>",
                "category": "Smart Home",
                "image_path": "images/products/blender-white.png",
                "tags": [
                    "smart home",
                    "automation",
                    "IoT",
                    "connected devices",
                    "future",
                ],
                "is_featured": True,
                "meta_title": "Smart Home Guide - Connected Living Technology | TechNova",
                "meta_description": "Discover the best smart home devices and automation systems for creating the perfect connected living experience.",
            },
        ]

        for post_data in blog_posts:
            category = created_blog_categories[post_data["category"]]
            image = self.get_image(post_data["image_path"])

            Blog.objects.get_or_create(
                slug=post_data["slug"],
                defaults={
                    "title": post_data["title"],
                    "content": post_data["content"],
                    "category": category,
                    "author": admin_user,
                    "image": image,
                    "tags": post_data["tags"],
                    "is_featured": post_data["is_featured"],
                    "is_active": True,
                    "meta_title": post_data["meta_title"],
                    "meta_description": post_data["meta_description"],
                },
            )

        self.stdout.write(f"Created {len(blog_posts)} blog posts.")

    def create_settings(self):
        """Create SEO and header settings."""
        self.stdout.write("Creating settings...")

        # SEO Settings
        SeoSetting.objects.get_or_create(
            site_name="TechNova",
            defaults={
                "site_title": "TechNova - Your Premier Electronics Destination",
                "metadescription": "Discover the latest in smartphones, laptops, gaming gear, and smart home devices at TechNova. Premium electronics, competitive prices, and exceptional customer service.",
                "meta_keywords": "electronics, smartphones, laptops, gaming, smart home, wearables, cameras, networking, tech gadgets",
                "email": "support@technova.com",
                "phone": "+1 (555) 123-4567",
                "address": "123 Tech Boulevard, Innovation District, TD 12345",
            },
        )

        # Header Settings (if logo images are available)
        logo_image = self.get_image("images/logo/brand-mark.svg")
        if logo_image:
            HeaderSetting.objects.get_or_create(
                defaults={
                    "header_logo": logo_image,
                    "email_logo": logo_image,
                    "footer_logo": logo_image,
                }
            )

        self.stdout.write("Created settings.")
