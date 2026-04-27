"""
Gradio UI Application
Main user interface for AI Image Layer Studio.
"""

import gradio as gr
from typing import List, Optional, Tuple, Dict, Any
from PIL import Image
import os
from loguru import logger
from ..core import ImageProcessor, BatchProcessor
from ..utils import ConfigManager, CacheManager


class GradioUI:
    """Main Gradio UI application."""

    def __init__(self):
        # Initialize managers
        self.config_manager = ConfigManager()
        self.cache_manager = CacheManager(
            cache_dir=self.config_manager.config.get("cache", {}).get("cache_dir", "./cache"),
            retention_days=self.config_manager.config.get("cache", {}).get("retention_days", 7)
        )

        # Initialize processors
        self.image_processor = ImageProcessor(self.config_manager, self.cache_manager)
        self.batch_processor = BatchProcessor(self.image_processor, max_workers=3)

        # State variables
        self.current_image: Optional[Image.Image] = None
        self.generated_images: List[Image.Image] = []
        self.current_layers: List[Dict[str, Any]] = []

        logger.info("Gradio UI initialized")

    def create_interface(self) -> gr.Blocks:
        """Create the main Gradio interface."""
        with gr.Blocks(
            title="AI Image Layer Studio",
            theme=gr.themes.Soft(),
            css=self._get_custom_css()
        ) as app:
            gr.Markdown("# 🎨 AI Image Layer Studio")
            gr.Markdown("集成 GPT Image 2 图像生成、多模型图层拆分和图像编辑的可视化工具")

            with gr.Tabs() as tabs:
                # Tab 1: Image Generation
                with gr.Tab("🖼️ 图像生成"):
                    self._create_generation_tab()

                # Tab 2: Image Editing
                with gr.Tab("✏️ 图像编辑"):
                    self._create_editing_tab()

                # Tab 3: Layer Segmentation
                with gr.Tab("🔀 图层拆分"):
                    self._create_segmentation_tab()

                # Tab 4: Batch Processing
                with gr.Tab("📦 批量处理"):
                    self._create_batch_tab()

                # Tab 5: Configuration
                with gr.Tab("⚙️ 配置管理"):
                    self._create_config_tab()

            # Footer
            gr.Markdown("---")
            gr.Markdown("💡 提示：首次使用请先在「配置管理」中设置 API Keys")

        return app

    def _create_generation_tab(self):
        """Create the image generation tab."""
        gr.Markdown("### 使用 GPT Image 2 (DALL-E 3) 生成图像")

        with gr.Row():
            with gr.Column(scale=2):
                gen_prompt = gr.Textbox(
                    label="图像描述（提示词）",
                    placeholder="例如：一张高清风景图，蓝天、白云、草原，写实风格，1080P分辨率",
                    lines=5
                )

                with gr.Row():
                    gen_size = gr.Dropdown(
                        choices=["1024x1024", "1024x1792", "1792x1024"],
                        value="1024x1024",
                        label="图像尺寸"
                    )
                    gen_quality = gr.Dropdown(
                        choices=["standard", "hd"],
                        value="hd",
                        label="图像质量"
                    )

                with gr.Row():
                    gen_style = gr.Dropdown(
                        choices=["vivid", "natural"],
                        value="vivid",
                        label="图像风格"
                    )
                    gen_n = gr.Slider(
                        minimum=1,
                        maximum=4,
                        value=1,
                        step=1,
                        label="生成数量"
                    )

                with gr.Row():
                    gen_btn = gr.Button("🎨 生成图像", variant="primary", size="lg")
                    gen_clear_btn = gr.Button("🗑️ 清空", size="lg")

                gen_status = gr.Textbox(label="状态", interactive=False)

            with gr.Column(scale=3):
                gen_output = gr.Gallery(
                    label="生成结果",
                    columns=2,
                    height=600,
                    object_fit="contain"
                )

                with gr.Row():
                    gen_export_btn = gr.Button("💾 导出图像")
                    gen_to_segment_btn = gr.Button("🔀 进入图层拆分")

        # Event handlers
        gen_btn.click(
            fn=self.generate_image,
            inputs=[gen_prompt, gen_size, gen_quality, gen_style, gen_n],
            outputs=[gen_output, gen_status]
        )

        gen_clear_btn.click(
            fn=lambda: (None, ""),
            outputs=[gen_output, gen_status]
        )

    def _create_editing_tab(self):
        """Create the image editing tab."""
        gr.Markdown("### 上传图片并使用 GPT Image 2 进行修改")

        with gr.Row():
            with gr.Column(scale=2):
                edit_upload = gr.Image(
                    label="上传图片",
                    type="pil",
                    height=400
                )

                edit_prompt = gr.Textbox(
                    label="修改要求",
                    placeholder="例如：将图片背景替换为蓝色，优化人物细节",
                    lines=4
                )

                with gr.Row():
                    edit_size = gr.Dropdown(
                        choices=["1024x1024", "1024x1792", "1792x1024"],
                        value="1024x1024",
                        label="输出尺寸"
                    )

                with gr.Row():
                    edit_btn = gr.Button("✏️ 修改图像", variant="primary", size="lg")
                    edit_clear_btn = gr.Button("🗑️ 清空", size="lg")

                edit_status = gr.Textbox(label="状态", interactive=False)

            with gr.Column(scale=3):
                with gr.Tabs():
                    with gr.Tab("修改结果"):
                        edit_output = gr.Gallery(
                            label="修改后的图像",
                            columns=2,
                            height=600
                        )

                    with gr.Tab("对比预览"):
                        with gr.Row():
                            edit_original = gr.Image(label="原图", height=500)
                            edit_modified = gr.Image(label="修改后", height=500)

                with gr.Row():
                    edit_export_btn = gr.Button("💾 导出图像")
                    edit_to_segment_btn = gr.Button("🔀 进入图层拆分")

        # Event handlers
        edit_btn.click(
            fn=self.modify_image,
            inputs=[edit_upload, edit_prompt, edit_size],
            outputs=[edit_output, edit_status]
        )

    def _create_segmentation_tab(self):
        """Create the layer segmentation tab."""
        gr.Markdown("### 图层拆分与管理")

        with gr.Row():
            with gr.Column(scale=2):
                seg_upload = gr.Image(
                    label="上传图片",
                    type="pil",
                    height=400
                )

                seg_model = gr.Dropdown(
                    choices=["gpt_4o", "claude_3_opus", "gemini_pro_vision"],
                    value="gpt_4o",
                    label="拆分模型"
                )

                with gr.Row():
                    seg_precision = gr.Dropdown(
                        choices=["low", "medium", "high"],
                        value="high",
                        label="拆分精度"
                    )
                    seg_categories = gr.Slider(
                        minimum=2,
                        maximum=8,
                        value=4,
                        step=1,
                        label="图层数量"
                    )

                seg_custom_prompt = gr.Textbox(
                    label="自定义拆分要求（可选）",
                    placeholder="例如：重新拆分背景层，拆分更细致",
                    lines=3
                )

                with gr.Row():
                    seg_btn = gr.Button("🔀 拆分图层", variant="primary", size="lg")
                    seg_resegment_btn = gr.Button("🔄 重新拆分", size="lg")

                seg_status = gr.Textbox(label="状态", interactive=False)

            with gr.Column(scale=3):
                with gr.Tabs():
                    with gr.Tab("图层预览"):
                        seg_composite = gr.Image(
                            label="合成预览",
                            height=400
                        )

                        seg_layers_gallery = gr.Gallery(
                            label="所有图层",
                            columns=3,
                            height=400
                        )

                    with gr.Tab("图层信息"):
                        seg_layer_info = gr.JSON(label="图层详细信息")

                with gr.Row():
                    seg_export_layers_btn = gr.Button("💾 导出所有图层")
                    seg_export_composite_btn = gr.Button("💾 导出合成图")

        # Event handlers
        seg_btn.click(
            fn=self.segment_layers,
            inputs=[seg_upload, seg_model, seg_precision, seg_categories, seg_custom_prompt],
            outputs=[seg_composite, seg_layers_gallery, seg_layer_info, seg_status]
        )

        seg_resegment_btn.click(
            fn=self.segment_layers,
            inputs=[seg_upload, seg_model, seg_precision, seg_categories, seg_custom_prompt],
            outputs=[seg_composite, seg_layers_gallery, seg_layer_info, seg_status]
        )

    def _create_batch_tab(self):
        """Create the batch processing tab."""
        gr.Markdown("### 批量处理多张图片")

        with gr.Tabs():
            with gr.Tab("批量生成"):
                batch_gen_prompts = gr.Textbox(
                    label="批量提示词（每行一个）",
                    placeholder="提示词1\n提示词2\n提示词3",
                    lines=10
                )

                with gr.Row():
                    batch_gen_mode = gr.Radio(
                        choices=["parallel", "serial"],
                        value="parallel",
                        label="处理模式"
                    )
                    batch_gen_size = gr.Dropdown(
                        choices=["1024x1024", "1024x1792", "1792x1024"],
                        value="1024x1024",
                        label="图像尺寸"
                    )

                batch_gen_btn = gr.Button("🎨 批量生成", variant="primary", size="lg")
                batch_gen_progress = gr.Textbox(label="进度", interactive=False)
                batch_gen_output = gr.Gallery(label="生成结果", columns=3, height=600)

            with gr.Tab("批量拆分"):
                batch_seg_upload = gr.File(
                    label="上传多张图片",
                    file_count="multiple",
                    file_types=["image"]
                )

                with gr.Row():
                    batch_seg_model = gr.Dropdown(
                        choices=["gpt_4o", "claude_3_opus", "gemini_pro_vision"],
                        value="gpt_4o",
                        label="拆分模型"
                    )
                    batch_seg_mode = gr.Radio(
                        choices=["parallel", "serial"],
                        value="parallel",
                        label="处理模式"
                    )

                batch_seg_btn = gr.Button("🔀 批量拆分", variant="primary", size="lg")
                batch_seg_progress = gr.Textbox(label="进度", interactive=False)
                batch_seg_status = gr.Textbox(label="处理结果", interactive=False)

        # Event handlers
        batch_gen_btn.click(
            fn=self.batch_generate,
            inputs=[batch_gen_prompts, batch_gen_size, batch_gen_mode],
            outputs=[batch_gen_output, batch_gen_progress]
        )

    def _create_config_tab(self):
        """Create the configuration tab."""
        gr.Markdown("### API 配置与系统设置")

        with gr.Tabs():
            with gr.Tab("API 配置"):
                gr.Markdown("#### GPT Image 2 / GPT-4o (OpenAI)")
                openai_key = gr.Textbox(
                    label="OpenAI API Key",
                    type="password",
                    placeholder="sk-..."
                )
                openai_base_url = gr.Textbox(
                    label="Base URL",
                    value="https://api.openai.com/v1"
                )
                openai_save_btn = gr.Button("💾 保存 OpenAI 配置")
                openai_test_btn = gr.Button("🔍 测试连接")

                gr.Markdown("#### Claude 3 Opus (Anthropic)")
                claude_key = gr.Textbox(
                    label="Anthropic API Key",
                    type="password",
                    placeholder="sk-ant-..."
                )
                claude_save_btn = gr.Button("💾 保存 Claude 配置")

                gr.Markdown("#### Gemini Pro Vision (Google)")
                gemini_key = gr.Textbox(
                    label="Google API Key",
                    type="password"
                )
                gemini_save_btn = gr.Button("💾 保存 Gemini 配置")

                config_status = gr.Textbox(label="状态", interactive=False)

            with gr.Tab("缓存管理"):
                cache_info = gr.Textbox(
                    label="缓存信息",
                    interactive=False,
                    lines=5
                )

                with gr.Row():
                    cache_refresh_btn = gr.Button("🔄 刷新信息")
                    cache_clear_btn = gr.Button("🗑️ 清空缓存", variant="stop")

                cache_status = gr.Textbox(label="状态", interactive=False)

            with gr.Tab("导入/导出"):
                gr.Markdown("#### 配置备份")

                export_btn = gr.Button("📤 导出配置")
                export_file = gr.File(label="导出的配置文件")

                import_file = gr.File(label="上传配置文件")
                import_btn = gr.Button("📥 导入配置")

                import_status = gr.Textbox(label="状态", interactive=False)

        # Event handlers
        openai_save_btn.click(
            fn=self.save_openai_config,
            inputs=[openai_key, openai_base_url],
            outputs=[config_status]
        )

        claude_save_btn.click(
            fn=self.save_claude_config,
            inputs=[claude_key],
            outputs=[config_status]
        )

        gemini_save_btn.click(
            fn=self.save_gemini_config,
            inputs=[gemini_key],
            outputs=[config_status]
        )

        cache_refresh_btn.click(
            fn=self.get_cache_info,
            outputs=[cache_info]
        )

        cache_clear_btn.click(
            fn=self.clear_cache,
            outputs=[cache_status]
        )

    def _get_custom_css(self) -> str:
        """Get custom CSS for the interface."""
        return """
        .gradio-container {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        .gr-button-primary {
            background: linear-gradient(90deg, #4F46E5 0%, #7C3AED 100%);
        }
        """

    # ===== Event Handler Methods =====

    def generate_image(
        self,
        prompt: str,
        size: str,
        quality: str,
        style: str,
        n: int
    ) -> Tuple[List[Image.Image], str]:
        """Generate images from prompt."""
        try:
            if not prompt:
                return [], "❌ 请输入图像描述"

            logger.info(f"Generating {n} image(s)")
            images = self.image_processor.generate_image(prompt, size, quality, int(n), style)
            self.generated_images = images

            return images, f"✅ 成功生成 {len(images)} 张图像"

        except Exception as e:
            logger.error(f"Generation failed: {e}")
            return [], f"❌ 生成失败: {str(e)}"

    def modify_image(
        self,
        image: Image.Image,
        prompt: str,
        size: str
    ) -> Tuple[List[Image.Image], str]:
        """Modify an uploaded image."""
        try:
            if image is None:
                return [], "❌ 请先上传图片"
            if not prompt:
                return [], "❌ 请输入修改要求"

            logger.info("Modifying image")
            modified_images = self.image_processor.modify_image(image, prompt, None, size, 1)

            return modified_images, f"✅ 成功修改图像"

        except Exception as e:
            logger.error(f"Modification failed: {e}")
            return [], f"❌ 修改失败: {str(e)}"

    def segment_layers(
        self,
        image: Image.Image,
        model: str,
        precision: str,
        categories: int,
        custom_prompt: Optional[str]
    ) -> Tuple[Optional[Image.Image], List[Image.Image], Dict, str]:
        """Segment image into layers."""
        try:
            if image is None:
                return None, [], {}, "❌ 请先上传图片"

            logger.info(f"Segmenting with {model}")
            layer_info = self.image_processor.segment_layers(
                image, model, precision, int(categories), custom_prompt if custom_prompt else None
            )

            # Get composite image
            composite = self.image_processor.composite_layers()

            # Get individual layer images
            layer_manager = self.image_processor.get_layer_manager()
            layer_images = [layer.image for layer in layer_manager.layers if layer.image]

            return composite, layer_images, layer_info, f"✅ 成功拆分为 {len(layer_images)} 个图层"

        except Exception as e:
            logger.error(f"Segmentation failed: {e}")
            return None, [], {}, f"❌ 拆分失败: {str(e)}"

    def batch_generate(
        self,
        prompts_text: str,
        size: str,
        mode: str
    ) -> Tuple[List[Image.Image], str]:
        """Batch generate images."""
        try:
            prompts = [p.strip() for p in prompts_text.split('\n') if p.strip()]
            if not prompts:
                return [], "❌ 请输入至少一个提示词"

            logger.info(f"Batch generating {len(prompts)} images")

            results = self.batch_processor.batch_generate(
                prompts, size, "hd", "vivid", mode
            )

            # Collect all successful images
            all_images = []
            for result in results:
                if result["status"] == "success":
                    all_images.extend(result["images"])

            success_count = self.batch_processor.get_success_count(results)
            failed_count = self.batch_processor.get_failed_count(results)

            status = f"✅ 完成: {success_count} 成功, {failed_count} 失败"
            return all_images, status

        except Exception as e:
            logger.error(f"Batch generation failed: {e}")
            return [], f"❌ 批量生成失败: {str(e)}"

    def save_openai_config(self, api_key: str, base_url: str) -> str:
        """Save OpenAI configuration."""
        try:
            if not api_key:
                return "❌ 请输入 API Key"

            # Save for both GPT Image 2 and GPT-4o
            self.config_manager.set_api_key("gpt_image_2", api_key)
            self.config_manager.set_api_key("gpt_4o", api_key)

            # Update base URL
            for model in ["gpt_image_2", "gpt_4o"]:
                config = self.config_manager.get_model_config(model)
                if config:
                    config["base_url"] = base_url
                    self.config_manager.set_model_config(model, config)

            # Reinitialize clients
            self.image_processor._init_clients()

            return "✅ OpenAI 配置已保存"

        except Exception as e:
            return f"❌ 保存失败: {str(e)}"

    def save_claude_config(self, api_key: str) -> str:
        """Save Claude configuration."""
        try:
            if not api_key:
                return "❌ 请输入 API Key"

            self.config_manager.set_api_key("claude_3_opus", api_key)
            self.image_processor._init_clients()

            return "✅ Claude 配置已保存"

        except Exception as e:
            return f"❌ 保存失败: {str(e)}"

    def save_gemini_config(self, api_key: str) -> str:
        """Save Gemini configuration."""
        try:
            if not api_key:
                return "❌ 请输入 API Key"

            self.config_manager.set_api_key("gemini_pro_vision", api_key)
            self.image_processor._init_clients()

            return "✅ Gemini 配置已保存"

        except Exception as e:
            return f"❌ 保存失败: {str(e)}"

    def get_cache_info(self) -> str:
        """Get cache information."""
        try:
            size = self.cache_manager.get_cache_size()
            files = len(self.cache_manager.list_cached_files())

            info = f"""
缓存目录: {self.cache_manager.cache_dir}
缓存大小: {size:.2f} MB
文件数量: {files}
保留天数: {self.cache_manager.retention_days}
            """
            return info.strip()

        except Exception as e:
            return f"获取缓存信息失败: {str(e)}"

    def clear_cache(self) -> str:
        """Clear all cache."""
        try:
            self.cache_manager.clear_cache()
            return "✅ 缓存已清空"
        except Exception as e:
            return f"❌ 清空失败: {str(e)}"

    def launch(self, **kwargs):
        """Launch the Gradio interface."""
        app = self.create_interface()
        app.launch(**kwargs)
