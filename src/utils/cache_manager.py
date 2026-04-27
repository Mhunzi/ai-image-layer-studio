"""
Cache Manager Module
Handles image caching, temporary file management, and cache cleanup.
"""

import os
import shutil
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List
from loguru import logger
from PIL import Image


class CacheManager:
    """Manages image cache and temporary files."""

    def __init__(self, cache_dir: str = "./cache", retention_days: int = 7):
        self.cache_dir = Path(cache_dir)
        self.retention_days = retention_days

        # Create cache subdirectories
        self.original_dir = self.cache_dir / "original"
        self.generated_dir = self.cache_dir / "generated"
        self.layers_dir = self.cache_dir / "layers"
        self.edited_dir = self.cache_dir / "edited"

        self._init_cache_dirs()

    def _init_cache_dirs(self):
        """Initialize cache directories."""
        for directory in [self.original_dir, self.generated_dir, self.layers_dir, self.edited_dir]:
            directory.mkdir(parents=True, exist_ok=True)
        logger.info("Cache directories initialized")

    def save_image(self, image: Image.Image, category: str, filename: Optional[str] = None) -> str:
        """Save an image to cache."""
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                filename = f"{timestamp}.png"

            category_map = {
                "original": self.original_dir,
                "generated": self.generated_dir,
                "layers": self.layers_dir,
                "edited": self.edited_dir
            }

            save_dir = category_map.get(category, self.cache_dir)
            save_path = save_dir / filename

            image.save(save_path)
            logger.info(f"Image saved to cache: {save_path}")
            return str(save_path)
        except Exception as e:
            logger.error(f"Failed to save image to cache: {e}")
            raise

    def load_image(self, file_path: str) -> Optional[Image.Image]:
        """Load an image from cache."""
        try:
            path = Path(file_path)
            if not path.exists():
                logger.error(f"Image not found: {file_path}")
                return None

            image = Image.open(path)
            logger.info(f"Image loaded from cache: {file_path}")
            return image
        except Exception as e:
            logger.error(f"Failed to load image from cache: {e}")
            return None

    def get_cache_size(self) -> float:
        """Get total cache size in MB."""
        try:
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(self.cache_dir):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    if os.path.exists(filepath):
                        total_size += os.path.getsize(filepath)
            return total_size / (1024 * 1024)  # Convert to MB
        except Exception as e:
            logger.error(f"Failed to calculate cache size: {e}")
            return 0.0

    def clear_cache(self, category: Optional[str] = None) -> bool:
        """Clear cache files."""
        try:
            if category:
                category_map = {
                    "original": self.original_dir,
                    "generated": self.generated_dir,
                    "layers": self.layers_dir,
                    "edited": self.edited_dir
                }
                clear_dir = category_map.get(category)
                if clear_dir and clear_dir.exists():
                    shutil.rmtree(clear_dir)
                    clear_dir.mkdir(parents=True, exist_ok=True)
                    logger.info(f"Cache cleared for category: {category}")
            else:
                if self.cache_dir.exists():
                    shutil.rmtree(self.cache_dir)
                    self._init_cache_dirs()
                    logger.info("All cache cleared")
            return True
        except Exception as e:
            logger.error(f"Failed to clear cache: {e}")
            return False

    def cleanup_old_files(self) -> int:
        """Remove files older than retention period."""
        try:
            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
            removed_count = 0

            for dirpath, dirnames, filenames in os.walk(self.cache_dir):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    if os.path.exists(filepath):
                        file_mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
                        if file_mtime < cutoff_date:
                            os.remove(filepath)
                            removed_count += 1

            logger.info(f"Cleaned up {removed_count} old cache files")
            return removed_count
        except Exception as e:
            logger.error(f"Failed to cleanup old files: {e}")
            return 0

    def list_cached_files(self, category: Optional[str] = None) -> List[str]:
        """List all cached files."""
        try:
            files = []
            if category:
                category_map = {
                    "original": self.original_dir,
                    "generated": self.generated_dir,
                    "layers": self.layers_dir,
                    "edited": self.edited_dir
                }
                search_dir = category_map.get(category, self.cache_dir)
            else:
                search_dir = self.cache_dir

            for filepath in search_dir.rglob("*"):
                if filepath.is_file():
                    files.append(str(filepath))

            return files
        except Exception as e:
            logger.error(f"Failed to list cached files: {e}")
            return []

    def get_file_info(self, file_path: str) -> Optional[dict]:
        """Get information about a cached file."""
        try:
            path = Path(file_path)
            if not path.exists():
                return None

            stat = path.stat()
            return {
                "path": str(path),
                "size_mb": stat.st_size / (1024 * 1024),
                "created": datetime.fromtimestamp(stat.st_ctime).strftime("%Y-%m-%d %H:%M:%S"),
                "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            }
        except Exception as e:
            logger.error(f"Failed to get file info: {e}")
            return None
