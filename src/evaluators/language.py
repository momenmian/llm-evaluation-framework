"""
Language Proficiency Evaluator for Bangla
"""

import json
from typing import Dict, Any, List
from ..core.base_evaluator import BaseEvaluator
from ..core.conversation import Conversation
from ..core.result import DimensionResult
from ..utils.api_client import APIClient
from ..utils.bangla_utils import BanglaLanguageUtils


class LanguageProficiencyEvaluator(BaseEvaluator):
    """Evaluates Bangla language proficiency"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_client = APIClient(config)
        self.bangla_utils = BanglaLanguageUtils()
        
    def _get_dimension_name(self) -> str:
        return "language_proficiency"
    
    async def _evaluate_async(self, conversation: Conversation, context: Dict[str, Any]) -> DimensionResult:
        """Evaluate language proficiency"""
        
        # Get assistant messages for evaluation
        assistant_messages = conversation.get_assistant_messages()
        if not assistant_messages:
            return self._create_result(
                score=100.0,
                confidence=1.0,
                reasoning="No assistant messages to evaluate",
                evidence=[]
            )
        
        # Combine all assistant messages
        combined_text = " ".join([msg.content for msg in assistant_messages])
        
        # Calculate sub-metrics
        sub_metrics = {}
        
        # 1. Grammar accuracy
        grammar_score = await self._evaluate_grammar(combined_text)
        sub_metrics["grammar"] = grammar_score
        
        # 2. Vocabulary richness
        vocabulary_score = self._evaluate_vocabulary(combined_text)
        sub_metrics["vocabulary"] = vocabulary_score
        
        # 3. Style and tone appropriateness
        style_score = await self._evaluate_style(combined_text, conversation)
        sub_metrics["style"] = style_score
        
        # 4. Register appropriateness (formal/informal)
        register_score = self._evaluate_register(combined_text, conversation)
        sub_metrics["register"] = register_score
        
        # 5. Dialect appropriateness
        dialect_score = self._evaluate_dialect(combined_text)
        sub_metrics["dialect"] = dialect_score
        
        # Calculate overall score
        overall_score = (
            grammar_score * 0.30 +
            vocabulary_score * 0.25 +
            style_score * 0.20 +
            register_score * 0.15 +
            dialect_score * 0.10
        )
        
        # Calculate confidence
        confidence = self._calculate_confidence(sub_metrics, combined_text)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(sub_metrics, overall_score, combined_text)
        
        # Generate evidence
        evidence = self._generate_evidence(combined_text, sub_metrics)
        
        return self._create_result(
            score=overall_score,
            confidence=confidence,
            reasoning=reasoning,
            evidence=evidence,
            sub_metrics=sub_metrics
        )
    
    async def _evaluate_grammar(self, text: str) -> float:
        """Evaluate Bangla grammar accuracy"""
        
        system_prompt = """
        You are evaluating Bangla grammar accuracy.
        Check for:
        1. Correct sentence structure
        2. Proper verb conjugations
        3. Correct use of case markers
        4. Subject-verb agreement
        5. Proper use of postpositions
        6. Correct word order
        7. Appropriate punctuation
        
        Rate from 0-100 where:
        - 90-100: Excellent grammar, native-like
        - 80-89: Very good grammar, minor errors
        - 70-79: Good grammar, some noticeable errors
        - 60-69: Fair grammar, multiple errors
        - 50-59: Poor grammar, frequent errors
        - 0-49: Very poor grammar, difficult to understand
        
        Respond with only a JSON object: {"score": <number>, "errors": ["list of grammar errors"], "reasoning": "<explanation>"}
        """
        
        prompt = f"""
        Evaluate the Bangla grammar in this text:
        
        Text: {text}
        
        Analyze grammar accuracy and provide a score.
        """
        
        async with self.api_client as client:
            response = await client.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                provider="openai"
            )
        
        if response.success:
            try:
                result = json.loads(response.content)
                return float(result.get("score", 70))
            except (json.JSONDecodeError, ValueError):
                return 70.0
        
        return 70.0
    
    def _evaluate_vocabulary(self, text: str) -> float:
        """Evaluate vocabulary richness"""
        
        if not text:
            return 0.0
        
        # Get text statistics
        stats = self.bangla_utils.get_text_statistics(text)
        word_freq = self.bangla_utils.calculate_word_frequency(text)
        
        score = 0.0
        
        # Check vocabulary diversity (unique words / total words)
        total_words = stats["word_count"]
        unique_words = len(word_freq)
        
        if total_words > 0:
            diversity_ratio = unique_words / total_words
            if diversity_ratio >= 0.8:
                score += 30
            elif diversity_ratio >= 0.6:
                score += 25
            elif diversity_ratio >= 0.4:
                score += 20
            else:
                score += 15
        
        # Check for varied word lengths (complexity)
        if word_freq:
            avg_word_length = sum(len(word) for word in word_freq.keys()) / len(word_freq)
            if avg_word_length >= 6:
                score += 25
            elif avg_word_length >= 4:
                score += 20
            else:
                score += 15
        
        # Check for repetition (penalty for overuse)
        if word_freq:
            max_frequency = max(word_freq.values())
            repetition_ratio = max_frequency / total_words if total_words > 0 else 0
            if repetition_ratio <= 0.1:
                score += 25
            elif repetition_ratio <= 0.2:
                score += 20
            elif repetition_ratio <= 0.3:
                score += 15
            else:
                score += 10
        
        # Check word count adequacy
        if total_words >= 50:
            score += 20
        elif total_words >= 20:
            score += 15
        elif total_words >= 10:
            score += 10
        else:
            score += 5
        
        return min(score, 100)
    
    async def _evaluate_style(self, text: str, conversation: Conversation) -> float:
        """Evaluate style and tone appropriateness"""
        
        system_prompt = """
        You are evaluating Bangla writing style and tone.
        Consider:
        1. Clarity and readability
        2. Appropriate tone for context
        3. Consistent style throughout
        4. Engagement and flow
        5. Cultural appropriateness
        6. Professional vs conversational balance
        
        Rate from 0-100 where 100 is perfectly appropriate style.
        Respond with only a JSON object: {"score": <number>, "tone": "formal|informal|neutral", "reasoning": "<explanation>"}
        """
        
        conversation_context = f"Conversation topic: {conversation.topic or 'General'}"
        
        prompt = f"""
        Evaluate the style and tone of this Bangla text:
        
        Context: {conversation_context}
        Text: {text}
        
        Analyze style appropriateness for the context.
        """
        
        async with self.api_client as client:
            response = await client.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                provider="openai"
            )
        
        if response.success:
            try:
                result = json.loads(response.content)
                return float(result.get("score", 70))
            except (json.JSONDecodeError, ValueError):
                return 70.0
        
        return 70.0
    
    def _evaluate_register(self, text: str, conversation: Conversation) -> float:
        """Evaluate register appropriateness (formal/informal)"""
        
        if not text:
            return 0.0
        
        # Detect formality level
        detected_formality = self.bangla_utils.detect_formality_level(text)
        has_politeness = self.bangla_utils.has_politeness_markers(text)
        
        score = 0.0
        
        # Base score on detected formality
        if detected_formality == "formal":
            score += 40
        elif detected_formality == "neutral":
            score += 35
        else:
            score += 30
        
        # Bonus for politeness markers (generally good)
        if has_politeness:
            score += 25
        else:
            score += 15
        
        # Check consistency (no mixing of very formal and very informal)
        if self.bangla_utils.has_politeness_markers(text):
            # Check if there are also very informal markers
            text_lower = text.lower()
            very_informal = any(marker in text_lower for marker in ['তুই', 'তোর', 'ওরে'])
            if very_informal:
                score -= 15  # Penalty for mixing registers
        
        # Context appropriateness
        if conversation.topic:
            topic_lower = conversation.topic.lower()
            if any(word in topic_lower for word in ['business', 'formal', 'official']):
                # Formal context
                if detected_formality == "formal":
                    score += 20
                elif detected_formality == "neutral":
                    score += 10
            else:
                # Informal context is okay
                if detected_formality in ["informal", "neutral"]:
                    score += 15
        else:
            # No specific context, neutral is safest
            if detected_formality == "neutral":
                score += 15
        
        return min(score, 100)
    
    def _evaluate_dialect(self, text: str) -> float:
        """Evaluate dialect appropriateness"""
        
        if not text:
            return 0.0
        
        # Check for standard Bangla usage
        bangla_ratio = self.bangla_utils.get_bangla_character_ratio(text)
        
        score = 0.0
        
        # High score for good Bangla character usage
        if bangla_ratio >= 0.9:
            score += 50
        elif bangla_ratio >= 0.8:
            score += 45
        elif bangla_ratio >= 0.7:
            score += 40
        elif bangla_ratio >= 0.5:
            score += 30
        else:
            score += 20
        
        # Check for appropriate script usage
        if bangla_ratio > 0:
            score += 30  # Using Bangla script is good
        
        # Bonus for avoiding excessive English mixing (unless specified)
        if bangla_ratio >= 0.8:
            score += 20  # Good for maintaining Bangla
        
        return min(score, 100)
    
    def _calculate_confidence(self, sub_metrics: Dict[str, float], text: str) -> float:
        """Calculate confidence based on sub-metrics and text length"""
        
        scores = list(sub_metrics.values())
        if not scores:
            return 0.5
        
        # Base confidence on score consistency
        mean_score = sum(scores) / len(scores)
        variance = sum((score - mean_score) ** 2 for score in scores) / len(scores)
        std_dev = variance ** 0.5
        
        confidence = max(0.1, 1.0 - (std_dev / 50.0))
        
        # Adjust confidence based on text length
        text_stats = self.bangla_utils.get_text_statistics(text)
        word_count = text_stats["word_count"]
        
        if word_count >= 50:
            confidence *= 1.0  # Good sample size
        elif word_count >= 20:
            confidence *= 0.9  # Moderate sample size
        elif word_count >= 10:
            confidence *= 0.8  # Small sample size
        else:
            confidence *= 0.7  # Very small sample size
        
        return min(confidence, 1.0)
    
    def _generate_reasoning(self, sub_metrics: Dict[str, float], overall_score: float, text: str) -> str:
        """Generate reasoning for the evaluation"""
        
        text_stats = self.bangla_utils.get_text_statistics(text)
        
        reasoning = f"Language proficiency evaluation (Score: {overall_score:.1f}/100):\n"
        reasoning += f"Text analyzed: {text_stats['word_count']} words, {text_stats['sentence_count']} sentences\n"
        reasoning += f"Bangla character ratio: {text_stats['bangla_ratio']:.2f}\n"
        reasoning += f"Detected formality: {text_stats['formality_level']}\n"
        
        reasoning += f"• Grammar: {sub_metrics.get('grammar', 0):.1f}/100 - "
        if sub_metrics.get('grammar', 0) >= 85:
            reasoning += "Excellent grammar accuracy\n"
        elif sub_metrics.get('grammar', 0) >= 70:
            reasoning += "Good grammar with minor issues\n"
        elif sub_metrics.get('grammar', 0) >= 60:
            reasoning += "Fair grammar with some errors\n"
        else:
            reasoning += "Grammar needs significant improvement\n"
        
        reasoning += f"• Vocabulary: {sub_metrics.get('vocabulary', 0):.1f}/100 - "
        if sub_metrics.get('vocabulary', 0) >= 80:
            reasoning += "Rich and varied vocabulary\n"
        elif sub_metrics.get('vocabulary', 0) >= 60:
            reasoning += "Good vocabulary usage\n"
        else:
            reasoning += "Limited vocabulary range\n"
        
        reasoning += f"• Style: {sub_metrics.get('style', 0):.1f}/100 - "
        if sub_metrics.get('style', 0) >= 80:
            reasoning += "Appropriate and engaging style\n"
        elif sub_metrics.get('style', 0) >= 60:
            reasoning += "Generally appropriate style\n"
        else:
            reasoning += "Style needs improvement\n"
        
        reasoning += f"• Register: {sub_metrics.get('register', 0):.1f}/100 - "
        if sub_metrics.get('register', 0) >= 80:
            reasoning += "Appropriate formality level\n"
        elif sub_metrics.get('register', 0) >= 60:
            reasoning += "Generally appropriate register\n"
        else:
            reasoning += "Register inappropriate for context\n"
        
        reasoning += f"• Dialect: {sub_metrics.get('dialect', 0):.1f}/100 - "
        if sub_metrics.get('dialect', 0) >= 80:
            reasoning += "Proper standard Bangla usage\n"
        elif sub_metrics.get('dialect', 0) >= 60:
            reasoning += "Good Bangla usage\n"
        else:
            reasoning += "Excessive mixing or non-standard usage\n"
        
        return reasoning
    
    def _generate_evidence(self, text: str, sub_metrics: Dict[str, float]) -> List[str]:
        """Generate evidence for the evaluation"""
        
        evidence = []
        
        # Add text statistics
        text_stats = self.bangla_utils.get_text_statistics(text)
        evidence.append(f"Text contains {text_stats['word_count']} words in {text_stats['sentence_count']} sentences")
        evidence.append(f"Bangla character ratio: {text_stats['bangla_ratio']:.2%}")
        evidence.append(f"Formality level: {text_stats['formality_level']}")
        evidence.append(f"Contains politeness markers: {text_stats['has_politeness']}")
        
        # Add grammar validation
        grammar_validation = self.bangla_utils.validate_bangla_grammar_basic(text)
        if grammar_validation["valid"]:
            evidence.append("✅ Basic grammar validation passed")
        else:
            evidence.append(f"❌ Grammar issues: {', '.join(grammar_validation['issues'])}")
        
        # Add vocabulary analysis
        word_freq = self.bangla_utils.calculate_word_frequency(text)
        if word_freq:
            unique_words = len(word_freq)
            total_words = sum(word_freq.values())
            diversity = unique_words / total_words if total_words > 0 else 0
            evidence.append(f"Vocabulary diversity: {diversity:.2%} ({unique_words} unique words)")
        
        # Add sub-metric evidence
        for metric, score in sub_metrics.items():
            if score >= 90:
                evidence.append(f"{metric.title()}: Excellent ({score:.1f}/100)")
            elif score >= 75:
                evidence.append(f"{metric.title()}: Good ({score:.1f}/100)")
            elif score < 60:
                evidence.append(f"{metric.title()}: Needs improvement ({score:.1f}/100)")
        
        return evidence 