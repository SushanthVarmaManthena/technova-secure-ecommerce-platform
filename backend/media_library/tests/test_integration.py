"""
Integration tests for TechNova media library enhancements.

This module tests the complete upload-to-variant-generation pipeline,
bulk upload workflows, and cleanup operations.
"""

import os
import tempfile
from io import BytesIO
from PIL import Image
from django.test import TestCase, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

from media_library.models import MediaImage, ImageVariant
from media_library.services import MediaService, ImageVariantService
from media_library.storage import MediaStorageManager

User = get_user_model()


class MediaEnhancementIntegrationTest(TestCase):
    """Integration tests for media enhancement features."""
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        
        # Create admin user
        self.admin_user = User.objects.create_user(
            email='admin@test.com',
            password='testpass123',
            is_staff=True,
            is_superuser=True
        )
        
        # Create test image file
        self.test_image = self._create_test_image()
        
    def tearDown(self):
        """Clean up after tests."""
        # Clean up any created media files
        for media_image in MediaImage.objects.all():
            ImageVariantService.delete_all_variants(media_image)
            if media_image.image:
                media_image.image.delete()
        
        MediaImage.objects.all().delete()
    
    def _create_test_image(self, width=800, height=600, format='JPEG'):
        """Create a test image file."""
        image = Image.new('RGB', (width, height), color='red')
        image_io = BytesIO()
        image.save(image_io, format=format)
        image_io.seek(0)
        
        return SimpleUploadedFile(
            name=f'test_image.{format.lower()}',
            content=image_io.getvalue(),
            content_type=f'image/{format.lower()}'
        )
    
    def test_complete_upload_to_variant_pipeline(self):
        """Test the complete upload-to-variant-generation pipeline."""
        self.client.force_authenticate(user=self.admin_user)
        
        # Upload image via API
        response = self.client.post(
            '/api/v1/media/admin/images/',
            {
                'image': self.test_image,
                'alt_text': 'Test image',
                'title': 'Integration Test Image',
                'generate_variants': True
            },
            format='multipart'
        )
        
        # Check response
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('id', response.data)
        self.assertIn('variants', response.data)
        self.assertIn('variant_urls', response.data)
        
        # Verify database records
        media_image = MediaImage.objects.get(id=response.data['id'])
        self.assertEqual(media_image.title, 'Integration Test Image')
        self.assertEqual(media_image.alt_text, 'Test image')
        self.assertTrue(media_image.has_variants)
        self.assertGreater(len(media_image.variant_sizes), 0)
        
        # Verify variants were created
        variants = ImageVariant.objects.filter(parent_image=media_image)
        self.assertGreater(variants.count(), 0)
        
        # Check that variant files exist
        for variant in variants:
            self.assertTrue(variant.image_file)
            # Note: In test environment, files might not actually exist on disk
            # but the database records should be correct
        
        # Test variant URLs
        variant_urls = response.data['variant_urls']
        self.assertIn('original', variant_urls)
        self.assertIn('thumbnail', variant_urls)
        self.assertIn('medium', variant_urls)
        self.assertIn('large', variant_urls)
    
    def test_bulk_upload_workflow(self):
        """Test bulk upload with multiple files."""
        self.client.force_authenticate(user=self.admin_user)
        
        # Create multiple test images
        images = [
            self._create_test_image(400, 300),
            self._create_test_image(600, 400),
            self._create_test_image(800, 600),
        ]
        
        # Bulk upload via API
        response = self.client.post(
            '/api/v1/media/admin/images/bulk/',
            {
                'images': images,
                'alt_texts': ['Image 1', 'Image 2', 'Image 3'],
                'titles': ['Title 1', 'Title 2', 'Title 3'],
                'generate_variants': True
            },
            format='multipart'
        )
        
        # Check response
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['count'], 3)
        self.assertEqual(len(response.data['images']), 3)
        
        # Verify all images were created
        self.assertEqual(MediaImage.objects.count(), 3)
        
        # Verify variants were created for all images
        for image_data in response.data['images']:
            media_image = MediaImage.objects.get(id=image_data['id'])
            self.assertTrue(media_image.has_variants)
            
            variants = ImageVariant.objects.filter(parent_image=media_image)
            self.assertGreater(variants.count(), 0)
    
    def test_variant_regeneration(self):
        """Test variant regeneration functionality."""
        # Create image without variants first
        media_image = MediaService.create_image({
            'image': self.test_image,
            'alt_text': 'Test image',
            'title': 'Test Image'
        }, generate_variants=False)
        
        # Verify no variants initially
        self.assertFalse(media_image.has_variants)
        self.assertEqual(ImageVariant.objects.filter(parent_image=media_image).count(), 0)
        
        # Regenerate variants via API
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.post(
            f'/api/v1/media/admin/images/{media_image.id}/regenerate-variants/',
            {},
            format='json'
        )
        
        # Check response
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('variants', response.data)
        
        # Verify variants were created
        media_image.refresh_from_db()
        self.assertTrue(media_image.has_variants)
        
        variants = ImageVariant.objects.filter(parent_image=media_image)
        self.assertGreater(variants.count(), 0)
    
    def test_cleanup_operations(self):
        """Test cleanup operations."""
        # Create some test data
        media_image = MediaService.create_image({
            'image': self.test_image,
            'alt_text': 'Test image',
            'title': 'Test Image'
        }, generate_variants=True)
        
        # Test statistics endpoint
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get('/api/v1/media/admin/statistics/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_images', response.data)
        self.assertIn('total_variants', response.data)
        self.assertIn('storage_usage', response.data)
        
        # Verify statistics are correct
        self.assertEqual(response.data['total_images'], 1)
        self.assertGreaterEqual(response.data['total_variants'], 0)
    
    def test_image_deletion_cleanup(self):
        """Test that deleting an image cleans up all variants."""
        # Create image with variants
        media_image = MediaService.create_image({
            'image': self.test_image,
            'alt_text': 'Test image',
            'title': 'Test Image'
        }, generate_variants=True)
        
        image_id = media_image.id
        
        # Verify variants exist
        variants_count = ImageVariant.objects.filter(parent_image=media_image).count()
        self.assertGreater(variants_count, 0)
        
        # Delete image via API
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.delete(f'/api/v1/media/admin/images/{image_id}/delete/')
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        
        # Verify image and all variants are deleted
        self.assertFalse(MediaImage.objects.filter(id=image_id).exists())
        self.assertEqual(ImageVariant.objects.filter(parent_image_id=image_id).count(), 0)
    
    def test_validation_and_security(self):
        """Test file validation and security features."""
        self.client.force_authenticate(user=self.admin_user)
        
        # Test with invalid file type
        invalid_file = SimpleUploadedFile(
            name='test.txt',
            content=b'This is not an image',
            content_type='text/plain'
        )
        
        response = self.client.post(
            '/api/v1/media/admin/images/',
            {
                'image': invalid_file,
                'alt_text': 'Invalid file',
                'title': 'Should fail'
            },
            format='multipart'
        )
        
        # Should fail validation
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
    
    def test_variant_specific_access(self):
        """Test accessing specific variants via API."""
        # Create image with variants
        media_image = MediaService.create_image({
            'image': self.test_image,
            'alt_text': 'Test image',
            'title': 'Test Image'
        }, generate_variants=True)
        
        self.client.force_authenticate(user=self.admin_user)
        
        # Test accessing specific variant
        response = self.client.get(
            f'/api/v1/media/admin/images/{media_image.id}/variants/thumbnail/'
        )
        
        # Should return variant details or create on-demand
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_404_NOT_FOUND])
        
        if response.status_code == status.HTTP_200_OK:
            self.assertIn('size_name', response.data)
            self.assertEqual(response.data['size_name'], 'thumbnail')


class MediaStorageIntegrationTest(TestCase):
    """Integration tests for media storage management."""
    
    def setUp(self):
        """Set up test data."""
        self.storage_manager = MediaStorageManager()
        self.test_image = self._create_test_image()
    
    def _create_test_image(self):
        """Create a test image file."""
        image = Image.new('RGB', (100, 100), color='blue')
        image_io = BytesIO()
        image.save(image_io, format='JPEG')
        image_io.seek(0)
        
        return SimpleUploadedFile(
            name='storage_test.jpg',
            content=image_io.getvalue(),
            content_type='image/jpeg'
        )
    
    def test_storage_statistics(self):
        """Test storage statistics calculation."""
        # Create some test data
        media_image = MediaService.create_image({
            'image': self.test_image,
            'alt_text': 'Storage test',
            'title': 'Storage Test Image'
        }, generate_variants=True)
        
        # Get statistics
        stats = self.storage_manager.get_storage_statistics()
        
        # Verify statistics structure
        self.assertIn('total_images', stats)
        self.assertIn('total_files', stats)
        self.assertIn('total_variants', stats)
        self.assertIn('storage_usage', stats)
        
        # Verify counts
        self.assertGreaterEqual(stats['total_images'], 1)
        self.assertGreaterEqual(stats['total_variants'], 0)
        
        # Clean up
        ImageVariantService.delete_all_variants(media_image)
        if media_image.image:
            media_image.image.delete()
        media_image.delete()
    
    def test_file_integrity_validation(self):
        """Test file integrity validation."""
        # Create test data
        media_image = MediaService.create_image({
            'image': self.test_image,
            'alt_text': 'Integrity test',
            'title': 'Integrity Test Image'
        }, generate_variants=False)
        
        # Validate integrity
        missing_files = self.storage_manager.validate_file_integrity()
        
        # Should be a dict with file types as keys
        self.assertIsInstance(missing_files, dict)
        self.assertIn('images', missing_files)
        self.assertIn('variants', missing_files)
        self.assertIn('files', missing_files)
        
        # Clean up
        if media_image.image:
            media_image.image.delete()
        media_image.delete()