"""
Unit tests for CacheManager
"""

import pytest
import tempfile
from pathlib import Path
from PIL import Image
from src.utils.cache_manager import CacheManager


class TestCacheManager:
    """Test cases for CacheManager."""

    @pytest.fixture
    def temp_cache_dir(self):
        """Create a temporary cache directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir

    @pytest.fixture
    def cache_manager(self, temp_cache_dir):
        """Create a CacheManager instance with temp directory."""
        return CacheManager(cache_dir=temp_cache_dir, retention_days=7)

    @pytest.fixture
    def test_image(self):
        """Create a test image."""
        return Image.new('RGB', (100, 100), color='red')

    def test_init_creates_directories(self, cache_manager):
        """Test that initialization creates cache directories."""
        assert cache_manager.original_dir.exists()
        assert cache_manager.generated_dir.exists()
        assert cache_manager.layers_dir.exists()
        assert cache_manager.edited_dir.exists()

    def test_save_and_load_image(self, cache_manager, test_image):
        """Test saving and loading images."""
        # Save image
        path = cache_manager.save_image(test_image, "original", "test.png")
        assert Path(path).exists()

        # Load image
        loaded_image = cache_manager.load_image(path)
        assert loaded_image is not None
        assert loaded_image.size == test_image.size

    def test_get_cache_size(self, cache_manager, test_image):
        """Test getting cache size."""
        initial_size = cache_manager.get_cache_size()

        # Save an image
        cache_manager.save_image(test_image, "original", "test.png")

        # Size should increase
        new_size = cache_manager.get_cache_size()
        assert new_size > initial_size

    def test_clear_cache(self, cache_manager, test_image):
        """Test clearing cache."""
        # Save some images
        cache_manager.save_image(test_image, "original", "test1.png")
        cache_manager.save_image(test_image, "generated", "test2.png")

        # Clear specific category
        assert cache_manager.clear_cache("original") is True

        # Clear all
        assert cache_manager.clear_cache() is True
        assert cache_manager.get_cache_size() == 0

    def test_list_cached_files(self, cache_manager, test_image):
        """Test listing cached files."""
        # Save some images
        cache_manager.save_image(test_image, "original", "test1.png")
        cache_manager.save_image(test_image, "generated", "test2.png")

        # List all files
        all_files = cache_manager.list_cached_files()
        assert len(all_files) >= 2

        # List specific category
        original_files = cache_manager.list_cached_files("original")
        assert len(original_files) >= 1

    def test_get_file_info(self, cache_manager, test_image):
        """Test getting file information."""
        path = cache_manager.save_image(test_image, "original", "test.png")

        info = cache_manager.get_file_info(path)
        assert info is not None
        assert "path" in info
        assert "size_mb" in info
        assert "created" in info
