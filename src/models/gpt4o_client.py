"""
GPT-4o API Client for Image Layer Segmentation
Uses GPT-4o's vision capabilities to analyze and segment images into layers.
"""

import base64
from io import BytesIO
from typing import List, Dict, Any, Optional
from PIL import Image
import json
from loguru import logger
from openai import OpenAI
from .base_client import BaseAPIClient


class GPT4oClient(BaseAPIClient):
    """Client for GPT-4o vision API for layer segmentation."""

    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1", timeout: int = 30):
        super().__init__(api_key, base_url, timeout)
        self.client = OpenAI(api_key=api_key, base_url=base_url, timeout=timeout)

    def segment_layers(
        self,
        image: Image.Image,
        precision: str = "high",
        layer_categories: int = 4,
        custom_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Segment an image into layers using GPT-4o vision.

        Args:
            image: Input image to segment
            precision: Segmentation precision (low, medium, high)
            layer_categories: Number of layer categories to identify
            custom_prompt: Optional custom prompt for re-segmentation

        Returns:
            Dictionary containing layer information and descriptions
        """
        try:
            self._rate_limit()
            logger.info(f"Segmenting image into {layer_categories} layers with {precision} precision")

            # Convert image to base64
            buffered = BytesIO()
            image.save(buffered, format="PNG")
            img_base64 = base64.b64encode(buffered.getvalue()).decode()

            # Build segmentation prompt
            if custom_prompt:
                prompt = custom_prompt
            else:
                prompt = self._build_segmentation_prompt(precision, layer_categories)

            # Call GPT-4o vision API
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{img_base64}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=4096,
                temperature=0.3
            )

            # Parse response
            content = response.choices[0].message.content
            layer_info = self._parse_layer_response(content, layer_categories)

            logger.info(f"Successfully segmented image into {len(layer_info['layers'])} layers")
            return layer_info

        except Exception as e:
            logger.error(f"Failed to segment layers: {e}")
            raise

    def _build_segmentation_prompt(self, precision: str, layer_categories: int) -> str:
        """Build the segmentation prompt based on parameters."""
        precision_desc = {
            "low": "基础的",
            "medium": "中等精度的",
            "high": "高精度的、细致的"
        }

        prompt = f"""请分析这张图像，并将其分解为 {layer_categories} 个独立的图层。

要求：
1. 进行{precision_desc.get(precision, '中等精度的')}图层分析
2. 识别图像中的主要元素，包括：主体对象、背景、装饰元素、光影效果等
3. 为每个图层提供详细描述，包括：
   - 图层名称（如：主体层、背景层、装饰层、光影层等）
   - 图层内容描述
   - 图层位置和范围
   - 图层的视觉特征（颜色、纹理、透明度等）
   - 图层与其他图层的关系

请以JSON格式返回结果，格式如下：
{{
  "layers": [
    {{
      "name": "图层名称",
      "type": "图层类型（subject/background/decoration/lighting）",
      "description": "详细描述",
      "position": "位置描述",
      "features": "视觉特征",
      "z_index": 图层顺序（数字，越大越靠前）
    }}
  ],
  "overall_analysis": "整体图像分析"
}}

注意：请确保返回的是有效的JSON格式。"""

        return prompt

    def _parse_layer_response(self, content: str, expected_layers: int) -> Dict[str, Any]:
        """Parse the layer segmentation response."""
        try:
            # Try to extract JSON from the response
            # Sometimes the model wraps JSON in markdown code blocks
            if "```json" in content:
                json_start = content.find("```json") + 7
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()
            elif "```" in content:
                json_start = content.find("```") + 3
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()

            layer_info = json.loads(content)

            # Validate structure
            if "layers" not in layer_info:
                raise ValueError("Response missing 'layers' field")

            # Ensure we have the expected number of layers
            if len(layer_info["layers"]) < expected_layers:
                logger.warning(f"Expected {expected_layers} layers but got {len(layer_info['layers'])}")

            return layer_info

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            # Return a fallback structure
            return {
                "layers": [
                    {
                        "name": f"图层 {i+1}",
                        "type": "unknown",
                        "description": "图层分析失败，请重试",
                        "position": "未知",
                        "features": "未知",
                        "z_index": i
                    }
                    for i in range(expected_layers)
                ],
                "overall_analysis": "图层分析失败，请检查图像或重试",
                "error": str(e)
            }

    def validate_api_key(self) -> bool:
        """Validate the API key."""
        try:
            self.client.models.list()
            logger.info("GPT-4o API key validation successful")
            return True
        except Exception as e:
            logger.error(f"GPT-4o API key validation failed: {e}")
            return False
