"""
Claude 3 Opus API Client for Image Layer Segmentation
Uses Claude 3 Opus's vision capabilities for layer segmentation.
"""

import base64
from io import BytesIO
from typing import List, Dict, Any, Optional
from PIL import Image
import json
from loguru import logger
from anthropic import Anthropic
from .base_client import BaseAPIClient


class Claude3OpusClient(BaseAPIClient):
    """Client for Claude 3 Opus vision API for layer segmentation."""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.anthropic.com",
        timeout: int = 40,
        organization_id: Optional[str] = None
    ):
        super().__init__(api_key, base_url, timeout)
        self.client = Anthropic(api_key=api_key, timeout=timeout)
        self.organization_id = organization_id

    def segment_layers(
        self,
        image: Image.Image,
        precision: str = "medium-high",
        layer_categories: int = 5,
        custom_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Segment an image into layers using Claude 3 Opus vision.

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
            logger.info(f"Segmenting image with Claude 3 Opus into {layer_categories} layers")

            # Convert image to base64
            buffered = BytesIO()
            image.save(buffered, format="PNG")
            img_base64 = base64.b64encode(buffered.getvalue()).decode()

            # Determine media type
            media_type = "image/png"

            # Build prompt
            if custom_prompt:
                prompt = custom_prompt
            else:
                prompt = self._build_segmentation_prompt(precision, layer_categories)

            # Call Claude API
            response = self.client.messages.create(
                model="claude-3-opus-20240229",
                max_tokens=4096,
                temperature=0.3,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": media_type,
                                    "data": img_base64
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ]
            )

            # Parse response
            content = response.content[0].text
            layer_info = self._parse_layer_response(content, layer_categories)

            logger.info(f"Successfully segmented image into {len(layer_info['layers'])} layers")
            return layer_info

        except Exception as e:
            logger.error(f"Failed to segment layers with Claude: {e}")
            raise

    def _build_segmentation_prompt(self, precision: str, layer_categories: int) -> str:
        """Build the segmentation prompt."""
        prompt = f"""请仔细分析这张图像，并将其分解为 {layer_categories} 个独立的图层。

分析要求：
1. 精度级别：{precision}
2. 识别图像中的所有主要元素
3. 将元素按照视觉层次分组为不同的图层
4. 常见图层类型包括：主体层、背景层、前景装饰层、中景元素层、光影效果层

对于每个图层，请提供：
- 图层名称（简洁明确）
- 图层类型（subject/background/foreground/midground/lighting/decoration）
- 详细内容描述
- 位置和范围
- 视觉特征（颜色、纹理、透明度、边缘特征等）
- 在整体构图中的作用
- 与其他图层的空间关系
- z-index（图层顺序，数字越大越靠前）

请以JSON格式返回结果：
{{
  "layers": [
    {{
      "name": "图层名称",
      "type": "图层类型",
      "description": "详细描述",
      "position": "位置描述",
      "features": "视觉特征",
      "role": "在构图中的作用",
      "spatial_relation": "与其他图层的关系",
      "z_index": 数字
    }}
  ],
  "overall_analysis": "整体图像分析和图层关系说明",
  "composition_notes": "构图特点和建议"
}}

请确保返回有效的JSON格式。"""

        return prompt

    def _parse_layer_response(self, content: str, expected_layers: int) -> Dict[str, Any]:
        """Parse the layer segmentation response."""
        try:
            # Extract JSON from response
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
                        "role": "未知",
                        "spatial_relation": "未知",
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
            # Make a simple request to validate
            response = self.client.messages.create(
                model="claude-3-opus-20240229",
                max_tokens=10,
                messages=[{"role": "user", "content": "Hi"}]
            )
            logger.info("Claude 3 Opus API key validation successful")
            return True
        except Exception as e:
            logger.error(f"Claude 3 Opus API key validation failed: {e}")
            return False
