"""
Token estimation utility for Gemini models.

Based on empirical testing:
- Minimal context: 21 input tokens
- Moderate context: 72 input tokens  
- Extensive context: 190 input tokens
- Empty context: 6 input tokens
- Average: 0.24 tokens per character (optimal English compression)
"""

import re
from typing import Optional


class TokenEstimator:
    """Estimate token count for Gemini models."""
    
    # Average tokens per character for English text with Gemini
    TOKENS_PER_CHAR = 0.24  # Based on analysis: 379 tokens / ~1,600 chars = 0.237
    
    @staticmethod
    def estimate_tokens(text: Optional[str]) -> int:
        """
        Estimate token count for given text.
        
        Args:
            text: Input text to estimate
            
        Returns:
            Estimated token count
        """
        if not text:
            return 0
        
        # Remove extra whitespace
        clean_text = re.sub(r'\s+', ' ', text.strip())
        
        # Calculate based on character count
        estimated = max(1, int(len(clean_text) * TokenEstimator.TOKENS_PER_CHAR))
        return estimated
    
    @staticmethod
    def estimate_response_tokens(response_text: Optional[str], avg_words: int = 45) -> int:
        """
        Estimate tokens for response (output tokens).
        
        Empirical data shows:
        - Average response: 22.5 tokens
        - Average response length: ~45 words
        
        Args:
            response_text: Response text from AI
            avg_words: Average words in response (default 45)
            
        Returns:
            Estimated output tokens
        """
        if not response_text:
            return 0
        
        word_count = len(response_text.split())
        
        # Based on testing: 22.5 tokens for average response
        # Scale by actual vs expected word count
        estimated = max(1, int((word_count / avg_words) * 22.5))
        return estimated
