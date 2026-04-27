"""
Simple test script to verify core functionality without external dependencies.
"""

import sys
import os
from pathlib import Path

# Set UTF-8 encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")

    try:
        from src.utils import ConfigManager, CacheManager
        print("✓ Utils modules imported successfully")
    except Exception as e:
        print(f"✗ Failed to import utils: {e}")
        return False

    try:
        from src.models import BaseAPIClient
        print("✓ Models base imported successfully")

        # Try to import API clients (optional)
        try:
            from src.models import GPTImage2Client, GPT4oClient, Claude3OpusClient, GeminiProVisionClient
            print("✓ All API clients imported successfully")
        except ImportError as e:
            print(f"⚠ API clients not available (missing dependencies): {e}")
            print("  This is OK - API features will be disabled without dependencies")
    except Exception as e:
        print(f"✗ Failed to import models: {e}")
        return False

    try:
        from src.core import Layer, LayerManager, ImageProcessor, BatchProcessor
        print("✓ Core modules imported successfully")
    except Exception as e:
        print(f"✗ Failed to import core: {e}")
        return False

    try:
        from src.ui import GradioUI
        print("✓ UI modules imported successfully")
    except ImportError as e:
        print(f"⚠ UI module not available (missing gradio): {e}")
        print("  This is OK - UI requires gradio to be installed")
        # Don't fail the test for missing gradio
    except Exception as e:
        print(f"✗ Failed to import UI: {e}")
        return False

    return True


def test_config_manager():
    """Test ConfigManager functionality."""
    print("\nTesting ConfigManager...")

    try:
        from src.utils import ConfigManager
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            config_manager = ConfigManager(config_dir=tmpdir)

            # Test basic operations
            assert config_manager.config is not None, "Config should not be None"
            assert "models" in config_manager.config, "Config should have 'models' key"

            # Test API key operations
            config_manager.set_api_key("gpt_image_2", "test_key")
            api_key = config_manager.get_api_key("gpt_image_2")
            assert api_key == "test_key", "API key should match"

            print("✓ ConfigManager tests passed")
            return True

    except Exception as e:
        print(f"✗ ConfigManager tests failed: {e}")
        return False


def test_cache_manager():
    """Test CacheManager functionality."""
    print("\nTesting CacheManager...")

    try:
        from src.utils import CacheManager
        from PIL import Image
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            cache_manager = CacheManager(cache_dir=tmpdir)

            # Test directory creation
            assert cache_manager.original_dir.exists(), "Original dir should exist"
            assert cache_manager.generated_dir.exists(), "Generated dir should exist"

            # Test image operations
            test_image = Image.new('RGB', (100, 100), color='red')
            path = cache_manager.save_image(test_image, "original", "test.png")
            assert Path(path).exists(), "Saved image should exist"

            loaded_image = cache_manager.load_image(path)
            assert loaded_image is not None, "Loaded image should not be None"

            # Close the image to release file handle
            loaded_image.close()
            test_image.close()

            print("✓ CacheManager tests passed")
            return True

    except Exception as e:
        print(f"✗ CacheManager tests failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_layer_manager():
    """Test LayerManager functionality."""
    print("\nTesting LayerManager...")

    try:
        from src.core import Layer, LayerManager
        from PIL import Image

        layer_manager = LayerManager()

        # Create test layer
        test_image = Image.new('RGBA', (100, 100), color=(255, 0, 0, 255))
        layer = Layer(
            name="Test Layer",
            image=test_image,
            layer_type="subject",
            z_index=1
        )

        # Test operations
        assert layer_manager.add_layer(layer), "Should add layer successfully"
        assert layer_manager.get_layer_count() == 1, "Should have 1 layer"

        retrieved = layer_manager.get_layer("Test Layer")
        assert retrieved is not None, "Should retrieve layer"
        assert retrieved.name == "Test Layer", "Layer name should match"

        assert layer_manager.set_layer_visibility("Test Layer", False), "Should set visibility"
        assert not retrieved.visible, "Layer should be invisible"

        # Close image
        test_image.close()

        print("✓ LayerManager tests passed")
        return True

    except Exception as e:
        print(f"✗ LayerManager tests failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("AI Image Layer Studio - Core Functionality Tests")
    print("=" * 60)

    results = []

    # Run tests
    results.append(("Import Test", test_imports()))
    results.append(("ConfigManager Test", test_config_manager()))
    results.append(("CacheManager Test", test_cache_manager()))
    results.append(("LayerManager Test", test_layer_manager()))

    # Print summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{name}: {status}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
