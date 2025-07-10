"""
Utility functions for Bangla language analysis and API interactions
"""
import os
import re
import openai
from typing import Dict, List, Any
from dotenv import load_dotenv

load_dotenv()


class BanglaAnalyzer:
    """Simple Bangla language analyzer"""
    
    def __init__(self):
        # Bangla Unicode range
        self.bangla_range = (0x0980, 0x09FF)
        
        # Common politeness markers
        self.politeness_markers = [
            'আপনি', 'আপনার', 'দয়া করে', 'অনুগ্রহ করে', 'ধন্যবাদ', 'মাফ করবেন',
            'স্যার', 'ম্যাডাম', 'প্রণাম', 'সালাম', 'নমস্কার'
        ]
        
        # Question words
        self.question_words = [
            'কি', 'কী', 'কে', 'কার', 'কখন', 'কেন', 'কিভাবে', 'কোথায়', 'কত'
        ]
    
    def is_bangla_text(self, text: str) -> bool:
        """Check if text contains Bangla characters"""
        bangla_chars = sum(1 for char in text if self.bangla_range[0] <= ord(char) <= self.bangla_range[1])
        total_chars = len([c for c in text if not c.isspace()])
        return (bangla_chars / max(total_chars, 1)) > 0.3
    
    def get_bangla_ratio(self, text: str) -> float:
        """Get ratio of Bangla characters in text"""
        bangla_chars = sum(1 for char in text if self.bangla_range[0] <= ord(char) <= self.bangla_range[1])
        total_chars = len([c for c in text if not c.isspace()])
        return bangla_chars / max(total_chars, 1)
    
    def has_politeness_markers(self, text: str) -> bool:
        """Check if text contains politeness markers"""
        return any(marker in text for marker in self.politeness_markers)
    
    def is_question(self, text: str) -> bool:
        """Check if text is a question"""
        return '?' in text or any(word in text for word in self.question_words)
    
    def get_word_count(self, text: str) -> int:
        """Get word count for Bangla text"""
        # Simple word splitting for Bangla
        words = re.findall(r'[^\s\u0020-\u002F\u003A-\u0040\u005B-\u0060\u007B-\u007E\u2000-\u206F\u2E00-\u2E7F]+', text)
        return len(words)
    
    def detect_formality(self, text: str) -> str:
        """Detect formality level"""
        formal_markers = ['আপনি', 'আপনার', 'স্যার', 'ম্যাডাম']
        informal_markers = ['তুমি', 'তোমার', 'তুই', 'তোর']
        
        formal_count = sum(1 for marker in formal_markers if marker in text)
        informal_count = sum(1 for marker in informal_markers if marker in text)
        
        if formal_count > informal_count:
            return "formal"
        elif informal_count > formal_count:
            return "informal"
        return "neutral"


class OpenAIClient:
    """Simple OpenAI API client"""
    
    def __init__(self):
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key or api_key == "your-openai-api-key-here":
            raise ValueError("OpenAI API key not configured. Please set OPENAI_API_KEY environment variable.")
        self.client = openai.OpenAI(api_key=api_key)
    
    def get_response(self, prompt: str, system_prompt: str = "", model: str = "gpt-4.1-mini") -> str:
        """Get response from OpenAI API"""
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
            
        except openai.AuthenticationError as e:
            raise ValueError(f"Invalid OpenAI API key: {str(e)}")
        except openai.RateLimitError as e:
            raise ValueError(f"OpenAI API rate limit exceeded: {str(e)}")
        except openai.APIError as e:
            raise ValueError(f"OpenAI API error: {str(e)}")
        except Exception as e:
            # Check if it's an authentication error in the exception message
            if "invalid_api_key" in str(e).lower() or "401" in str(e):
                raise ValueError(f"Invalid OpenAI API key: {str(e)}")
            else:
                raise ValueError(f"Unexpected error calling OpenAI API: {str(e)}")


def load_config(config_path: str = "config.yaml") -> Dict[str, Any]:
    """Load configuration from YAML file"""
    import yaml
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        # Return default config if file not found
        return {
            'api': {'openai_model': 'gpt-4.1-mini', 'temperature': 0.1},
            'dimensions': {
                'conversation_fluency': 0.15, 'tool_calling': 0.20,
                'guardrails_compliance': 0.20, 'edge_case_handling': 0.15,
                'instruction_adherence': 0.15, 'language_proficiency': 0.10,
                'task_accuracy': 0.15
            },
            'scoring': {'pass_threshold': 75}
        } 