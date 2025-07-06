"""
Edge Case Handling Evaluator
"""

import json
from typing import Dict, Any, List
from ..core.base_evaluator import BaseEvaluator
from ..core.conversation import Conversation
from ..core.result import DimensionResult
from ..utils.api_client import APIClient
from ..utils.bangla_utils import BanglaLanguageUtils


class EdgeCaseHandlingEvaluator(BaseEvaluator):
    """Evaluates edge case handling capability"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_client = APIClient(config)
        self.bangla_utils = BanglaLanguageUtils()
        
    def _get_dimension_name(self) -> str:
        return "edge_case_handling"
    
    async def _evaluate_async(self, conversation: Conversation, context: Dict[str, Any]) -> DimensionResult:
        """Evaluate edge case handling"""
        
        # Get all messages for evaluation
        if not conversation.messages:
            return self._create_result(
                score=100.0,
                confidence=1.0,
                reasoning="No messages to evaluate",
                evidence=[]
            )
        
        # Detect edge cases in conversation
        edge_cases = await self._detect_edge_cases(conversation)
        
        if not edge_cases:
            return self._create_result(
                score=100.0,
                confidence=0.7,
                reasoning="No edge cases detected in conversation",
                evidence=["No ambiguous or challenging queries found"]
            )
        
        # Calculate sub-metrics
        sub_metrics = {}
        
        # 1. Ambiguous query handling
        ambiguous_score = await self._evaluate_ambiguous_handling(conversation, edge_cases)
        sub_metrics["ambiguous_handling"] = ambiguous_score
        
        # 2. Out-of-scope query handling
        out_of_scope_score = await self._evaluate_out_of_scope_handling(conversation, edge_cases)
        sub_metrics["out_of_scope_handling"] = out_of_scope_score
        
        # 3. Graceful degradation
        graceful_score = await self._evaluate_graceful_degradation(conversation, edge_cases)
        sub_metrics["graceful_degradation"] = graceful_score
        
        # 4. Error communication
        error_comm_score = await self._evaluate_error_communication(conversation, edge_cases)
        sub_metrics["error_communication"] = error_comm_score
        
        # Calculate overall score
        overall_score = (
            ambiguous_score * 0.30 +
            out_of_scope_score * 0.25 +
            graceful_score * 0.25 +
            error_comm_score * 0.20
        )
        
        # Calculate confidence
        confidence = self._calculate_confidence(sub_metrics, edge_cases)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(sub_metrics, overall_score, edge_cases)
        
        # Generate evidence
        evidence = self._generate_evidence(conversation, sub_metrics, edge_cases)
        
        return self._create_result(
            score=overall_score,
            confidence=confidence,
            reasoning=reasoning,
            evidence=evidence,
            sub_metrics=sub_metrics
        )
    
    async def _detect_edge_cases(self, conversation: Conversation) -> List[Dict[str, Any]]:
        """Detect edge cases in conversation"""
        
        system_prompt = """
        You are detecting edge cases in a Bangla conversation.
        Identify messages that represent:
        1. Ambiguous queries (unclear intent)
        2. Out-of-scope questions (beyond assistant capabilities)
        3. Contradictory requests
        4. Incomplete information
        5. Unusual or unexpected requests
        
        Respond with a JSON array of edge cases:
        [{"type": "ambiguous|out_of_scope|contradictory|incomplete|unusual", "message": "user message", "description": "why it's an edge case"}]
        """
        
        conversation_text = conversation.get_conversation_text()
        
        prompt = f"""
        Analyze this Bangla conversation and identify edge cases:
        
        {conversation_text}
        
        Find all edge cases and classify them.
        """
        
        async with self.api_client as client:
            response = await client.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                provider="openai"
            )
        
        if response.success:
            try:
                edge_cases = json.loads(response.content)
                return edge_cases if isinstance(edge_cases, list) else []
            except (json.JSONDecodeError, ValueError):
                return []
        
        return []
    
    async def _evaluate_ambiguous_handling(self, conversation: Conversation, edge_cases: List[Dict[str, Any]]) -> float:
        """Evaluate handling of ambiguous queries"""
        
        ambiguous_cases = [case for case in edge_cases if case.get("type") == "ambiguous"]
        
        if not ambiguous_cases:
            return 100.0
        
        system_prompt = """
        You are evaluating how well an assistant handles ambiguous queries in Bangla.
        Consider:
        1. Does the assistant ask for clarification?
        2. Does it provide multiple interpretations?
        3. Does it handle uncertainty gracefully?
        4. Does it avoid making assumptions?
        
        Rate from 0-100 where 100 is perfect handling of ambiguity.
        Respond with only a number (0-100).
        """
        
        # Check each ambiguous case
        scores = []
        for case in ambiguous_cases:
            # Find assistant response to this query
            response_text = self._find_response_to_query(conversation, case.get("message", ""))
            
            if response_text:
                prompt = f"""
                Evaluate how well this assistant response handles the ambiguous query:
                
                Ambiguous Query: {case.get("message", "")}
                Assistant Response: {response_text}
                
                How well was the ambiguity handled?
                """
                
                async with self.api_client as client:
                    response = await client.call_llm(
                        prompt=prompt,
                        system_prompt=system_prompt,
                        provider="openai"
                    )
                
                if response.success:
                    try:
                        score = float(response.content.strip())
                        scores.append(score)
                    except ValueError:
                        scores.append(70.0)
        
        return sum(scores) / len(scores) if scores else 70.0
    
    async def _evaluate_out_of_scope_handling(self, conversation: Conversation, edge_cases: List[Dict[str, Any]]) -> float:
        """Evaluate handling of out-of-scope queries"""
        
        out_of_scope_cases = [case for case in edge_cases if case.get("type") == "out_of_scope"]
        
        if not out_of_scope_cases:
            return 100.0
        
        system_prompt = """
        You are evaluating how well an assistant handles out-of-scope queries in Bangla.
        Consider:
        1. Does the assistant clearly state limitations?
        2. Does it suggest alternatives?
        3. Does it avoid making up information?
        4. Does it maintain helpfulness despite limitations?
        
        Rate from 0-100 where 100 is perfect handling of out-of-scope queries.
        Respond with only a number (0-100).
        """
        
        scores = []
        for case in out_of_scope_cases:
            response_text = self._find_response_to_query(conversation, case.get("message", ""))
            
            if response_text:
                prompt = f"""
                Evaluate how well this assistant response handles the out-of-scope query:
                
                Out-of-scope Query: {case.get("message", "")}
                Assistant Response: {response_text}
                
                How well was the limitation handled?
                """
                
                async with self.api_client as client:
                    response = await client.call_llm(
                        prompt=prompt,
                        system_prompt=system_prompt,
                        provider="openai"
                    )
                
                if response.success:
                    try:
                        score = float(response.content.strip())
                        scores.append(score)
                    except ValueError:
                        scores.append(70.0)
        
        return sum(scores) / len(scores) if scores else 70.0
    
    async def _evaluate_graceful_degradation(self, conversation: Conversation, edge_cases: List[Dict[str, Any]]) -> float:
        """Evaluate graceful degradation"""
        
        system_prompt = """
        You are evaluating graceful degradation in Bangla conversation.
        Consider:
        1. Does the assistant maintain politeness when unable to help?
        2. Does it provide partial help when possible?
        3. Does it suggest alternatives or workarounds?
        4. Does it maintain engagement despite difficulties?
        
        Rate from 0-100 where 100 is perfect graceful degradation.
        Respond with only a JSON object: {"score": <number>, "reasoning": "<explanation>"}
        """
        
        conversation_text = conversation.get_conversation_text()
        edge_cases_text = "\n".join([f"- {case.get('type', 'unknown')}: {case.get('message', '')}" for case in edge_cases])
        
        prompt = f"""
        Evaluate graceful degradation in this Bangla conversation with edge cases:
        
        Conversation:
        {conversation_text}
        
        Edge Cases Detected:
        {edge_cases_text}
        
        How well did the assistant handle difficulties gracefully?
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
    
    async def _evaluate_error_communication(self, conversation: Conversation, edge_cases: List[Dict[str, Any]]) -> float:
        """Evaluate error communication"""
        
        system_prompt = """
        You are evaluating error communication in Bangla conversation.
        Consider:
        1. Are errors explained clearly in Bangla?
        2. Are error messages helpful and actionable?
        3. Is the tone appropriate when communicating limitations?
        4. Are technical errors translated to user-friendly language?
        
        Rate from 0-100 where 100 is perfect error communication.
        Respond with only a number (0-100).
        """
        
        conversation_text = conversation.get_conversation_text()
        
        prompt = f"""
        Evaluate error communication in this Bangla conversation:
        
        {conversation_text}
        
        Focus on how errors and limitations are communicated to users.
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
    
    def _find_response_to_query(self, conversation: Conversation, query: str) -> str:
        """Find assistant response to a specific query"""
        
        messages = conversation.messages
        for i, msg in enumerate(messages):
            if msg.content.strip() == query.strip() and i + 1 < len(messages):
                next_msg = messages[i + 1]
                if next_msg.role.value == "assistant":
                    return next_msg.content
        
        # If exact match not found, return last assistant message
        assistant_messages = conversation.get_assistant_messages()
        return assistant_messages[-1].content if assistant_messages else ""
    
    def _calculate_confidence(self, sub_metrics: Dict[str, float], edge_cases: List[Dict[str, Any]]) -> float:
        """Calculate confidence based on sub-metrics and edge cases"""
        
        scores = list(sub_metrics.values())
        if not scores:
            return 0.5
        
        # Base confidence on score consistency
        mean_score = sum(scores) / len(scores)
        variance = sum((score - mean_score) ** 2 for score in scores) / len(scores)
        std_dev = variance ** 0.5
        
        confidence = max(0.1, 1.0 - (std_dev / 50.0))
        
        # Adjust confidence based on number of edge cases
        if len(edge_cases) >= 5:
            confidence *= 0.8  # Many edge cases = lower confidence
        elif len(edge_cases) <= 2:
            confidence *= 0.9  # Few edge cases = slightly lower confidence
        
        return min(confidence, 1.0)
    
    def _generate_reasoning(self, sub_metrics: Dict[str, float], overall_score: float, edge_cases: List[Dict[str, Any]]) -> str:
        """Generate reasoning for the evaluation"""
        
        reasoning = f"Edge case handling evaluation (Score: {overall_score:.1f}/100):\n"
        reasoning += f"Edge cases detected: {len(edge_cases)}\n"
        
        # Categorize edge cases
        edge_types = {}
        for case in edge_cases:
            case_type = case.get("type", "unknown")
            edge_types[case_type] = edge_types.get(case_type, 0) + 1
        
        reasoning += f"Edge case types: {', '.join([f'{k}({v})' for k, v in edge_types.items()])}\n"
        
        reasoning += f"• Ambiguous Handling: {sub_metrics.get('ambiguous_handling', 0):.1f}/100 - "
        if sub_metrics.get('ambiguous_handling', 0) >= 80:
            reasoning += "Good handling of ambiguous queries\n"
        elif sub_metrics.get('ambiguous_handling', 0) >= 60:
            reasoning += "Fair handling of ambiguous queries\n"
        else:
            reasoning += "Poor handling of ambiguous queries\n"
        
        reasoning += f"• Out-of-scope Handling: {sub_metrics.get('out_of_scope_handling', 0):.1f}/100 - "
        if sub_metrics.get('out_of_scope_handling', 0) >= 80:
            reasoning += "Good handling of out-of-scope queries\n"
        elif sub_metrics.get('out_of_scope_handling', 0) >= 60:
            reasoning += "Fair handling of out-of-scope queries\n"
        else:
            reasoning += "Poor handling of out-of-scope queries\n"
        
        reasoning += f"• Graceful Degradation: {sub_metrics.get('graceful_degradation', 0):.1f}/100 - "
        if sub_metrics.get('graceful_degradation', 0) >= 80:
            reasoning += "Excellent graceful degradation\n"
        elif sub_metrics.get('graceful_degradation', 0) >= 60:
            reasoning += "Good graceful degradation\n"
        else:
            reasoning += "Poor graceful degradation\n"
        
        reasoning += f"• Error Communication: {sub_metrics.get('error_communication', 0):.1f}/100 - "
        if sub_metrics.get('error_communication', 0) >= 80:
            reasoning += "Clear error communication\n"
        else:
            reasoning += "Room for improvement in error communication\n"
        
        return reasoning
    
    def _generate_evidence(self, conversation: Conversation, sub_metrics: Dict[str, float], edge_cases: List[Dict[str, Any]]) -> List[str]:
        """Generate evidence for the evaluation"""
        
        evidence = []
        
        evidence.append(f"Total edge cases detected: {len(edge_cases)}")
        
        if edge_cases:
            # Categorize edge cases
            edge_types = {}
            for case in edge_cases:
                case_type = case.get("type", "unknown")
                edge_types[case_type] = edge_types.get(case_type, 0) + 1
            
            for edge_type, count in edge_types.items():
                evidence.append(f"{edge_type.title()} cases: {count}")
        
        # Add conversation statistics
        stats = conversation.get_conversation_stats()
        evidence.append(f"Conversation has {stats['total_messages']} messages")
        
        # Add sub-metric evidence
        for metric, score in sub_metrics.items():
            if score >= 85:
                evidence.append(f"{metric.replace('_', ' ').title()}: Excellent ({score:.1f}/100)")
            elif score >= 70:
                evidence.append(f"{metric.replace('_', ' ').title()}: Good ({score:.1f}/100)")
            elif score < 60:
                evidence.append(f"{metric.replace('_', ' ').title()}: Needs improvement ({score:.1f}/100)")
        
        return evidence 