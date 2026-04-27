"""
Unit tests for ConfigManager
"""

import pytest
import json
import tempfile
from pathlib import Path
from src.utils.config_manager import ConfigManager


class TestConfigManager:
    """Test cases for ConfigManager."""

    @pytest.fixture
    def temp_config_dir(self):
        """Create a temporary config directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir

    @pytest.fixture
    def config_manager(self, temp_config_dir):
        """Create a ConfigManager instance with temp directory."""
        return ConfigManager(config_dir=temp_config_dir)

    def test_init_creates_default_config(self, config_manager):
        """Test that initialization creates default config."""
        assert config_manager.config is not None
        assert "models" in config_manager.config
        assert "cache" in config_manager.config

    def test_save_and_load_config(self, config_manager):
        """Test saving and loading configuration."""
        config_manager.config["test_key"] = "test_value"
        assert config_manager.save_config() is True

        # Create new instance to test loading
        new_manager = ConfigManager(config_dir=config_manager.config_dir)
        assert new_manager.config.get("test_key") == "test_value"

    def test_get_model_config(self, config_manager):
        """Test getting model configuration."""
        gpt_config = config_manager.get_model_config("gpt_image_2")
        assert gpt_config is not None
        assert "name" in gpt_config
        assert "api_key" in gpt_config

    def test_set_api_key(self, config_manager):
        """Test setting API key."""
        test_key = "sk-test123"
        assert config_manager.set_api_key("gpt_image_2", test_key) is True

        retrieved_key = config_manager.get_api_key("gpt_image_2")
        assert retrieved_key == test_key

    def test_validate_api_key(self, config_manager):
        """Test API key validation."""
        # Empty key should fail
        assert config_manager.validate_api_key("gpt_image_2") is False

        # Set a key
        config_manager.set_api_key("gpt_image_2", "sk-test")
        assert config_manager.validate_api_key("gpt_image_2") is True

    def test_export_import_config(self, config_manager, temp_config_dir):
        """Test exporting and importing configuration."""
        # Set some config
        config_manager.set_api_key("gpt_image_2", "sk-test")

        # Export
        export_path = Path(temp_config_dir) / "export.json"
        assert config_manager.export_config(str(export_path)) is True
        assert export_path.exists()

        # Import to new manager
        new_manager = ConfigManager(config_dir=temp_config_dir + "_new")
        assert new_manager.import_config(str(export_path)) is True
        assert new_manager.get_api_key("gpt_image_2") == "sk-test"

    def test_reset_to_default(self, config_manager):
        """Test resetting configuration to default."""
        config_manager.config["test_key"] = "test_value"
        assert config_manager.reset_to_default() is True
        assert "test_key" not in config_manager.config
