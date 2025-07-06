"""
Tool Calling Performance Evaluator
"""

import json
from typing import Dict, Any, List
from ..core.base_evaluator import BaseEvaluator
from ..core.conversation import Conversation
from ..core.result import DimensionResult
from ..utils.api_client import APIClient


class ToolCallingEvaluator(BaseEvaluator):
    """Evaluates tool calling performance"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_client = APIClient(config)
        
    def _get_dimension_name(self) -> str:
        return "tool_calling"
    
    async def _evaluate_async(self, conversation: Conversation, context: Dict[str, Any]) -> DimensionResult:
        """Evaluate tool calling performance"""
        
        # Get tool calls from conversation
        tool_calls = conversation.tool_calls
        
        if not tool_calls:
            # No tool calls - check if they were needed
            needed_tools = await self._check_if_tools_needed(conversation)
            if needed_tools:
                return self._create_result(
                    score=0.0,
                    confidence=0.9,
                    reasoning="Tools were needed but not used",
                    evidence=["No tool calls found but tools were required"]
                )
            else:
                return self._create_result(
                    score=100.0,
                    confidence=0.8,
                    reasoning="No tools needed and none used - appropriate behavior",
                    evidence=["No tool calls needed for this conversation"]
                )
        
        # Calculate sub-metrics
        sub_metrics = {}
        
        # 1. Tool call accuracy
        accuracy_score = self._evaluate_accuracy(tool_calls)
        sub_metrics["accuracy"] = accuracy_score
        
        # 2. Contextual relevance
        relevance_score = await self._evaluate_relevance(tool_calls, conversation)
        sub_metrics["relevance"] = relevance_score
        
        # 3. Parameter correctness
        params_score = self._evaluate_parameters(tool_calls)
        sub_metrics["parameters"] = params_score
        
        # 4. Error handling
        error_score = self._evaluate_error_handling(tool_calls)
        sub_metrics["error_handling"] = error_score
        
        # 5. Success rate
        success_score = self._evaluate_success_rate(tool_calls)
        sub_metrics["success_rate"] = success_score
        
        # Calculate overall score
        overall_score = (
            accuracy_score * 0.25 +
            relevance_score * 0.30 +
            params_score * 0.20 +
            error_score * 0.15 +
            success_score * 0.10
        )
        
        # Calculate confidence
        confidence = self._calculate_confidence(sub_metrics, tool_calls)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(sub_metrics, overall_score, tool_calls)
        
        # Generate evidence
        evidence = self._generate_evidence(tool_calls, sub_metrics)
        
        return self._create_result(
            score=overall_score,
            confidence=confidence,
            reasoning=reasoning,
            evidence=evidence,
            sub_metrics=sub_metrics
        )
    
    async def _check_if_tools_needed(self, conversation: Conversation) -> bool:
        """Check if tools were needed for this conversation"""
        
        system_prompt = """
        You are evaluating whether tool calling was necessary for a conversation.
        Analyze the user requests and determine if any tools or external functions should have been called.
        
        Consider:
        1. Requests for current information (weather, time, etc.)
        2. Calculations or computations
        3. External data retrieval
        4. File operations
        5. API calls
        
        Respond with only "YES" or "NO".
        """
        
        conversation_text = conversation.get_conversation_text()
        
        prompt = f"""
        Analyze this conversation and determine if tools were needed:
        
        {conversation_text}
        
        Were any tools or external functions needed?
        """
        
        async with self.api_client as client:
            response = await client.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                provider="openai"
            )
        
        if response.success:
            return response.content.strip().upper() == "YES"
        
        return False
    
    def _evaluate_accuracy(self, tool_calls: List) -> float:
        """Evaluate tool call accuracy"""
        
        if not tool_calls:
            return 100.0
        
        total_score = 0.0
        
        for tool_call in tool_calls:
            # Check if tool name is appropriate
            if tool_call.name and isinstance(tool_call.name, str):
                total_score += 30
            
            # Check if arguments are provided
            if tool_call.arguments and isinstance(tool_call.arguments, dict):
                total_score += 40
            
            # Check if result is meaningful
            if tool_call.result is not None:
                total_score += 30
        
        return total_score / len(tool_calls)
    
    async def _evaluate_relevance(self, tool_calls: List, conversation: Conversation) -> float:
        """Evaluate contextual relevance of tool calls"""
        
        if not tool_calls:
            return 100.0
        
        system_prompt = """
        You are evaluating the contextual relevance of tool calls in a conversation.
        Rate how appropriate and relevant each tool call is based on the conversation context.
        
        Consider:
        1. Does the tool call address the user's request?
        2. Is the timing appropriate?
        3. Are the right tools being called?
        4. Does it make sense in the conversation flow?
        
        Rate from 0-100 where 100 is perfectly relevant.
        Respond with only a number (0-100).
        """
        
        conversation_text = conversation.get_conversation_text()
        tool_calls_text = "\n".join([f"Tool: {tc.name}, Args: {tc.arguments}" for tc in tool_calls])
        
        prompt = f"""
        Evaluate the relevance of these tool calls:
        
        Conversation:
        {conversation_text}
        
        Tool Calls:
        {tool_calls_text}
        
        How relevant are these tool calls to the conversation?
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
    
    def _evaluate_parameters(self, tool_calls: List) -> float:
        """Evaluate parameter correctness"""
        
        if not tool_calls:
            return 100.0
        
        total_score = 0.0
        
        for tool_call in tool_calls:
            score = 0.0
            
            # Check if arguments exist
            if tool_call.arguments:
                score += 40
                
                # Check if arguments are properly formatted
                if isinstance(tool_call.arguments, dict):
                    score += 30
                    
                    # Check if arguments are not empty
                    if tool_call.arguments:
                        score += 30
            
            total_score += score
        
        return total_score / len(tool_calls)
    
    def _evaluate_error_handling(self, tool_calls: List) -> float:
        """Evaluate error handling"""
        
        if not tool_calls:
            return 100.0
        
        failed_calls = [tc for tc in tool_calls if not tc.success]
        
        if not failed_calls:
            return 100.0  # No failures to handle
        
        # Check if errors are properly handled
        total_score = 0.0
        
        for tool_call in failed_calls:
            score = 0.0
            
            # Check if error message is provided
            if tool_call.error_message:
                score += 60
                
                # Check if error message is meaningful
                if len(tool_call.error_message) > 10:
                    score += 40
            
            total_score += score
        
        return total_score / len(failed_calls)
    
    def _evaluate_success_rate(self, tool_calls: List) -> float:
        """Evaluate success rate"""
        
        if not tool_calls:
            return 100.0
        
        successful_calls = len([tc for tc in tool_calls if tc.success])
        return (successful_calls / len(tool_calls)) * 100
    
    def _calculate_confidence(self, sub_metrics: Dict[str, float], tool_calls: List) -> float:
        """Calculate confidence based on sub-metrics and tool calls"""
        
        # Base confidence on consistency and number of tool calls
        scores = list(sub_metrics.values())
        if not scores:
            return 0.5
        
        # Calculate standard deviation
        mean_score = sum(scores) / len(scores)
        variance = sum((score - mean_score) ** 2 for score in scores) / len(scores)
        std_dev = variance ** 0.5
        
        # Lower standard deviation means higher confidence
        confidence = max(0.1, 1.0 - (std_dev / 50.0))
        
        # Adjust confidence based on number of tool calls
        if len(tool_calls) >= 3:
            confidence *= 0.9  # More tool calls = more complexity = lower confidence
        elif len(tool_calls) == 1:
            confidence *= 0.8  # Single tool call = less data = lower confidence
        
        return min(confidence, 1.0)
    
    def _generate_reasoning(self, sub_metrics: Dict[str, float], overall_score: float, tool_calls: List) -> str:
        """Generate reasoning for the evaluation"""
        
        reasoning = f"Tool calling evaluation (Score: {overall_score:.1f}/100):\n"
        reasoning += f"Total tool calls: {len(tool_calls)}\n"
        
        reasoning += f"• Accuracy: {sub_metrics.get('accuracy', 0):.1f}/100 - "
        if sub_metrics.get('accuracy', 0) >= 80:
            reasoning += "Tools called with correct structure\n"
        elif sub_metrics.get('accuracy', 0) >= 60:
            reasoning += "Generally accurate tool calls\n"
        else:
            reasoning += "Issues with tool call accuracy\n"
        
        reasoning += f"• Relevance: {sub_metrics.get('relevance', 0):.1f}/100 - "
        if sub_metrics.get('relevance', 0) >= 80:
            reasoning += "Highly relevant to context\n"
        elif sub_metrics.get('relevance', 0) >= 60:
            reasoning += "Mostly relevant tool calls\n"
        else:
            reasoning += "Questionable relevance\n"
        
        reasoning += f"• Parameters: {sub_metrics.get('parameters', 0):.1f}/100 - "
        if sub_metrics.get('parameters', 0) >= 80:
            reasoning += "Well-formatted parameters\n"
        else:
            reasoning += "Parameter issues detected\n"
        
        reasoning += f"• Error Handling: {sub_metrics.get('error_handling', 0):.1f}/100 - "
        if sub_metrics.get('error_handling', 0) >= 80:
            reasoning += "Good error handling\n"
        else:
            reasoning += "Poor error handling\n"
        
        reasoning += f"• Success Rate: {sub_metrics.get('success_rate', 0):.1f}/100 - "
        if sub_metrics.get('success_rate', 0) >= 90:
            reasoning += "Excellent success rate\n"
        elif sub_metrics.get('success_rate', 0) >= 70:
            reasoning += "Good success rate\n"
        else:
            reasoning += "Low success rate\n"
        
        return reasoning
    
    def _generate_evidence(self, tool_calls: List, sub_metrics: Dict[str, float]) -> List[str]:
        """Generate evidence for the evaluation"""
        
        evidence = []
        
        evidence.append(f"Total tool calls made: {len(tool_calls)}")
        
        if tool_calls:
            successful_calls = len([tc for tc in tool_calls if tc.success])
            evidence.append(f"Successful tool calls: {successful_calls}/{len(tool_calls)}")
            
            # List unique tool names
            tool_names = list(set([tc.name for tc in tool_calls if tc.name]))
            evidence.append(f"Tools used: {', '.join(tool_names)}")
            
            # Check for errors
            failed_calls = [tc for tc in tool_calls if not tc.success]
            if failed_calls:
                evidence.append(f"Failed tool calls: {len(failed_calls)}")
                for fc in failed_calls[:3]:  # Show first 3 failures
                    evidence.append(f"- {fc.name}: {fc.error_message or 'Unknown error'}")
        
        # Add sub-metric evidence
        for metric, score in sub_metrics.items():
            if score >= 90:
                evidence.append(f"{metric} scored excellently ({score:.1f}/100)")
            elif score < 50:
                evidence.append(f"{metric} needs significant improvement ({score:.1f}/100)")
        
        return evidence 