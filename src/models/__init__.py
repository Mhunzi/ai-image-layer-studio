"""
Model API clients initialization
"""

from .base_client import BaseAPIClient

# Optional imports - only available if dependencies are installed
try:
    from .gpt_image_client import GPTImage2Client
    from .gpt4o_client import GPT4oClient
    from .claude_client import Claude3OpusClient
    from .gemini_client import GeminiProVisionClient

    __all__ = [
        'BaseAPIClient',
        'GPTImage2Client',
        'GPT4oClient',
        'Claude3OpusClient',
        'GeminiProVisionClient'
    ]
except ImportError:
    # API clients not available without dependencies
    __all__ = ['BaseAPIClient']
