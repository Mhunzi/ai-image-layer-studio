"""
Gemini Pro Vision API Client for Image Layer Segmentation
Uses Google's Gemini Pro Vision for fast layer segmentation.
"""

import base64
from io import BytesIO
from typing import List, Dict, Any, Optional
from PIL import Image
import json
from loguru import logger
import google.generativeai as genai
from .base_client import BaseAPIClient


class GeminiProVisionClient(BaseAPIClient):
    """Client for Gemini Pro Vision API for layer segmentation."""

    def __init__(self, api_key: str, timeout: int = 20):
        super().__init__(api_key, "", timeout)
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro-vision')

    def segment_layers(
        self,
        image: Image.Image,
        precision: str = "medium",
        layer_categories: int = 4,
        custom_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Segment an image into layers using Gemini Pro Vision.

        Args:
            image: Input image to segment
            precision: Segmentation precision
            layer_categories: Number of layer categories
            custom_prompt: Optional custom prompt

        Returns:
            Dictionary containing layer information
        """
        try:
            self._rate_limit()
            logger.info(f"Segmenting image with Gemini Pro Vision into {layer_categories} layers")

            # Build prompt
            if custom_prompt:
                prompt = custom_prompt
            else:
                prompt = self._build_segmentation_prompt(precision, layer_categories)

            # Generate content
            response = self.model.generate_content([prompt, image])

            # Parse response
            content = response.text
            layer_info = self._parse_layer_response(content, layer_categories)

            logger.info(f"Successfully segmented image into {len(layer_info['layers'])} layers")
            return layer_info

        except Exception as e:
            logger.error(f"Failed to segment layers with Gemini: {e}")
            raise

    def _build_segmentation_prompt(self, precision: str, layer_categories: int) -> str:
        """Build the segmentation prompt."""
        prompt = f"""请分析这张图像并将其分解为 {layer_categories} 个图层。

要求：
1. 精度：{precision}
2. 识别主要视觉元素
3. 按照图层类型分类：主体(subject)、背景(background)、装饰(decoration)、光影(lighting)

为每个图层提供：
- name: 图层名称
- type: 图层类型
- description: 内容描述
- position: 位置
- features: 视觉特征
- z_index: 层级顺序（数字）

请以JSON格式返回：
{{
  "layers": [
    {{
      "name": "图层名称",
      "type": "类型",
      "description": "描述",
      "position": "位置",
      "features": "特征",
      "z_index": 数字
    }}
  ],
  "overall_analysis": "整体分析"
}}

确保返回有效的JSON。"""

        return prompt

    def _parse_layer_response(self, content: str, expected_layers: int) -> Dict[str, Any]:
        """Parse the layer segmentation response."""
        try:
            # Extract JSON
            if "```json" in content:
                json_start = content.find("```json") + 7
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()
            elif "```" in content:
                json_start = content.find("```") + 3
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()

            layer_info = json.loads(content)

            if "layers" not in layer_info:
                raise ValueError("Response missing 'layers' field")

            return layer_info

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            return {
                "layers": [
                    {
                        "name": f"图层 {i+1}",
                        "type": "unknown",
                        "description": "图层分析失败",
                        "position": "未知",
                        "features": "未知",
                        "z_index": i
                    }
                    for i in range(expected_layers)
                ],
                "overall_analysis": "图层分析失败",
                "error": str(e)
            }

    def validate_api_key(self) -> bool:
        """Validate the API key."""
        try:
            # Try to list models
            models = genai.list_models()
            logger.info("Gemini Pro Vision API key validation successful")
            return True
        except Exception as e:
            logger.error(f"Gemini Pro Vision API key validation failed: {e}")
            return False
