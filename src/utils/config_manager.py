"""
Configuration Manager Module
Handles loading, saving, and managing configuration files and API keys.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
from loguru import logger
import base64


class ConfigManager:
    """Manages application configuration and API keys."""

    def __init__(self, config_dir: str = "./config"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(parents=True, exist_ok=True)

        self.config_file = self.config_dir / "config.json"
        self.default_config_file = self.config_dir / "default_config.json"

        self.config: Dict[str, Any] = {}
        self.load_config()

    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file."""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                logger.info("Configuration loaded successfully")
            elif self.default_config_file.exists():
                with open(self.default_config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                self.save_config()
                logger.info("Default configuration loaded and saved")
            else:
                self.config = self._get_default_config()
                self.save_config()
                logger.warning("No configuration found, created default config")

            return self.config
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            self.config = self._get_default_config()
            return self.config

    def save_config(self) -> bool:
        """Save current configuration to file."""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            logger.info("Configuration saved successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
            return False

    def get_model_config(self, model_name: str) -> Optional[Dict[str, Any]]:
        """Get configuration for a specific model."""
        return self.config.get("models", {}).get(model_name)

    def set_model_config(self, model_name: str, config: Dict[str, Any]) -> bool:
        """Set configuration for a specific model."""
        try:
            if "models" not in self.config:
                self.config["models"] = {}
            self.config["models"][model_name] = config
            return self.save_config()
        except Exception as e:
            logger.error(f"Failed to set model config: {e}")
            return False

    def get_api_key(self, model_name: str) -> Optional[str]:
        """Get API key for a specific model."""
        model_config = self.get_model_config(model_name)
        if model_config and "api_key" in model_config:
            api_key = model_config["api_key"]
            if api_key and api_key.startswith("enc_"):
                return self._decrypt_api_key(api_key[4:])
            return api_key
        return None

    def set_api_key(self, model_name: str, api_key: str, encrypt: bool = True) -> bool:
        """Set API key for a specific model."""
        try:
            model_config = self.get_model_config(model_name)
            if not model_config:
                logger.error(f"Model {model_name} not found in configuration")
                return False

            if encrypt and api_key:
                api_key = "enc_" + self._encrypt_api_key(api_key)

            model_config["api_key"] = api_key
            return self.set_model_config(model_name, model_config)
        except Exception as e:
            logger.error(f"Failed to set API key: {e}")
            return False

    def validate_api_key(self, model_name: str) -> bool:
        """Validate if API key is configured for a model."""
        api_key = self.get_api_key(model_name)
        return api_key is not None and len(api_key) > 0

    def export_config(self, export_path: str) -> bool:
        """Export configuration to a file."""
        try:
            export_path = Path(export_path)
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            logger.info(f"Configuration exported to {export_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to export configuration: {e}")
            return False

    def import_config(self, import_path: str) -> bool:
        """Import configuration from a file."""
        try:
            import_path = Path(import_path)
            if not import_path.exists():
                logger.error(f"Import file not found: {import_path}")
                return False

            with open(import_path, 'r', encoding='utf-8') as f:
                imported_config = json.load(f)

            self.config = imported_config
            self.save_config()
            logger.info(f"Configuration imported from {import_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to import configuration: {e}")
            return False

    def reset_to_default(self) -> bool:
        """Reset configuration to default values."""
        try:
            self.config = self._get_default_config()
            self.save_config()
            logger.info("Configuration reset to default")
            return True
        except Exception as e:
            logger.error(f"Failed to reset configuration: {e}")
            return False

    def _encrypt_api_key(self, api_key: str) -> str:
        """Simple encryption for API keys (base64 encoding)."""
        return base64.b64encode(api_key.encode()).decode()

    def _decrypt_api_key(self, encrypted_key: str) -> str:
        """Simple decryption for API keys (base64 decoding)."""
        try:
            return base64.b64decode(encrypted_key.encode()).decode()
        except Exception:
            return encrypted_key

    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            "models": {
                "gpt_image_2": {
                    "name": "GPT Image 2 (DALL-E 3)",
                    "api_key": "",
                    "base_url": "https://api.openai.com/v1",
                    "timeout": 30,
                    "max_concurrent": 1,
                    "default_params": {
                        "size": "1024x1024",
                        "quality": "hd",
                        "n": 1,
                        "style": "vivid"
                    }
                },
                "gpt_4o": {
                    "name": "GPT-4o",
                    "api_key": "",
                    "base_url": "https://api.openai.com/v1",
                    "timeout": 30,
                    "max_concurrent": 1,
                    "default_params": {
                        "segmentation_precision": "high",
                        "layer_categories": 4,
                        "max_tokens": 4096
                    }
                },
                "claude_3_opus": {
                    "name": "Claude 3 Opus",
                    "api_key": "",
                    "organization_id": "",
                    "base_url": "https://api.anthropic.com",
                    "timeout": 40,
                    "max_concurrent": 1,
                    "default_params": {
                        "segmentation_precision": "medium-high",
                        "layer_categories": 5,
                        "max_tokens": 4096
                    }
                },
                "gemini_pro_vision": {
                    "name": "Gemini Pro Vision",
                    "api_key": "",
                    "base_url": "https://generativelanguage.googleapis.com",
                    "timeout": 20,
                    "max_concurrent": 5,
                    "default_params": {
                        "segmentation_precision": "medium",
                        "layer_categories": 4
                    }
                }
            },
            "cache": {
                "cache_dir": "./cache",
                "retention_days": 7,
                "auto_clear_on_exit": False
            },
            "processing": {
                "max_concurrent_requests": 3,
                "batch_mode": "parallel",
                "max_image_size_mb": 10,
                "supported_formats": ["png", "jpg", "jpeg", "webp"]
            },
            "ui": {
                "theme": "light",
                "language": "zh-CN",
                "default_export_format": "png",
                "default_export_quality": 100
            }
        }
