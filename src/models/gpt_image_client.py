"""
GPT Image 2 (DALL-E 3) API Client
Handles image generation and modification using OpenAI's DALL-E 3.
"""

import base64
from io import BytesIO
from typing import Optional, List, Dict, Any
from PIL import Image
from loguru import logger
from openai import OpenAI
from .base_client import BaseAPIClient


class GPTImage2Client(BaseAPIClient):
    """Client for GPT Image 2 (DALL-E 3) API."""

    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1", timeout: int = 30):
        super().__init__(api_key, base_url, timeout)
        self.client = OpenAI(api_key=api_key, base_url=base_url, timeout=timeout)

    def generate_image(
        self,
        prompt: str,
        size: str = "1024x1024",
        quality: str = "hd",
        n: int = 1,
        style: str = "vivid"
    ) -> List[Image.Image]:
        """
        Generate images from text prompt.

        Args:
            prompt: Text description of the image to generate
            size: Image size (1024x1024, 1024x1792, 1792x1024)
            quality: Image quality (standard, hd)
            n: Number of images to generate (1-4)
            style: Image style (vivid, natural)

        Returns:
            List of generated PIL Images
        """
        try:
            self._rate_limit()
            logger.info(f"Generating image with prompt: {prompt[:50]}...")

            response = self.client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size=size,
                quality=quality,
                n=n,
                style=style,
                response_format="b64_json"
            )

            images = []
            for image_data in response.data:
                image_bytes = base64.b64decode(image_data.b64_json)
                image = Image.open(BytesIO(image_bytes))
                images.append(image)

            logger.info(f"Successfully generated {len(images)} image(s)")
            return images

        except Exception as e:
            logger.error(f"Failed to generate image: {e}")
            raise

    def edit_image(
        self,
        image: Image.Image,
        prompt: str,
        mask: Optional[Image.Image] = None,
        size: str = "1024x1024",
        n: int = 1
    ) -> List[Image.Image]:
        """
        Edit an existing image based on a prompt.

        Args:
            image: Original image to edit
            prompt: Description of the desired changes
            mask: Optional mask indicating areas to edit (transparent areas will be edited)
            size: Output image size
            n: Number of variations to generate

        Returns:
            List of edited PIL Images
        """
        try:
            self._rate_limit()
            logger.info(f"Editing image with prompt: {prompt[:50]}...")

            # Convert image to PNG format in memory
            image_bytes = BytesIO()
            image.save(image_bytes, format='PNG')
            image_bytes.seek(0)

            # Prepare mask if provided
            mask_bytes = None
            if mask:
                mask_bytes = BytesIO()
                mask.save(mask_bytes, format='PNG')
                mask_bytes.seek(0)

            # Note: DALL-E 3 doesn't support image editing directly
            # We'll use DALL-E 2 for editing functionality
            response = self.client.images.edit(
                model="dall-e-2",
                image=image_bytes,
                mask=mask_bytes if mask_bytes else None,
                prompt=prompt,
                n=n,
                size=size,
                response_format="b64_json"
            )

            images = []
            for image_data in response.data:
                image_bytes = base64.b64decode(image_data.b64_json)
                edited_image = Image.open(BytesIO(image_bytes))
                images.append(edited_image)

            logger.info(f"Successfully edited image, generated {len(images)} variation(s)")
            return images

        except Exception as e:
            logger.error(f"Failed to edit image: {e}")
            raise

    def create_variation(
        self,
        image: Image.Image,
        n: int = 1,
        size: str = "1024x1024"
    ) -> List[Image.Image]:
        """
        Create variations of an existing image.

        Args:
            image: Original image
            n: Number of variations to generate
            size: Output image size

        Returns:
            List of variation PIL Images
        """
        try:
            self._rate_limit()
            logger.info("Creating image variations...")

            # Convert image to PNG format in memory
            image_bytes = BytesIO()
            image.save(image_bytes, format='PNG')
            image_bytes.seek(0)

            response = self.client.images.create_variation(
                model="dall-e-2",
                image=image_bytes,
                n=n,
                size=size,
                response_format="b64_json"
            )

            images = []
            for image_data in response.data:
                image_bytes = base64.b64decode(image_data.b64_json)
                variation_image = Image.open(BytesIO(image_bytes))
                images.append(variation_image)

            logger.info(f"Successfully created {len(images)} variation(s)")
            return images

        except Exception as e:
            logger.error(f"Failed to create variations: {e}")
            raise

    def validate_api_key(self) -> bool:
        """Validate the API key by making a simple request."""
        try:
            # Try to list models to validate the API key
            self.client.models.list()
            logger.info("API key validation successful")
            return True
        except Exception as e:
            logger.error(f"API key validation failed: {e}")
            return False
