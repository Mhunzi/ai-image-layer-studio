"""
Batch Processor Module
Handles batch processing of multiple images.
"""

from typing import List, Dict, Any, Optional, Callable
from PIL import Image
from loguru import logger
from concurrent.futures import ThreadPoolExecutor, as_completed
import time


class BatchProcessor:
    """Handles batch processing of images."""

    def __init__(self, image_processor, max_workers: int = 3):
        self.image_processor = image_processor
        self.max_workers = max_workers
        self.results: List[Dict[str, Any]] = []

    def batch_generate(
        self,
        prompts: List[str],
        size: str = "1024x1024",
        quality: str = "hd",
        style: str = "vivid",
        mode: str = "parallel",
        progress_callback: Optional[Callable] = None
    ) -> List[Dict[str, Any]]:
        """
        Batch generate images from multiple prompts.

        Args:
            prompts: List of text prompts
            size: Image size
            quality: Image quality
            style: Image style
            mode: Processing mode (parallel or serial)
            progress_callback: Optional callback for progress updates

        Returns:
            List of results with generated images
        """
        try:
            logger.info(f"Batch generating {len(prompts)} images in {mode} mode")
            self.results = []

            if mode == "parallel":
                return self._batch_generate_parallel(prompts, size, quality, style, progress_callback)
            else:
                return self._batch_generate_serial(prompts, size, quality, style, progress_callback)

        except Exception as e:
            logger.error(f"Batch generation failed: {e}")
            raise

    def _batch_generate_parallel(
        self,
        prompts: List[str],
        size: str,
        quality: str,
        style: str,
        progress_callback: Optional[Callable]
    ) -> List[Dict[str, Any]]:
        """Generate images in parallel."""
        results = []
        total = len(prompts)

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_prompt = {
                executor.submit(
                    self.image_processor.generate_image,
                    prompt, size, quality, 1, style
                ): (i, prompt)
                for i, prompt in enumerate(prompts)
            }

            completed = 0
            for future in as_completed(future_to_prompt):
                i, prompt = future_to_prompt[future]
                try:
                    images = future.result()
                    results.append({
                        "index": i,
                        "prompt": prompt,
                        "images": images,
                        "status": "success",
                        "error": None
                    })
                    logger.info(f"Generated image {i+1}/{total}")
                except Exception as e:
                    results.append({
                        "index": i,
                        "prompt": prompt,
                        "images": [],
                        "status": "failed",
                        "error": str(e)
                    })
                    logger.error(f"Failed to generate image {i+1}/{total}: {e}")

                completed += 1
                if progress_callback:
                    progress_callback(completed, total)

        # Sort by index
        results.sort(key=lambda x: x["index"])
        return results

    def _batch_generate_serial(
        self,
        prompts: List[str],
        size: str,
        quality: str,
        style: str,
        progress_callback: Optional[Callable]
    ) -> List[Dict[str, Any]]:
        """Generate images serially."""
        results = []
        total = len(prompts)

        for i, prompt in enumerate(prompts):
            try:
                images = self.image_processor.generate_image(prompt, size, quality, 1, style)
                results.append({
                    "index": i,
                    "prompt": prompt,
                    "images": images,
                    "status": "success",
                    "error": None
                })
                logger.info(f"Generated image {i+1}/{total}")
            except Exception as e:
                results.append({
                    "index": i,
                    "prompt": prompt,
                    "images": [],
                    "status": "failed",
                    "error": str(e)
                })
                logger.error(f"Failed to generate image {i+1}/{total}: {e}")

            if progress_callback:
                progress_callback(i + 1, total)

        return results

    def batch_segment(
        self,
        images: List[Image.Image],
        model: str = "gpt_4o",
        precision: str = "high",
        layer_categories: int = 4,
        mode: str = "parallel",
        progress_callback: Optional[Callable] = None
    ) -> List[Dict[str, Any]]:
        """
        Batch segment multiple images into layers.

        Args:
            images: List of images to segment
            model: Model to use for segmentation
            precision: Segmentation precision
            layer_categories: Number of layer categories
            mode: Processing mode
            progress_callback: Optional callback for progress updates

        Returns:
            List of segmentation results
        """
        try:
            logger.info(f"Batch segmenting {len(images)} images in {mode} mode")

            if mode == "parallel":
                return self._batch_segment_parallel(
                    images, model, precision, layer_categories, progress_callback
                )
            else:
                return self._batch_segment_serial(
                    images, model, precision, layer_categories, progress_callback
                )

        except Exception as e:
            logger.error(f"Batch segmentation failed: {e}")
            raise

    def _batch_segment_parallel(
        self,
        images: List[Image.Image],
        model: str,
        precision: str,
        layer_categories: int,
        progress_callback: Optional[Callable]
    ) -> List[Dict[str, Any]]:
        """Segment images in parallel."""
        results = []
        total = len(images)

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_image = {
                executor.submit(
                    self.image_processor.segment_layers,
                    image, model, precision, layer_categories
                ): i
                for i, image in enumerate(images)
            }

            completed = 0
            for future in as_completed(future_to_image):
                i = future_to_image[future]
                try:
                    layer_info = future.result()
                    results.append({
                        "index": i,
                        "layer_info": layer_info,
                        "status": "success",
                        "error": None
                    })
                    logger.info(f"Segmented image {i+1}/{total}")
                except Exception as e:
                    results.append({
                        "index": i,
                        "layer_info": None,
                        "status": "failed",
                        "error": str(e)
                    })
                    logger.error(f"Failed to segment image {i+1}/{total}: {e}")

                completed += 1
                if progress_callback:
                    progress_callback(completed, total)

        results.sort(key=lambda x: x["index"])
        return results

    def _batch_segment_serial(
        self,
        images: List[Image.Image],
        model: str,
        precision: str,
        layer_categories: int,
        progress_callback: Optional[Callable]
    ) -> List[Dict[str, Any]]:
        """Segment images serially."""
        results = []
        total = len(images)

        for i, image in enumerate(images):
            try:
                layer_info = self.image_processor.segment_layers(
                    image, model, precision, layer_categories
                )
                results.append({
                    "index": i,
                    "layer_info": layer_info,
                    "status": "success",
                    "error": None
                })
                logger.info(f"Segmented image {i+1}/{total}")
            except Exception as e:
                results.append({
                    "index": i,
                    "layer_info": None,
                    "status": "failed",
                    "error": str(e)
                })
                logger.error(f"Failed to segment image {i+1}/{total}: {e}")

            if progress_callback:
                progress_callback(i + 1, total)

        return results

    def get_success_count(self, results: List[Dict[str, Any]]) -> int:
        """Get the number of successful operations."""
        return sum(1 for r in results if r["status"] == "success")

    def get_failed_count(self, results: List[Dict[str, Any]]) -> int:
        """Get the number of failed operations."""
        return sum(1 for r in results if r["status"] == "failed")

    def get_failed_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Get only the failed results."""
        return [r for r in results if r["status"] == "failed"]
