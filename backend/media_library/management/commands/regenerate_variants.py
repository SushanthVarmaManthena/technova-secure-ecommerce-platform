"""
Variant regeneration command for TechNova e-commerce platform.

This command regenerates image variants for existing MediaImage records,
useful for adding new variant sizes or fixing corrupted variants.
"""

import logging
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q
from media_library.models import MediaImage
from media_library.services import ImageVariantService

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Regenerate image variants for existing MediaImage records"

    def add_arguments(self, parser):
        parser.add_argument(
            "--size",
            type=str,
            choices=["thumbnail", "medium", "large", "all"],
            default="all",
            help="Specific variant size to regenerate (default: all)",
        )
        parser.add_argument(
            "--image-id",
            type=str,
            help="Regenerate variants for a specific image ID",
        )
        parser.add_argument(
            "--missing-only",
            action="store_true",
            help="Only regenerate missing variants, skip existing ones",
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Force regeneration even if variants already exist",
        )
        parser.add_argument(
            "--batch-size",
            type=int,
            default=10,
            help="Number of images to process in each batch (default: 10)",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be regenerated without actually doing it",
        )

    def handle(self, *args, **options):
        """Execute the regenerate variants command."""
        size = options["size"]
        image_id = options["image_id"]
        missing_only = options["missing_only"]
        force = options["force"]
        batch_size = options["batch_size"]
        dry_run = options["dry_run"]

        if dry_run:
            self.stdout.write(
                self.style.WARNING("DRY RUN MODE - No variants will be generated")
            )

        # Validate options
        if missing_only and force:
            raise CommandError("Cannot use --missing-only and --force together")

        # Get target images
        if image_id:
            try:
                images = [MediaImage.objects.get(id=image_id)]
            except MediaImage.DoesNotExist:
                raise CommandError(f"MediaImage with ID {image_id} not found")
        else:
            images = self._get_target_images(missing_only, size)

        if not images:
            self.stdout.write(self.style.SUCCESS("No images need variant regeneration"))
            return

        # Show what will be processed
        self._show_regeneration_plan(images, size, missing_only, force)

        if not dry_run:
            # Process images in batches
            self._process_images_in_batches(images, size, force, batch_size)
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Dry run completed. Would process {len(images)} images."
                )
            )

    def _get_target_images(self, missing_only, size):
        """Get list of images that need variant regeneration."""
        if missing_only:
            # Find images that are missing specific variants
            if size == "all":
                # Images missing any variants
                images = MediaImage.objects.filter(
                    Q(has_variants=False) | Q(variant_sizes__isnull=True)
                )
            else:
                # Images missing specific variant size
                images = MediaImage.objects.exclude(variant_sizes__contains=[size])
        else:
            # All images (will be filtered by force flag during processing)
            images = MediaImage.objects.all()

        return list(images)

    def _show_regeneration_plan(self, images, size, missing_only, force):
        """Show what will be regenerated."""
        self.stdout.write(self.style.WARNING("\n=== REGENERATION PLAN ==="))
        self.stdout.write(f"Target images: {len(images)}")
        self.stdout.write(f"Variant size: {size}")
        self.stdout.write(
            f"Mode: {'Missing only' if missing_only else 'Force' if force else 'Smart'}"
        )

        # Estimate variants to be created
        total_variants = 0
        size_names = ["thumbnail", "medium", "large"] if size == "all" else [size]

        for image in images[:5]:  # Sample first 5 images
            existing_variants = set(image.variant_sizes or [])
            for size_name in size_names:
                if force or size_name not in existing_variants:
                    total_variants += 1

        # Extrapolate for all images
        if len(images) > 5:
            avg_per_image = total_variants / min(5, len(images))
            total_variants = int(avg_per_image * len(images))

        self.stdout.write(f"Estimated variants to create: {total_variants}")
        self.stdout.write("=" * 25)

    def _process_images_in_batches(self, images, size, force, batch_size):
        """Process images in batches to avoid memory issues."""
        total_images = len(images)
        total_variants_created = 0
        total_errors = 0

        self.stdout.write(
            f"\nProcessing {total_images} images in batches of {batch_size}..."
        )

        for i in range(0, total_images, batch_size):
            batch = images[i : i + batch_size]
            batch_start = i + 1
            batch_end = min(i + batch_size, total_images)

            self.stdout.write(f"\nProcessing batch {batch_start}-{batch_end}...")

            batch_variants, batch_errors = self._process_batch(batch, size, force)
            total_variants_created += batch_variants
            total_errors += batch_errors

            # Show progress
            progress = (batch_end / total_images) * 100
            self.stdout.write(f"Progress: {progress:.1f}% ({batch_end}/{total_images})")

        # Show final results
        self._show_final_results(total_images, total_variants_created, total_errors)

    def _process_batch(self, images, size, force):
        """Process a batch of images."""
        variants_created = 0
        errors = 0

        for image in images:
            try:
                image_variants = self._regenerate_image_variants(image, size, force)
                variants_created += len(image_variants)

                if image_variants:
                    variant_names = list(image_variants.keys())
                    self.stdout.write(
                        f"  ✓ {image.title or image.id}: {len(image_variants)} variants ({', '.join(variant_names)})"
                    )
                else:
                    self.stdout.write(
                        f"  - {image.title or image.id}: No variants needed"
                    )

            except Exception as e:
                errors += 1
                logger.error(f"Error processing image {image.id}: {e}")
                self.stdout.write(
                    self.style.ERROR(f"  ✗ {image.title or image.id}: {str(e)}")
                )

        return variants_created, errors

    def _regenerate_image_variants(self, image, size, force):
        """Regenerate variants for a single image."""
        if size == "all":
            size_names = list(ImageVariantService.VARIANT_SIZES.keys())
        else:
            size_names = [size]

        variants_created = {}
        existing_variants = set(image.variant_sizes or [])

        for size_name in size_names:
            should_create = force or size_name not in existing_variants

            if should_create:
                try:
                    # Delete existing variant if forcing regeneration
                    if force and size_name in existing_variants:
                        ImageVariantService.delete_variant(image, size_name)

                    # Create new variant
                    variant = ImageVariantService.create_variant(image, size_name)
                    if variant:
                        variants_created[size_name] = variant

                except Exception as e:
                    logger.error(
                        f"Error creating variant {size_name} for image {image.id}: {e}"
                    )
                    raise

        return variants_created

    def _show_final_results(self, total_images, total_variants_created, total_errors):
        """Show final regeneration results."""
        self.stdout.write(self.style.SUCCESS(f"\n=== REGENERATION RESULTS ==="))
        self.stdout.write(f"Images processed: {total_images}")
        self.stdout.write(f"Variants created: {total_variants_created}")

        if total_errors > 0:
            self.stdout.write(self.style.WARNING(f"Errors encountered: {total_errors}"))
        else:
            self.stdout.write(self.style.SUCCESS("✓ No errors encountered"))

        success_rate = (
            ((total_images - total_errors) / total_images * 100)
            if total_images > 0
            else 0
        )
        self.stdout.write(f"Success rate: {success_rate:.1f}%")

        self.stdout.write("=" * 28)

        if total_variants_created > 0:
            self.stdout.write(
                self.style.SUCCESS(
                    f"\nSuccessfully regenerated {total_variants_created} variants!"
                )
            )

        if total_errors > 0:
            self.stdout.write(
                self.style.WARNING(f"\nSome errors occurred. Check logs for details.")
            )
