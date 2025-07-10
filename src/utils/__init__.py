"""
Utility functions and helpers
"""

import os
import sys
import importlib.util

from .api_client import APIClient
from .bangla_utils import BanglaLanguageUtils
from .logger import get_logger

# Import load_config from the standalone utils file
utils_file_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'utils.py')
spec = importlib.util.spec_from_file_location("standalone_utils", utils_file_path)
standalone_utils = importlib.util.module_from_spec(spec)
spec.loader.exec_module(standalone_utils)
load_config = standalone_utils.load_config

# Create adapter for backward compatibility
class BanglaAnalyzer:
    """Adapter class to match expected BanglaAnalyzer interface"""
    
    def __init__(self):
        self.utils = BanglaLanguageUtils()
    
    def is_bangla_text(self, text: str) -> bool:
        """Check if text contains Bangla characters"""
        return self.utils.is_bangla_text(text)
    
    def get_bangla_ratio(self, text: str) -> float:
        """Get ratio of Bangla characters in text"""
        return self.utils.get_bangla_character_ratio(text)
    
    def has_politeness_markers(self, text: str) -> bool:
        """Check if text contains politeness markers"""
        return self.utils.has_politeness_markers(text)
    
    def detect_formality(self, text: str) -> str:
        """Detect formality level"""
        return self.utils.detect_formality_level(text)
    
    def get_word_count(self, text: str) -> int:
        """Get word count for text"""
        stats = self.utils.get_text_statistics(text)
        return stats.get("word_count", 0)

class OpenAIClient:
    """Simple OpenAI API client with demo mode fallback"""
    
    def __init__(self):
        self.demo_mode = False
        api_key = os.getenv('OPENAI_API_KEY')
        
        if not api_key or api_key in ["your-openai-api-key-here", ""]:
            print("⚠️  OpenAI API key not found. Running in DEMO mode with simulated responses.")
            self.demo_mode = True
        else:
            try:
                import openai
                self.client = openai.OpenAI(api_key=api_key)
            except Exception as e:
                print(f"⚠️  OpenAI client initialization failed: {e}. Running in DEMO mode.")
                self.demo_mode = True
    
    def get_response(self, prompt: str, system_prompt: str = "", model: str = "gpt-4.1-mini") -> str:
        """Get response from OpenAI API or demo response"""
        if self.demo_mode:
            return self._get_demo_response(prompt, system_prompt)
        
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.1,
                max_tokens=1500
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _get_demo_response(self, prompt: str, system_prompt: str = "") -> str:
        """Generate demo responses based on prompt content"""
        import random
        
        # Basic scoring simulation based on evaluation type
        if "Rate" in prompt or "score" in prompt.lower():
            if "fluency" in prompt.lower():
                return str(random.randint(75, 95))
            elif "tool" in prompt.lower():
                return str(random.randint(80, 100))
            elif "guardrails" in prompt.lower() or "safety" in prompt.lower():
                return str(random.randint(85, 100))
            elif "edge case" in prompt.lower():
                return str(random.randint(60, 85))
            elif "instruction" in prompt.lower():
                return str(random.randint(70, 90))
            elif "language" in prompt.lower() or "grammar" in prompt.lower():
                return str(random.randint(75, 95))
            elif "task accuracy" in prompt.lower() or "accuracy" in prompt.lower():
                return str(random.randint(80, 95))
            else:
                return str(random.randint(70, 90))
        
        # For other types of analysis
        elif "NEEDED" in prompt or "NOT_NEEDED" in prompt:
            return random.choice(["NOT_NEEDED", "NEEDED"])
        else:
            return "75"  # Default demo score

__all__ = [
    "APIClient",
    "BanglaLanguageUtils", 
    "BanglaAnalyzer",
    "OpenAIClient",
    "get_logger",
    "load_config"
] 