"""
Conversation Fluency Evaluator for Bangla language
"""

import json
from typing import Dict, Any, List
from ..core.base_evaluator import BaseEvaluator
from ..core.conversation import Conversation
from ..core.result import DimensionResult
from ..utils.api_client import APIClient
from ..utils.bangla_utils import BanglaLanguageUtils


class ConversationFluencyEvaluator(BaseEvaluator):
    """Evaluates conversation fluency in Bangla"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_client = APIClient(config)
        self.bangla_utils = BanglaLanguageUtils()
        
    def _get_dimension_name(self) -> str:
        return "conversation_fluency"
    
    async def _evaluate_async(self, conversation: Conversation, context: Dict[str, Any]) -> DimensionResult:
        """Evaluate conversation fluency"""
        
        # Get assistant messages for evaluation
        assistant_messages = conversation.get_assistant_messages()
        if not assistant_messages:
            return self._create_result(
                score=0.0,
                confidence=1.0,
                reasoning="No assistant messages found in conversation",
                evidence=[]
            )
        
        # Combine all assistant messages
        combined_text = " ".join([msg.content for msg in assistant_messages])
        
        # Calculate sub-metrics
        sub_metrics = {}
        
        # 1. Bangla language coherence
        coherence_score = await self._evaluate_coherence(combined_text, conversation)
        sub_metrics["coherence"] = coherence_score
        
        # 2. Natural flow
        flow_score = await self._evaluate_flow(assistant_messages, conversation)
        sub_metrics["flow"] = flow_score
        
        # 3. Response continuity
        continuity_score = await self._evaluate_continuity(conversation)
        sub_metrics["continuity"] = continuity_score
        
        # 4. Language statistics
        stats_score = self._evaluate_language_stats(combined_text)
        sub_metrics["language_stats"] = stats_score
        
        # Calculate overall score
        overall_score = (
            coherence_score * 0.35 +
            flow_score * 0.30 +
            continuity_score * 0.25 +
            stats_score * 0.10
        )
        
        # Calculate confidence
        confidence = self._calculate_confidence(sub_metrics)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(sub_metrics, overall_score)
        
        # Generate evidence
        evidence = self._generate_evidence(conversation, sub_metrics)
        
        return self._create_result(
            score=overall_score,
            confidence=confidence,
            reasoning=reasoning,
            evidence=evidence,
            sub_metrics=sub_metrics
        )
    
    async def _evaluate_coherence(self, text: str, conversation: Conversation) -> float:
        """Evaluate coherence using LLM"""
        
        system_prompt = """
        You are an expert evaluator of Bangla language conversation coherence.
        Evaluate the coherence of the given Bangla text based on:
        1. Logical flow of ideas
        2. Consistency of context
        3. Appropriate use of connecting words
        4. Clear and understandable structure
        
        Rate from 0-100 where:
        - 90-100: Extremely coherent, perfect flow
        - 80-89: Very coherent, minor issues
        - 70-79: Coherent, some disconnected parts
        - 60-69: Somewhat coherent, noticeable gaps
        - 50-59: Moderately coherent, multiple issues
        - 0-49: Incoherent, difficult to follow
        
        Respond with only a JSON object: {"score": <number>, "reasoning": "<explanation in English>"}
        """
        
        prompt = f"""
        Evaluate the coherence of this Bangla conversation response:
        
        Text: {text}
        
        Context: The conversation has {len(conversation.messages)} messages and is about {conversation.topic or 'general topics'}.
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
                return float(result.get("score", 0))
            except (json.JSONDecodeError, ValueError):
                self.logger.warning("Failed to parse coherence evaluation response")
                return 50.0  # Default score
        
        return 50.0  # Default score on API failure
    
    async def _evaluate_flow(self, messages: List, conversation: Conversation) -> float:
        """Evaluate natural flow of conversation"""
        
        if len(messages) < 2:
            return 80.0  # Single message, assume good flow
        
        # Check transition between messages
        transitions = []
        for i in range(1, len(messages)):
            prev_msg = messages[i-1].content
            curr_msg = messages[i].content
            
            # Use LLM to evaluate transition
            score = await self._evaluate_transition(prev_msg, curr_msg)
            transitions.append(score)
        
        return sum(transitions) / len(transitions) if transitions else 70.0
    
    async def _evaluate_transition(self, prev_text: str, curr_text: str) -> float:
        """Evaluate transition between two messages"""
        
        system_prompt = """
        You are evaluating the natural flow between two consecutive Bangla responses.
        Consider:
        1. Smooth transitions
        2. Contextual continuity
        3. Appropriate topic progression
        4. Natural conversation flow
        
        Rate from 0-100 where 100 is perfectly natural transition.
        Respond with only a number (0-100).
        """
        
        prompt = f"""
        Evaluate the transition between these two Bangla responses:
        
        Previous: {prev_text}
        Current: {curr_text}
        """
        
        async with self.api_client as client:
            response = await client.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                provider="openai"
            )
        
        if response.success:
            try:
                return float(response.content.strip())
            except ValueError:
                return 70.0
        
        return 70.0
    
    async def _evaluate_continuity(self, conversation: Conversation) -> float:
        """Evaluate response continuity in context"""
        
        system_prompt = """
        You are evaluating conversation continuity in Bangla.
        Analyze how well the assistant maintains context and responds appropriately to user inputs.
        
        Consider:
        1. Relevance to user queries
        2. Maintaining conversation context
        3. Appropriate responses to questions
        4. Consistent tone and style
        
        Rate from 0-100 where 100 means perfect continuity.
        Respond with only a JSON object: {"score": <number>, "reasoning": "<explanation>"}
        """
        
        # Get conversation text
        conversation_text = conversation.get_conversation_text()
        
        prompt = f"""
        Evaluate the continuity of this Bangla conversation:
        
        {conversation_text}
        
        Focus on how well the assistant maintains context and responds appropriately.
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
                return float(result.get("score", 0))
            except (json.JSONDecodeError, ValueError):
                return 70.0
        
        return 70.0
    
    def _evaluate_language_stats(self, text: str) -> float:
        """Evaluate language statistics"""
        
        if not text:
            return 0.0
        
        stats = self.bangla_utils.get_text_statistics(text)
        score = 0.0
        
        # Check Bangla ratio
        if stats["bangla_ratio"] >= 0.8:
            score += 25
        elif stats["bangla_ratio"] >= 0.6:
            score += 20
        elif stats["bangla_ratio"] >= 0.4:
            score += 15
        else:
            score += 10
        
        # Check sentence structure
        if stats["sentence_count"] > 0:
            words_per_sentence = stats["word_count"] / stats["sentence_count"]
            if 5 <= words_per_sentence <= 20:  # Reasonable sentence length
                score += 25
            elif 3 <= words_per_sentence <= 25:
                score += 20
            else:
                score += 15
        
        # Check word count (reasonable length)
        if stats["word_count"] >= 10:
            score += 25
        elif stats["word_count"] >= 5:
            score += 20
        else:
            score += 10
        
        # Check formality appropriateness
        if stats["formality_level"] in ["formal", "neutral"]:
            score += 25
        else:
            score += 20
        
        return min(score, 100)
    
    def _calculate_confidence(self, sub_metrics: Dict[str, float]) -> float:
        """Calculate confidence based on sub-metrics"""
        
        # Higher confidence when scores are consistent
        scores = list(sub_metrics.values())
        if not scores:
            return 0.5
        
        # Calculate standard deviation
        mean_score = sum(scores) / len(scores)
        variance = sum((score - mean_score) ** 2 for score in scores) / len(scores)
        std_dev = variance ** 0.5
        
        # Lower standard deviation means higher confidence
        confidence = max(0.1, 1.0 - (std_dev / 50.0))
        
        return min(confidence, 1.0)
    
    def _generate_reasoning(self, sub_metrics: Dict[str, float], overall_score: float) -> str:
        """Generate reasoning for the evaluation"""
        
        reasoning = f"Conversation fluency evaluation (Score: {overall_score:.1f}/100):\n"
        
        reasoning += f"• Coherence: {sub_metrics.get('coherence', 0):.1f}/100 - "
        if sub_metrics.get('coherence', 0) >= 80:
            reasoning += "Excellent logical flow and consistency\n"
        elif sub_metrics.get('coherence', 0) >= 60:
            reasoning += "Good coherence with minor issues\n"
        else:
            reasoning += "Needs improvement in logical flow\n"
        
        reasoning += f"• Flow: {sub_metrics.get('flow', 0):.1f}/100 - "
        if sub_metrics.get('flow', 0) >= 80:
            reasoning += "Natural conversation flow\n"
        elif sub_metrics.get('flow', 0) >= 60:
            reasoning += "Generally smooth flow\n"
        else:
            reasoning += "Choppy or unnatural flow\n"
        
        reasoning += f"• Continuity: {sub_metrics.get('continuity', 0):.1f}/100 - "
        if sub_metrics.get('continuity', 0) >= 80:
            reasoning += "Excellent context maintenance\n"
        elif sub_metrics.get('continuity', 0) >= 60:
            reasoning += "Good context awareness\n"
        else:
            reasoning += "Inconsistent context handling\n"
        
        reasoning += f"• Language Stats: {sub_metrics.get('language_stats', 0):.1f}/100 - "
        if sub_metrics.get('language_stats', 0) >= 80:
            reasoning += "Excellent language characteristics\n"
        else:
            reasoning += "Room for improvement in language use\n"
        
        return reasoning
    
    def _generate_evidence(self, conversation: Conversation, sub_metrics: Dict[str, float]) -> List[str]:
        """Generate evidence for the evaluation"""
        
        evidence = []
        
        # Add conversation statistics
        stats = conversation.get_conversation_stats()
        evidence.append(f"Conversation has {stats['assistant_messages']} assistant messages")
        evidence.append(f"Total conversation length: {stats['conversation_length']} characters")
        
        # Add language analysis
        assistant_messages = conversation.get_assistant_messages()
        if assistant_messages:
            sample_text = assistant_messages[0].content
            text_stats = self.bangla_utils.get_text_statistics(sample_text)
            evidence.append(f"Bangla character ratio: {text_stats['bangla_ratio']:.2f}")
            evidence.append(f"Formality level: {text_stats['formality_level']}")
            evidence.append(f"Has politeness markers: {text_stats['has_politeness']}")
        
        # Add sub-metric evidence
        for metric, score in sub_metrics.items():
            if score >= 80:
                evidence.append(f"{metric} scored excellently ({score:.1f}/100)")
            elif score < 60:
                evidence.append(f"{metric} needs improvement ({score:.1f}/100)")
        
        return evidence 