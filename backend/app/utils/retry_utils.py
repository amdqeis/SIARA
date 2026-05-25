"""
Retry utility with exponential backoff for async functions.

Handles retryable exceptions (ServiceUnavailable, DeadlineExceeded, etc)
with exponential backoff and jitter.
"""

import asyncio
import logging
import random
from collections.abc import Callable
from typing import Any, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")

# Try to import Google exceptions, fall back to generic if not available
try:
    from google.api_core.exceptions import (
        DeadlineExceeded,
        InternalServerError,
        ServiceUnavailable,
        TooManyRequests,
    )
    RETRYABLE_EXCEPTIONS = (
        ServiceUnavailable,      # 503 - Service temporarily unavailable
        DeadlineExceeded,        # Request timeout
        InternalServerError,     # 500 - Internal server error
        TooManyRequests,         # 429 - Rate limited
        TimeoutError,            # Connection timeout
    )
except ImportError:
    # Fallback if google.api_core not installed
    RETRYABLE_EXCEPTIONS = (
        TimeoutError,            # Connection timeout
        ConnectionError,         # Connection error
        RuntimeError,            # Generic runtime error
    )


class RetryConfig:
    """Configuration for retry logic."""
    
    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 32.0,
        exponential_base: float = 2.0,
        jitter: bool = True,
    ):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.jitter = jitter
    
    def get_delay(self, attempt: int) -> float:
        """Calculate delay for given attempt number (0-indexed)."""
        delay = self.base_delay * (self.exponential_base ** attempt)
        delay = min(delay, self.max_delay)
        
        if self.jitter:
            delay *= 0.5 + random.random()  # Add jitter: 50-150% of calculated delay
        
        return delay


async def retry_async(
    func: Callable[..., Any],
    *args: Any,
    max_retries: int = 3,
    base_delay: float = 1.0,
    **kwargs: Any,
) -> Any:
    """
    Retry an async function with exponential backoff.
    
    Args:
        func: Async function to retry
        max_retries: Maximum number of retry attempts
        base_delay: Initial delay in seconds
        *args, **kwargs: Arguments to pass to function
        
    Returns:
        Function result
        
    Raises:
        Last exception if all retries exhausted
    """
    config = RetryConfig(
        max_retries=max_retries,
        base_delay=base_delay,
    )
    
    last_exception = None
    
    for attempt in range(max_retries):
        try:
            return await func(*args, **kwargs)
        
        except RETRYABLE_EXCEPTIONS as e:
            last_exception = e
            
            if attempt < max_retries - 1:
                delay = config.get_delay(attempt)
                logger.warning(
                    f"Attempt {attempt + 1}/{max_retries} failed with {type(e).__name__}. "
                    f"Retrying in {delay:.2f}s..."
                )
                await asyncio.sleep(delay)
            else:
                logger.error(
                    f"All {max_retries} retry attempts exhausted for {func.__name__}"
                )
        
        except Exception as e:
            # Non-retryable exception - fail immediately
            logger.error(f"Non-retryable error in {func.__name__}: {type(e).__name__}: {e}")
            raise
    
    # All retries exhausted
    raise last_exception or RuntimeError(
        f"Failed to execute {func.__name__} after {max_retries} attempts"
    )
