"""
Management command to seed content data including testimonials and promotional banners.
"""

from django.core.management.base import BaseCommand
from content.models import Testimonial, PromotionalBanner
from media_library.models import MediaImage


class Command(BaseCommand):
    help = "Seed testimonials and promotional banners"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing content before seeding",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            self.stdout.write("Clearing existing content...")
            Testimonial.objects.all().delete()
            PromotionalBanner.objects.all().delete()
            self.stdout.write(self.style.SUCCESS("Cleared existing content"))

        self.stdout.write("Seeding testimonials...")
        self.seed_testimonials()

        self.stdout.write("Seeding promotional banners...")
        self.seed_promotional_banners()

        self.stdout.write(self.style.SUCCESS("Successfully seeded content data"))

    def seed_testimonials(self):
        """Create sample testimonials."""
        testimonials_data = [
            {
                "review": "TechNova has completely transformed my tech shopping experience. The quality of products and customer service is exceptional. I found exactly what I needed for my home office setup.",
                "author_name": "Davis Dorwart",
                "author_role": "Serial Entrepreneur",
                "order": 1,
            },
            {
                "review": "Amazing selection of electronics and gadgets! The website is easy to navigate and the delivery was super fast. Highly recommend for anyone looking for quality tech products.",
                "author_name": "Wilson Dias",
                "author_role": "Backend Developer",
                "order": 2,
            },
            {
                "review": "The best electronics store I have ever shopped at. Great prices, authentic products, and excellent customer support. Will definitely be shopping here again!",
                "author_name": "Sarah Johnson",
                "author_role": "UX Designer",
                "order": 3,
            },
            {
                "review": "TechNova offers cutting-edge technology at competitive prices. Their product descriptions are detailed and accurate. Perfect for tech enthusiasts like myself.",
                "author_name": "Michael Chen",
                "author_role": "Software Engineer",
                "order": 4,
            },
        ]

        for data in testimonials_data:
            testimonial, created = Testimonial.objects.get_or_create(
                author_name=data["author_name"], defaults=data
            )
            if created:
                self.stdout.write(f"Created testimonial: {testimonial.author_name}")
            else:
                self.stdout.write(
                    f"Testimonial already exists: {testimonial.author_name}"
                )

    def seed_promotional_banners(self):
        """Create sample promotional banners linked to real products."""

        # Get some real products to link to
        from catalog.models import Product

        try:
            # Get specific products for promotions
            samsung_phone = Product.objects.filter(
                title__icontains="Samsung Galaxy"
            ).first()
            iphone = Product.objects.filter(title__icontains="iPhone").first()
            macbook = Product.objects.filter(title__icontains="MacBook").first()
            headphones = Product.objects.filter(title__icontains="Sony WH").first()
            laptop = Product.objects.filter(title__icontains="Dell XPS").first()

            banners_data = [
                {
                    "title": "UP TO 50% OFF",
                    "subtitle": "Electronics Mega Sale",
                    "description": "Discover amazing deals on smartphones, laptops, and accessories. Limited time offer on premium tech products.",
                    "link": "/shop",
                    "button_text": "Shop Now",
                    "banner_type": "large",
                    "background_color": "#F6F7FB",
                    "order": 1,
                    "product": samsung_phone,  # Link to real product
                },
                {
                    "title": "Gaming Zone",
                    "subtitle": "Gaming Accessories",
                    "discount": "Up to 40% OFF",
                    "link": (
                        f"/products/{laptop.slug}"
                        if laptop
                        else "/shop?category=gaming"
                    ),
                    "button_text": "Game On",
                    "banner_type": "small",
                    "background_color": "#E3F2FD",
                    "button_color": "bg-blue hover:bg-blue-dark",
                    "order": 2,
                    "product": laptop,  # Link to real product
                },
                {
                    "title": "Smart Audio",
                    "subtitle": "Premium Headphones",
                    "description": "Experience crystal-clear sound with our premium audio collection.",
                    "link": (
                        f"/products/{headphones.slug}"
                        if headphones
                        else "/shop?category=audio"
                    ),
                    "button_text": "Listen Now",
                    "banner_type": "small",
                    "background_color": "#FFF3E0",
                    "right_align": True,
                    "button_color": "bg-orange hover:bg-orange-dark",
                    "order": 3,
                    "product": headphones,  # Link to real product
                },
                {
                    "title": "Flash Sale",
                    "subtitle": "iPhone Special Offer",
                    "discount": "Up to 70% OFF",
                    "link": (
                        f"/products/{iphone.slug}" if iphone else "/shop?sale=flash"
                    ),
                    "button_text": "Grab Deal",
                    "banner_type": "featured",
                    "background_color": "#F3E5F5",
                    "button_color": "bg-purple hover:bg-purple-dark",
                    "order": 4,
                    "product": iphone,  # Link to real product
                },
                {
                    "title": "New Arrivals",
                    "subtitle": "MacBook Pro M4",
                    "description": "Be the first to get your hands on the newest MacBook Pro with M4 chip.",
                    "link": (
                        f"/products/{macbook.slug}"
                        if macbook
                        else "/shop?filter=new-arrivals"
                    ),
                    "button_text": "Discover",
                    "banner_type": "featured",
                    "background_color": "#E8F5E8",
                    "button_color": "bg-green hover:bg-green-dark",
                    "order": 5,
                    "product": macbook,  # Link to real product
                },
            ]

            # Try to get a default image, create a placeholder if none exists
            try:
                default_image = MediaImage.objects.first()
            except MediaImage.DoesNotExist:
                default_image = None

            for data in banners_data:
                # Add default image if available, or use product image if linked
                if (
                    data.get("product")
                    and hasattr(data["product"], "variants")
                    and data["product"].variants.exists()
                ):
                    # Use the product's default variant image if available
                    default_variant = (
                        data["product"].variants.filter(is_default=True).first()
                    )
                    if default_variant and default_variant.image:
                        data["image"] = default_variant.image
                    elif default_image:
                        data["image"] = default_image
                elif default_image:
                    data["image"] = default_image

                banner, created = PromotionalBanner.objects.get_or_create(
                    title=data["title"], banner_type=data["banner_type"], defaults=data
                )
                if created:
                    self.stdout.write(
                        f'Created promotional banner: {banner.title} ({banner.banner_type}) -> {banner.product.title if banner.product else "No product"}'
                    )
                else:
                    self.stdout.write(
                        f"Promotional banner already exists: {banner.title}"
                    )

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"Error creating promotional banners: {e}")
            )
            # Fallback to banners without products if there's an issue
            self.stdout.write("Creating fallback promotional banners...")

            banners_data = [
                {
                    "title": "UP TO 50% OFF",
                    "subtitle": "Electronics Mega Sale",
                    "description": "Discover amazing deals on smartphones, laptops, and accessories.",
                    "link": "/shop",
                    "button_text": "Shop Now",
                    "banner_type": "large",
                    "background_color": "#F6F7FB",
                    "order": 1,
                },
            ]

            try:
                default_image = MediaImage.objects.first()
            except MediaImage.DoesNotExist:
                default_image = None

            for data in banners_data:
                if default_image:
                    data["image"] = default_image

                banner, created = PromotionalBanner.objects.get_or_create(
                    title=data["title"], banner_type=data["banner_type"], defaults=data
                )
                if created:
                    self.stdout.write(f"Created fallback banner: {banner.title}")
                else:
                    self.stdout.write(f"Fallback banner already exists: {banner.title}")
