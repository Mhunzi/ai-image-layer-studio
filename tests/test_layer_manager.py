"""
Unit tests for LayerManager
"""

import pytest
from PIL import Image
from src.core.layer_manager import Layer, LayerManager


class TestLayer:
    """Test cases for Layer class."""

    def test_layer_creation(self):
        """Test creating a layer."""
        layer = Layer(
            name="Test Layer",
            layer_type="subject",
            description="A test layer",
            z_index=1
        )

        assert layer.name == "Test Layer"
        assert layer.layer_type == "subject"
        assert layer.visible is True
        assert layer.locked is False
        assert layer.opacity == 1.0

    def test_layer_to_dict(self):
        """Test converting layer to dictionary."""
        layer = Layer(name="Test", layer_type="background")
        layer_dict = layer.to_dict()

        assert isinstance(layer_dict, dict)
        assert layer_dict["name"] == "Test"
        assert layer_dict["layer_type"] == "background"


class TestLayerManager:
    """Test cases for LayerManager class."""

    @pytest.fixture
    def layer_manager(self):
        """Create a LayerManager instance."""
        return LayerManager()

    @pytest.fixture
    def test_image(self):
        """Create a test image."""
        return Image.new('RGBA', (100, 100), color=(255, 0, 0, 255))

    @pytest.fixture
    def test_layer(self, test_image):
        """Create a test layer."""
        return Layer(
            name="Test Layer",
            image=test_image,
            layer_type="subject",
            z_index=1
        )

    def test_add_layer(self, layer_manager, test_layer):
        """Test adding a layer."""
        assert layer_manager.add_layer(test_layer) is True
        assert layer_manager.get_layer_count() == 1

    def test_remove_layer(self, layer_manager, test_layer):
        """Test removing a layer."""
        layer_manager.add_layer(test_layer)
        assert layer_manager.remove_layer("Test Layer") is True
        assert layer_manager.get_layer_count() == 0

    def test_get_layer(self, layer_manager, test_layer):
        """Test getting a layer by name."""
        layer_manager.add_layer(test_layer)
        retrieved = layer_manager.get_layer("Test Layer")

        assert retrieved is not None
        assert retrieved.name == "Test Layer"

    def test_move_layer(self, layer_manager, test_layer):
        """Test moving a layer."""
        layer_manager.add_layer(test_layer)
        assert layer_manager.move_layer("Test Layer", 5) is True

        layer = layer_manager.get_layer("Test Layer")
        assert layer.z_index == 5

    def test_set_layer_visibility(self, layer_manager, test_layer):
        """Test setting layer visibility."""
        layer_manager.add_layer(test_layer)
        assert layer_manager.set_layer_visibility("Test Layer", False) is True

        layer = layer_manager.get_layer("Test Layer")
        assert layer.visible is False

    def test_set_layer_opacity(self, layer_manager, test_layer):
        """Test setting layer opacity."""
        layer_manager.add_layer(test_layer)
        assert layer_manager.set_layer_opacity("Test Layer", 0.5) is True

        layer = layer_manager.get_layer("Test Layer")
        assert layer.opacity == 0.5

    def test_lock_layer(self, layer_manager, test_layer):
        """Test locking a layer."""
        layer_manager.add_layer(test_layer)
        assert layer_manager.lock_layer("Test Layer", True) is True

        layer = layer_manager.get_layer("Test Layer")
        assert layer.locked is True

    def test_duplicate_layer(self, layer_manager, test_layer):
        """Test duplicating a layer."""
        layer_manager.add_layer(test_layer)
        duplicated = layer_manager.duplicate_layer("Test Layer")

        assert duplicated is not None
        assert duplicated.name == "Test Layer_copy"
        assert layer_manager.get_layer_count() == 2

    def test_composite_all_layers(self, layer_manager, test_image):
        """Test compositing all layers."""
        # Add multiple layers
        layer1 = Layer("Layer 1", test_image, z_index=0)
        layer2 = Layer("Layer 2", test_image, z_index=1)

        layer_manager.add_layer(layer1)
        layer_manager.add_layer(layer2)

        composite = layer_manager.composite_all_layers()
        assert composite is not None
        assert composite.size == test_image.size

    def test_clear_all_layers(self, layer_manager, test_layer):
        """Test clearing all layers."""
        layer_manager.add_layer(test_layer)
        layer_manager.clear_all_layers()

        assert layer_manager.get_layer_count() == 0

    def test_get_layers_info(self, layer_manager, test_layer):
        """Test getting layers information."""
        layer_manager.add_layer(test_layer)
        info = layer_manager.get_layers_info()

        assert isinstance(info, list)
        assert len(info) == 1
        assert info[0]["name"] == "Test Layer"
