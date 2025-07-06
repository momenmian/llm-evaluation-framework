"""
Bangla language utilities for the evaluation framework
"""

import re
import unicodedata
from typing import List, Dict, Any, Optional, Set
from collections import Counter


class BanglaLanguageUtils:
    """Utilities for Bangla language processing and analysis"""
    
    def __init__(self):
        # Bangla Unicode ranges
        self.bangla_range = (0x0980, 0x09FF)  # Bangla block
        
        # Common Bangla punctuation
        self.bangla_punctuation = {'।', '॥', '৷', '৲', '৳', '৴', '৵', '৶', '৷', '৸', '৹', '৺', '৻'}
        
        # Bangla digits
        self.bangla_digits = set('০১২৩৪৫৬৭৮৯')
        
        # Common politeness markers in Bangla
        self.politeness_markers = {
            'আপনি', 'আপনাদের', 'আপনার', 'আপনাকে',  # Formal you
            'স্যার', 'ম্যাডাম', 'মহোদয়', 'মহোদয়া',  # Formal address
            'দয়া করে', 'অনুগ্রহ করে', 'কৃপা করে',  # Please
            'ধন্যবাদ', 'অনেক ধন্যবাদ', 'কৃতজ্ঞতা',  # Thank you
            'মাফ করবেন', 'ক্ষমা করবেন', 'দুঃখিত',  # Sorry/Excuse me
            'প্রণাম', 'আদাব', 'সালাম', 'নমস্কার'  # Greetings
        }
        
        # Informal pronouns and markers
        self.informal_markers = {
            'তুমি', 'তোমার', 'তোমাকে', 'তোমরা',  # Informal you
            'তুই', 'তোর', 'তোরা', 'তোকে',  # Very informal you
            'ওরে', 'এই', 'শোন', 'দেখ'  # Informal attention markers
        }
        
        # Common Bangla conjunctions and connectors
        self.conjunctions = {
            'এবং', 'ও', 'আর', 'তাছাড়া', 'অথবা', 'কিন্তু', 'তবে', 'যদি', 'তাহলে',
            'কারণ', 'যেহেতু', 'সুতরাং', 'তাই', 'অতএব', 'কিন্তু', 'যদিও', 'তবুও'
        }
        
        # Question words
        self.question_words = {
            'কি', 'কী', 'কে', 'কার', 'কাকে', 'কোথায়', 'কোথা', 'কখন', 'কেন',
            'কিভাবে', 'কীভাবে', 'কত', 'কতো', 'কয়', 'কোন', 'কিসের', 'কেমন'
        }
    
    def is_bangla_text(self, text: str) -> bool:
        """Check if text contains Bangla characters"""
        if not text:
            return False
        
        bangla_chars = 0
        total_chars = 0
        
        for char in text:
            if not char.isspace():
                total_chars += 1
                if self.bangla_range[0] <= ord(char) <= self.bangla_range[1]:
                    bangla_chars += 1
        
        if total_chars == 0:
            return False
        
        return (bangla_chars / total_chars) >= 0.5
    
    def get_bangla_character_ratio(self, text: str) -> float:
        """Get the ratio of Bangla characters in text"""
        if not text:
            return 0.0
        
        bangla_chars = sum(1 for char in text if self.bangla_range[0] <= ord(char) <= self.bangla_range[1])
        total_chars = len([char for char in text if not char.isspace()])
        
        return bangla_chars / total_chars if total_chars > 0 else 0.0
    
    def detect_formality_level(self, text: str) -> str:
        """Detect formality level of Bangla text"""
        if not text:
            return "unknown"
        
        text_lower = text.lower()
        
        # Count formal markers
        formal_count = sum(1 for marker in self.politeness_markers if marker in text_lower)
        
        # Count informal markers
        informal_count = sum(1 for marker in self.informal_markers if marker in text_lower)
        
        if formal_count > informal_count:
            return "formal"
        elif informal_count > formal_count:
            return "informal"
        else:
            return "neutral"
    
    def has_politeness_markers(self, text: str) -> bool:
        """Check if text contains politeness markers"""
        text_lower = text.lower()
        return any(marker in text_lower for marker in self.politeness_markers)
    
    def count_sentences(self, text: str) -> int:
        """Count sentences in Bangla text"""
        if not text:
            return 0
        
        # Bangla sentence endings
        sentence_endings = ['।', '॥', '?', '!', '.']
        
        sentences = 0
        for ending in sentence_endings:
            sentences += text.count(ending)
        
        return max(1, sentences)  # At least 1 sentence
    
    def extract_words(self, text: str) -> List[str]:
        """Extract Bangla words from text"""
        if not text:
            return []
        
        # Split by whitespace and punctuation
        words = re.findall(r'[^\s\u0020-\u002F\u003A-\u0040\u005B-\u0060\u007B-\u007E\u2000-\u206F\u2E00-\u2E7F]+', text, re.UNICODE)
        
        # Filter to keep only words with Bangla characters
        bangla_words = [word for word in words if self.is_bangla_text(word)]
        
        return bangla_words
    
    def calculate_word_frequency(self, text: str) -> Dict[str, int]:
        """Calculate word frequency in Bangla text"""
        words = self.extract_words(text)
        return dict(Counter(words))
    
    def detect_question_intent(self, text: str) -> bool:
        """Detect if text is a question"""
        if not text:
            return False
        
        # Check for question marks
        if '?' in text:
            return True
        
        # Check for question words
        text_lower = text.lower()
        return any(qword in text_lower for qword in self.question_words)
    
    def get_text_statistics(self, text: str) -> Dict[str, Any]:
        """Get comprehensive text statistics"""
        if not text:
            return {
                "character_count": 0,
                "word_count": 0,
                "sentence_count": 0,
                "bangla_ratio": 0.0,
                "formality_level": "unknown",
                "has_politeness": False,
                "is_question": False
            }
        
        words = self.extract_words(text)
        
        return {
            "character_count": len(text),
            "word_count": len(words),
            "sentence_count": self.count_sentences(text),
            "bangla_ratio": self.get_bangla_character_ratio(text),
            "formality_level": self.detect_formality_level(text),
            "has_politeness": self.has_politeness_markers(text),
            "is_question": self.detect_question_intent(text)
        }
    
    def normalize_text(self, text: str) -> str:
        """Normalize Bangla text for comparison"""
        if not text:
            return ""
        
        # Unicode normalization
        text = unicodedata.normalize('NFC', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two Bangla texts"""
        if not text1 or not text2:
            return 0.0
        
        # Normalize texts
        text1 = self.normalize_text(text1.lower())
        text2 = self.normalize_text(text2.lower())
        
        # Get words
        words1 = set(self.extract_words(text1))
        words2 = set(self.extract_words(text2))
        
        if not words1 or not words2:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0.0
    
    def validate_bangla_grammar_basic(self, text: str) -> Dict[str, Any]:
        """Basic Bangla grammar validation"""
        issues = []
        
        if not text:
            return {"valid": False, "issues": ["Empty text"]}
        
        # Check for proper sentence endings
        sentences = text.split('।')
        if len(sentences) > 1 and not text.strip().endswith(('।', '?', '!')):
            issues.append("Missing proper sentence ending")
        
        # Check for repeated punctuation
        if re.search(r'[।?!]{2,}', text):
            issues.append("Repeated punctuation marks")
        
        # Check for proper spacing
        if re.search(r'\s{2,}', text):
            issues.append("Multiple consecutive spaces")
        
        # Check for mixed scripts (might indicate code-switching)
        bangla_ratio = self.get_bangla_character_ratio(text)
        if 0.1 < bangla_ratio < 0.9:
            issues.append("Mixed script usage detected")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "bangla_ratio": bangla_ratio
        } 