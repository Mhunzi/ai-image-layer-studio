"""
Layer Manager Module
Handles layer operations, management, and manipulation.
"""

from typing import List, Dict, Any, Optional
from PIL import Image, ImageDraw
import numpy as np
from loguru import logger


class Layer:
    """Represents a single image layer."""

    def __init__(
        self,
        name: str,
        image: Optional[Image.Image] = None,
        layer_type: str = "unknown",
        description: str = "",
        z_index: int = 0,
        visible: bool = True,
        locked: bool = False,
        opacity: float = 1.0
    ):
        self.name = name
        self.image = image
        self.layer_type = layer_type
        self.description = description
        self.z_index = z_index
        self.visible = visible
        self.locked = locked
        self.opacity = opacity
        self.metadata: Dict[str, Any] = {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert layer to dictionary."""
        return {
            "name": self.name,
            "layer_type": self.layer_type,
            "description": self.description,
            "z_index": self.z_index,
            "visible": self.visible,
            "locked": self.locked,
            "opacity": self.opacity,
            "metadata": self.metadata
        }


class LayerManager:
    """Manages multiple image layers."""

    def __init__(self):
        self.layers: List[Layer] = []
        self.original_image: Optional[Image.Image] = None

    def add_layer(self, layer: Layer) -> bool:
        """Add a new layer."""
        try:
            self.layers.append(layer)
            self._sort_layers()
            logger.info(f"Added layer: {layer.name}")
            return True
        except Exception as e:
            logger.error(f"Failed to add layer: {e}")
            return False

    def remove_layer(self, layer_name: str) -> bool:
        """Remove a layer by name."""
        try:
            self.layers = [l for l in self.layers if l.name != layer_name]
            logger.info(f"Removed layer: {layer_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to remove layer: {e}")
            return False

    def get_layer(self, layer_name: str) -> Optional[Layer]:
        """Get a layer by name."""
        for layer in self.layers:
            if layer.name == layer_name:
                return layer
        return None

    def move_layer(self, layer_name: str, new_z_index: int) -> bool:
        """Move a layer to a new z-index."""
        try:
            layer = self.get_layer(layer_name)
            if layer:
                layer.z_index = new_z_index
                self._sort_layers()
                logger.info(f"Moved layer {layer_name} to z-index {new_z_index}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to move layer: {e}")
            return False

    def set_layer_visibility(self, layer_name: str, visible: bool) -> bool:
        """Set layer visibility."""
        try:
            layer = self.get_layer(layer_name)
            if layer:
                layer.visible = visible
                logger.info(f"Set layer {layer_name} visibility to {visible}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to set layer visibility: {e}")
            return False

    def set_layer_opacity(self, layer_name: str, opacity: float) -> bool:
        """Set layer opacity (0.0 to 1.0)."""
        try:
            layer = self.get_layer(layer_name)
            if layer:
                layer.opacity = max(0.0, min(1.0, opacity))
                logger.info(f"Set layer {layer_name} opacity to {layer.opacity}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to set layer opacity: {e}")
            return False

    def lock_layer(self, layer_name: str, locked: bool) -> bool:
        """Lock or unlock a layer."""
        try:
            layer = self.get_layer(layer_name)
            if layer:
                layer.locked = locked
                logger.info(f"Set layer {layer_name} locked to {locked}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to lock layer: {e}")
            return False

    def duplicate_layer(self, layer_name: str) -> Optional[Layer]:
        """Duplicate a layer."""
        try:
            layer = self.get_layer(layer_name)
            if layer:
                new_layer = Layer(
                    name=f"{layer.name}_copy",
                    image=layer.image.copy() if layer.image else None,
                    layer_type=layer.layer_type,
                    description=layer.description,
                    z_index=layer.z_index + 1,
                    visible=layer.visible,
                    locked=False,
                    opacity=layer.opacity
                )
                new_layer.metadata = layer.metadata.copy()
                self.add_layer(new_layer)
                logger.info(f"Duplicated layer: {layer_name}")
                return new_layer
            return None
        except Exception as e:
            logger.error(f"Failed to duplicate layer: {e}")
            return None

    def merge_layers(self, layer_names: List[str], new_name: str) -> Optional[Layer]:
        """Merge multiple layers into one."""
        try:
            layers_to_merge = [self.get_layer(name) for name in layer_names]
            layers_to_merge = [l for l in layers_to_merge if l is not None and l.image is not None]

            if not layers_to_merge:
                logger.error("No valid layers to merge")
                return None

            # Get the size from the first layer
            base_size = layers_to_merge[0].image.size
            merged_image = Image.new('RGBA', base_size, (0, 0, 0, 0))

            # Sort by z-index
            layers_to_merge.sort(key=lambda l: l.z_index)

            # Composite layers
            for layer in layers_to_merge:
                if layer.visible and layer.image:
                    # Apply opacity
                    layer_img = layer.image.copy()
                    if layer.opacity < 1.0:
                        alpha = layer_img.split()[3] if layer_img.mode == 'RGBA' else None
                        if alpha:
                            alpha = alpha.point(lambda p: int(p * layer.opacity))
                            layer_img.putalpha(alpha)

                    merged_image = Image.alpha_composite(merged_image, layer_img)

            # Create new merged layer
            merged_layer = Layer(
                name=new_name,
                image=merged_image,
                layer_type="merged",
                description=f"Merged from: {', '.join(layer_names)}",
                z_index=max(l.z_index for l in layers_to_merge)
            )

            logger.info(f"Merged {len(layers_to_merge)} layers into {new_name}")
            return merged_layer

        except Exception as e:
            logger.error(f"Failed to merge layers: {e}")
            return None

    def composite_all_layers(self) -> Optional[Image.Image]:
        """Composite all visible layers into a single image."""
        try:
            if not self.layers:
                logger.warning("No layers to composite")
                return None

            # Get base size from first layer or original image
            if self.original_image:
                base_size = self.original_image.size
            elif self.layers[0].image:
                base_size = self.layers[0].image.size
            else:
                logger.error("No valid image size found")
                return None

            # Create base image
            result = Image.new('RGBA', base_size, (0, 0, 0, 0))

            # Sort layers by z-index
            sorted_layers = sorted(self.layers, key=lambda l: l.z_index)

            # Composite each visible layer
            for layer in sorted_layers:
                if layer.visible and layer.image:
                    layer_img = layer.image.copy()

                    # Ensure layer is RGBA
                    if layer_img.mode != 'RGBA':
                        layer_img = layer_img.convert('RGBA')

                    # Resize if necessary
                    if layer_img.size != base_size:
                        layer_img = layer_img.resize(base_size, Image.Resampling.LANCZOS)

                    # Apply opacity
                    if layer.opacity < 1.0:
                        alpha = layer_img.split()[3]
                        alpha = alpha.point(lambda p: int(p * layer.opacity))
                        layer_img.putalpha(alpha)

                    # Composite
                    result = Image.alpha_composite(result, layer_img)

            logger.info(f"Composited {len(sorted_layers)} layers")
            return result

        except Exception as e:
            logger.error(f"Failed to composite layers: {e}")
            return None

    def _sort_layers(self):
        """Sort layers by z-index."""
        self.layers.sort(key=lambda l: l.z_index)

    def get_layer_count(self) -> int:
        """Get the number of layers."""
        return len(self.layers)

    def get_visible_layer_count(self) -> int:
        """Get the number of visible layers."""
        return sum(1 for layer in self.layers if layer.visible)

    def clear_all_layers(self):
        """Remove all layers."""
        self.layers.clear()
        logger.info("Cleared all layers")

    def get_layers_info(self) -> List[Dict[str, Any]]:
        """Get information about all layers."""
        return [layer.to_dict() for layer in self.layers]
