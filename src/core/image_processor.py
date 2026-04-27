"""
Image Processor Module
Handles image generation, modification, and layer segmentation processing.
"""

from typing import List, Dict, Any, Optional
from PIL import Image
from loguru import logger
from ..utils import ConfigManager, CacheManager
from .layer_manager import Layer, LayerManager
import numpy as np

# Optional imports for API clients
try:
    from ..models import GPTImage2Client, GPT4oClient, Claude3OpusClient, GeminiProVisionClient
    MODELS_AVAILABLE = True
except ImportError:
    MODELS_AVAILABLE = False
    logger.warning("Model clients not available. Install required dependencies.")

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    logger.warning("OpenCV not available. Some features may be limited.")


class ImageProcessor:
    """Processes images for generation, modification, and segmentation."""

    def __init__(self, config_manager: ConfigManager, cache_manager: CacheManager):
        self.config_manager = config_manager
        self.cache_manager = cache_manager
        self.layer_manager = LayerManager()

        # Initialize API clients
        self._init_clients()

    def _init_clients(self):
        """Initialize API clients based on configuration."""
        self.gpt_image_client = None
        self.gpt4o_client = None
        self.claude_client = None
        self.gemini_client = None

        if not MODELS_AVAILABLE:
            logger.warning("Model clients not available. API features will be disabled.")
            return

        # GPT Image 2
        gpt_image_config = self.config_manager.get_model_config("gpt_image_2")
        if gpt_image_config and gpt_image_config.get("api_key"):
            try:
                self.gpt_image_client = GPTImage2Client(
                    api_key=self.config_manager.get_api_key("gpt_image_2"),
                    base_url=gpt_image_config.get("base_url"),
                    timeout=gpt_image_config.get("timeout", 30)
                )
                logger.info("GPT Image 2 client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize GPT Image 2 client: {e}")

        # GPT-4o
        gpt4o_config = self.config_manager.get_model_config("gpt_4o")
        if gpt4o_config and gpt4o_config.get("api_key"):
            try:
                self.gpt4o_client = GPT4oClient(
                    api_key=self.config_manager.get_api_key("gpt_4o"),
                    base_url=gpt4o_config.get("base_url"),
                    timeout=gpt4o_config.get("timeout", 30)
                )
                logger.info("GPT-4o client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize GPT-4o client: {e}")

        # Claude 3 Opus
        claude_config = self.config_manager.get_model_config("claude_3_opus")
        if claude_config and claude_config.get("api_key"):
            try:
                self.claude_client = Claude3OpusClient(
                    api_key=self.config_manager.get_api_key("claude_3_opus"),
                    base_url=claude_config.get("base_url"),
                    timeout=claude_config.get("timeout", 40),
                    organization_id=claude_config.get("organization_id")
                )
                logger.info("Claude 3 Opus client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Claude 3 Opus client: {e}")

        # Gemini Pro Vision
        gemini_config = self.config_manager.get_model_config("gemini_pro_vision")
        if gemini_config and gemini_config.get("api_key"):
            try:
                self.gemini_client = GeminiProVisionClient(
                    api_key=self.config_manager.get_api_key("gemini_pro_vision"),
                    timeout=gemini_config.get("timeout", 20)
                )
                logger.info("Gemini Pro Vision client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini Pro Vision client: {e}")

    def generate_image(
        self,
        prompt: str,
        size: str = "1024x1024",
        quality: str = "hd",
        n: int = 1,
        style: str = "vivid"
    ) -> List[Image.Image]:
        """Generate images using GPT Image 2."""
        try:
            if not self.gpt_image_client:
                raise ValueError("GPT Image 2 client not initialized. Please configure API key.")

            logger.info(f"Generating {n} image(s) with prompt: {prompt[:50]}...")
            images = self.gpt_image_client.generate_image(prompt, size, quality, n, style)

            # Cache generated images
            for i, img in enumerate(images):
                filename = f"generated_{i}_{prompt[:20].replace(' ', '_')}.png"
                self.cache_manager.save_image(img, "generated", filename)

            return images

        except Exception as e:
            logger.error(f"Failed to generate image: {e}")
            raise

    def modify_image(
        self,
        image: Image.Image,
        prompt: str,
        mask: Optional[Image.Image] = None,
        size: str = "1024x1024",
        n: int = 1
    ) -> List[Image.Image]:
        """Modify an existing image using GPT Image 2."""
        try:
            if not self.gpt_image_client:
                raise ValueError("GPT Image 2 client not initialized. Please configure API key.")

            logger.info(f"Modifying image with prompt: {prompt[:50]}...")
            modified_images = self.gpt_image_client.edit_image(image, prompt, mask, size, n)

            # Cache modified images
            for i, img in enumerate(modified_images):
                filename = f"modified_{i}_{prompt[:20].replace(' ', '_')}.png"
                self.cache_manager.save_image(img, "edited", filename)

            return modified_images

        except Exception as e:
            logger.error(f"Failed to modify image: {e}")
            raise

    def segment_layers(
        self,
        image: Image.Image,
        model: str = "gpt_4o",
        precision: str = "high",
        layer_categories: int = 4,
        custom_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Segment an image into layers using the specified model.

        Args:
            image: Input image to segment
            model: Model to use (gpt_4o, claude_3_opus, gemini_pro_vision)
            precision: Segmentation precision
            layer_categories: Number of layer categories
            custom_prompt: Optional custom prompt for re-segmentation

        Returns:
            Dictionary containing layer information
        """
        try:
            logger.info(f"Segmenting image using {model} with {precision} precision")

            # Select appropriate client
            client = None
            if model == "gpt_4o" and self.gpt4o_client:
                client = self.gpt4o_client
            elif model == "claude_3_opus" and self.claude_client:
                client = self.claude_client
            elif model == "gemini_pro_vision" and self.gemini_client:
                client = self.gemini_client
            else:
                raise ValueError(f"Model {model} not available or not configured")

            # Perform segmentation
            layer_info = client.segment_layers(image, precision, layer_categories, custom_prompt)

            # Create actual layer images using image processing
            self._create_layer_images(image, layer_info)

            return layer_info

        except Exception as e:
            logger.error(f"Failed to segment layers: {e}")
            raise

    def _create_layer_images(self, original_image: Image.Image, layer_info: Dict[str, Any]):
        """
        Create actual layer images from segmentation information.
        This is a simplified implementation - in production, you'd use more sophisticated
        segmentation algorithms or additional AI models.
        """
        try:
            self.layer_manager.clear_all_layers()
            self.layer_manager.original_image = original_image

            # Convert to numpy array for processing
            img_array = np.array(original_image.convert('RGBA'))

            for layer_data in layer_info.get("layers", []):
                # Create a layer image (simplified - just copy the original for now)
                # In production, you'd use actual segmentation masks
                layer_img = self._extract_layer_region(img_array, layer_data)

                layer = Layer(
                    name=layer_data.get("name", "Unknown Layer"),
                    image=layer_img,
                    layer_type=layer_data.get("type", "unknown"),
                    description=layer_data.get("description", ""),
                    z_index=layer_data.get("z_index", 0),
                    visible=True,
                    locked=False,
                    opacity=1.0
                )

                layer.metadata = {
                    "position": layer_data.get("position", ""),
                    "features": layer_data.get("features", ""),
                    "role": layer_data.get("role", ""),
                    "spatial_relation": layer_data.get("spatial_relation", "")
                }

                self.layer_manager.add_layer(layer)

                # Cache layer image
                filename = f"layer_{layer.name.replace(' ', '_')}.png"
                self.cache_manager.save_image(layer_img, "layers", filename)

            logger.info(f"Created {self.layer_manager.get_layer_count()} layer images")

        except Exception as e:
            logger.error(f"Failed to create layer images: {e}")
            raise

    def _extract_layer_region(self, img_array: np.ndarray, layer_data: Dict[str, Any]) -> Image.Image:
        """
        Extract a layer region from the image.
        This is a simplified implementation using basic image processing.
        """
        try:
            # For now, create a copy of the original image
            # In production, you'd use actual segmentation masks based on layer_data
            layer_type = layer_data.get("type", "unknown")

            # Create a simple mask based on layer type
            height, width = img_array.shape[:2]
            mask = np.ones((height, width), dtype=np.uint8) * 255

            # Apply different processing based on layer type
            if CV2_AVAILABLE and layer_type == "lighting":
                # For lighting, extract bright areas
                import cv2
                gray = cv2.cvtColor(img_array[:, :, :3], cv2.COLOR_RGB2GRAY)
                _, mask = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)

            # Apply mask to create layer image
            result = img_array.copy()
            result[:, :, 3] = mask  # Set alpha channel

            return Image.fromarray(result, 'RGBA')

        except Exception as e:
            logger.error(f"Failed to extract layer region: {e}")
            # Return a copy of the original as fallback
            return Image.fromarray(img_array, 'RGBA')

    def get_layer_manager(self) -> LayerManager:
        """Get the layer manager instance."""
        return self.layer_manager

    def composite_layers(self) -> Optional[Image.Image]:
        """Composite all layers into a single image."""
        return self.layer_manager.composite_all_layers()
