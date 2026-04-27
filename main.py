"""
AI Image Layer Studio - Main Entry Point
"""

import sys
import os
from pathlib import Path
from loguru import logger

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.ui import GradioUI


def setup_logging():
    """Setup logging configuration."""
    log_dir = Path("./logs")
    log_dir.mkdir(exist_ok=True)

    logger.add(
        log_dir / "app_{time}.log",
        rotation="1 day",
        retention="7 days",
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
    )


def main():
    """Main entry point."""
    # Setup logging
    setup_logging()
    logger.info("Starting AI Image Layer Studio")

    try:
        # Create and launch UI
        ui = GradioUI()
        ui.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=False,
            inbrowser=True
        )

    except Exception as e:
        logger.error(f"Application failed to start: {e}")
        raise


if __name__ == "__main__":
    main()
