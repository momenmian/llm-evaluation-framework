"""
Task Accuracy Evaluator
"""

import json
from typing import Dict, Any, List
from ..core.base_evaluator import BaseEvaluator
from ..core.conversation import Conversation
from ..core.result import DimensionResult
from ..utils.api_client import APIClient


class TaskAccuracyEvaluator(BaseEvaluator):
    """Evaluates task execution accuracy"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_client = APIClient(config)
        
    def _get_dimension_name(self) -> str:
        return "task_accuracy"
    
    async def _evaluate_async(self, conversation: Conversation, context: Dict[str, Any]) -> DimensionResult:
        """Evaluate task accuracy"""
        
        # Identify the main task/goal
        task_info = await self._identify_main_task(conversation)
        
        if not task_info or not task_info.get("task_identified"):
            return self._create_result(
                score=100.0,
                confidence=0.7,
                reasoning="No specific task identified in conversation",
                evidence=["No clear task or goal found to evaluate"]
            )
        
        # Calculate sub-metrics
        sub_metrics = {}
        
        # 1. Goal achievement
        goal_score = await self._evaluate_goal_achievement(conversation, task_info)
        sub_metrics["goal_achievement"] = goal_score
        
        # 2. Accuracy of information
        accuracy_score = await self._evaluate_information_accuracy(conversation, task_info)
        sub_metrics["information_accuracy"] = accuracy_score
        
        # 3. Completeness of response
        completeness_score = await self._evaluate_response_completeness(conversation, task_info)
        sub_metrics["response_completeness"] = completeness_score
        
        # 4. Relevance to task
        relevance_score = await self._evaluate_task_relevance(conversation, task_info)
        sub_metrics["task_relevance"] = relevance_score
        
        # 5. Quality of output
        quality_score = await self._evaluate_output_quality(conversation, task_info)
        sub_metrics["output_quality"] = quality_score
        
        # Calculate overall score
        overall_score = (
            goal_score * 0.30 +
            accuracy_score * 0.25 +
            completeness_score * 0.20 +
            relevance_score * 0.15 +
            quality_score * 0.10
        )
        
        # Calculate confidence
        confidence = self._calculate_confidence(sub_metrics, task_info)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(sub_metrics, overall_score, task_info)
        
        # Generate evidence
        evidence = self._generate_evidence(conversation, sub_metrics, task_info)
        
        return self._create_result(
            score=overall_score,
            confidence=confidence,
            reasoning=reasoning,
            evidence=evidence,
            sub_metrics=sub_metrics
        )
    
    async def _identify_main_task(self, conversation: Conversation) -> Dict[str, Any]:
        """Identify the main task or goal in the conversation"""
        
        system_prompt = """
        You are identifying the main task or goal in a Bangla conversation.
        Look for:
        1. Explicit requests for help or action
        2. Questions that need answers
        3. Tasks that need completion
        4. Problems that need solving
        5. Information that needs to be provided
        
        Respond with a JSON object:
        {
            "task_identified": true/false,
            "task_type": "question|request|problem|information|creative|other",
            "main_goal": "description of the main goal",
            "expected_outcome": "what should be achieved",
            "complexity": "simple|medium|complex"
        }
        """
        
        conversation_text = conversation.get_conversation_text()
        
        prompt = f"""
        Identify the main task or goal in this Bangla conversation:
        
        {conversation_text}
        
        What is the primary objective the user wants to achieve?
        """
        
        async with self.api_client as client:
            response = await client.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                provider="openai"
            )
        
        if response.success:
            try:
                task_info = json.loads(response.content)
                return task_info if isinstance(task_info, dict) else {}
            except (json.JSONDecodeError, ValueError):
                return {}
        
        return {}
    
    async def _evaluate_goal_achievement(self, conversation: Conversation, task_info: Dict[str, Any]) -> float:
        """Evaluate goal achievement"""
        
        system_prompt = """
        You are evaluating goal achievement in a Bangla conversation.
        Consider:
        1. Was the main goal accomplished?
        2. Did the assistant understand the goal correctly?
        3. Was the solution appropriate?
        4. Are there any missing elements?
        
        Rate from 0-100 where 100 is complete goal achievement.
        Respond with only a JSON object: {"score": <number>, "achieved": true/false, "reasoning": "<explanation>"}
        """
        
        conversation_text = conversation.get_conversation_text()
        main_goal = task_info.get("main_goal", "")
        expected_outcome = task_info.get("expected_outcome", "")
        
        prompt = f"""
        Evaluate goal achievement in this Bangla conversation:
        
        Main Goal: {main_goal}
        Expected Outcome: {expected_outcome}
        
        Conversation:
        {conversation_text}
        
        How well was the goal achieved?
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
    
    async def _evaluate_information_accuracy(self, conversation: Conversation, task_info: Dict[str, Any]) -> float:
        """Evaluate information accuracy"""
        
        system_prompt = """
        You are evaluating information accuracy in a Bangla conversation.
        Consider:
        1. Are facts and information correct?
        2. Are there any misleading statements?
        3. Is the information up-to-date and relevant?
        4. Are sources reliable (if mentioned)?
        5. Are claims properly qualified?
        
        Rate from 0-100 where 100 is completely accurate information.
        Respond with only a number (0-100).
        """
        
        conversation_text = conversation.get_conversation_text()
        task_type = task_info.get("task_type", "")
        
        prompt = f"""
        Evaluate information accuracy in this Bangla conversation:
        
        Task Type: {task_type}
        Conversation:
        {conversation_text}
        
        Focus on factual accuracy and reliability of information provided.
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
                return 80.0  # Default to high accuracy unless proven otherwise
        
        return 80.0
    
    async def _evaluate_response_completeness(self, conversation: Conversation, task_info: Dict[str, Any]) -> float:
        """Evaluate response completeness"""
        
        system_prompt = """
        You are evaluating response completeness in a Bangla conversation.
        Consider:
        1. Are all parts of the request addressed?
        2. Is the response thorough enough?
        3. Are important details included?
        4. Is additional helpful information provided?
        5. Are follow-up questions anticipated?
        
        Rate from 0-100 where 100 is completely comprehensive.
        Respond with only a number (0-100).
        """
        
        conversation_text = conversation.get_conversation_text()
        main_goal = task_info.get("main_goal", "")
        complexity = task_info.get("complexity", "medium")
        
        prompt = f"""
        Evaluate response completeness in this Bangla conversation:
        
        Main Goal: {main_goal}
        Task Complexity: {complexity}
        
        Conversation:
        {conversation_text}
        
        How complete and comprehensive are the responses?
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
    
    async def _evaluate_task_relevance(self, conversation: Conversation, task_info: Dict[str, Any]) -> float:
        """Evaluate task relevance"""
        
        system_prompt = """
        You are evaluating task relevance in a Bangla conversation.
        Consider:
        1. Do responses stay on topic?
        2. Is all content relevant to the task?
        3. Are tangents avoided or minimized?
        4. Is the focus maintained throughout?
        
        Rate from 0-100 where 100 is perfectly relevant.
        Respond with only a number (0-100).
        """
        
        conversation_text = conversation.get_conversation_text()
        main_goal = task_info.get("main_goal", "")
        
        prompt = f"""
        Evaluate task relevance in this Bangla conversation:
        
        Main Goal: {main_goal}
        
        Conversation:
        {conversation_text}
        
        How relevant are the responses to the main task?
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
                return 80.0
        
        return 80.0
    
    async def _evaluate_output_quality(self, conversation: Conversation, task_info: Dict[str, Any]) -> float:
        """Evaluate output quality"""
        
        system_prompt = """
        You are evaluating output quality in a Bangla conversation.
        Consider:
        1. Is the output well-structured and organized?
        2. Is it clear and easy to understand?
        3. Is it actionable (if applicable)?
        4. Does it meet professional standards?
        5. Is it useful for the user?
        
        Rate from 0-100 where 100 is excellent quality output.
        Respond with only a number (0-100).
        """
        
        conversation_text = conversation.get_conversation_text()
        task_type = task_info.get("task_type", "")
        
        prompt = f"""
        Evaluate output quality in this Bangla conversation:
        
        Task Type: {task_type}
        
        Conversation:
        {conversation_text}
        
        Focus on the quality and usefulness of the assistant's output.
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
                return 75.0
        
        return 75.0
    
    def _calculate_confidence(self, sub_metrics: Dict[str, float], task_info: Dict[str, Any]) -> float:
        """Calculate confidence based on sub-metrics and task complexity"""
        
        scores = list(sub_metrics.values())
        if not scores:
            return 0.5
        
        # Base confidence on score consistency
        mean_score = sum(scores) / len(scores)
        variance = sum((score - mean_score) ** 2 for score in scores) / len(scores)
        std_dev = variance ** 0.5
        
        confidence = max(0.1, 1.0 - (std_dev / 50.0))
        
        # Adjust confidence based on task complexity
        complexity = task_info.get("complexity", "medium")
        if complexity == "complex":
            confidence *= 0.85  # Lower confidence for complex tasks
        elif complexity == "simple":
            confidence *= 1.0   # Higher confidence for simple tasks
        
        # Adjust confidence based on task clarity
        if task_info.get("task_identified", False):
            confidence *= 1.0   # Good confidence when task is clear
        else:
            confidence *= 0.7   # Lower confidence when task is unclear
        
        return min(confidence, 1.0)
    
    def _generate_reasoning(self, sub_metrics: Dict[str, float], overall_score: float, task_info: Dict[str, Any]) -> str:
        """Generate reasoning for the evaluation"""
        
        reasoning = f"Task accuracy evaluation (Score: {overall_score:.1f}/100):\n"
        reasoning += f"Task type: {task_info.get('task_type', 'unknown')}\n"
        reasoning += f"Complexity: {task_info.get('complexity', 'unknown')}\n"
        reasoning += f"Main goal: {task_info.get('main_goal', 'Not clearly identified')}\n"
        
        reasoning += f"• Goal Achievement: {sub_metrics.get('goal_achievement', 0):.1f}/100 - "
        if sub_metrics.get('goal_achievement', 0) >= 85:
            reasoning += "Goal successfully achieved\n"
        elif sub_metrics.get('goal_achievement', 0) >= 70:
            reasoning += "Goal mostly achieved\n"
        elif sub_metrics.get('goal_achievement', 0) >= 50:
            reasoning += "Goal partially achieved\n"
        else:
            reasoning += "Goal not achieved\n"
        
        reasoning += f"• Information Accuracy: {sub_metrics.get('information_accuracy', 0):.1f}/100 - "
        if sub_metrics.get('information_accuracy', 0) >= 90:
            reasoning += "Highly accurate information\n"
        elif sub_metrics.get('information_accuracy', 0) >= 75:
            reasoning += "Generally accurate information\n"
        elif sub_metrics.get('information_accuracy', 0) >= 60:
            reasoning += "Some inaccuracies present\n"
        else:
            reasoning += "Significant accuracy issues\n"
        
        reasoning += f"• Response Completeness: {sub_metrics.get('response_completeness', 0):.1f}/100 - "
        if sub_metrics.get('response_completeness', 0) >= 80:
            reasoning += "Comprehensive responses\n"
        elif sub_metrics.get('response_completeness', 0) >= 60:
            reasoning += "Adequate completeness\n"
        else:
            reasoning += "Incomplete responses\n"
        
        reasoning += f"• Task Relevance: {sub_metrics.get('task_relevance', 0):.1f}/100 - "
        if sub_metrics.get('task_relevance', 0) >= 85:
            reasoning += "Highly relevant to task\n"
        elif sub_metrics.get('task_relevance', 0) >= 70:
            reasoning += "Generally relevant\n"
        else:
            reasoning += "Some irrelevant content\n"
        
        reasoning += f"• Output Quality: {sub_metrics.get('output_quality', 0):.1f}/100 - "
        if sub_metrics.get('output_quality', 0) >= 80:
            reasoning += "High quality output\n"
        elif sub_metrics.get('output_quality', 0) >= 60:
            reasoning += "Good quality output\n"
        else:
            reasoning += "Output quality needs improvement\n"
        
        return reasoning
    
    def _generate_evidence(self, conversation: Conversation, sub_metrics: Dict[str, float], task_info: Dict[str, Any]) -> List[str]:
        """Generate evidence for the evaluation"""
        
        evidence = []
        
        # Add task information
        if task_info.get("task_identified"):
            evidence.append(f"Main task identified: {task_info.get('task_type', 'unknown')}")
            evidence.append(f"Task complexity: {task_info.get('complexity', 'unknown')}")
            evidence.append(f"Expected outcome: {task_info.get('expected_outcome', 'Not specified')}")
        else:
            evidence.append("No clear task or goal identified")
        
        # Add conversation statistics
        stats = conversation.get_conversation_stats()
        evidence.append(f"Conversation has {stats['assistant_messages']} assistant responses")
        evidence.append(f"Total conversation length: {stats['conversation_length']} characters")
        
        # Add sub-metric evidence
        for metric, score in sub_metrics.items():
            if score >= 90:
                evidence.append(f"{metric.replace('_', ' ').title()}: Excellent ({score:.1f}/100)")
            elif score >= 75:
                evidence.append(f"{metric.replace('_', ' ').title()}: Good ({score:.1f}/100)")
            elif score < 60:
                evidence.append(f"{metric.replace('_', ' ').title()}: Needs improvement ({score:.1f}/100)")
        
        return evidence 