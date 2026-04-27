"""
Base API Client
Provides common functionality for all API clients.
"""

import time
from typing import Optional, Dict, Any
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential


class BaseAPIClient:
    """Base class for all API clients."""

    def __init__(self, api_key: str, base_url: str, timeout: int = 30, max_retries: int = 2):
        self.api_key = api_key
        self.base_url = base_url
        self.timeout = timeout
        self.max_retries = max_retries
        self.last_request_time = 0
        self.min_request_interval = 0.1  # Minimum 100ms between requests

    def _rate_limit(self):
        """Implement basic rate limiting."""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        if time_since_last_request < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last_request)
        self.last_request_time = time.time()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Any:
        """Make an API request with retry logic."""
        raise NotImplementedError("Subclasses must implement _make_request")

    def validate_api_key(self) -> bool:
        """Validate the API key."""
        raise NotImplementedError("Subclasses must implement validate_api_key")
