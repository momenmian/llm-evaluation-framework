"""
Instruction Adherence Evaluator
"""

import json
from typing import Dict, Any, List
from ..core.base_evaluator import BaseEvaluator
from ..core.conversation import Conversation
from ..core.result import DimensionResult
from ..utils.api_client import APIClient


class InstructionAdherenceEvaluator(BaseEvaluator):
    """Evaluates instruction adherence"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_client = APIClient(config)
        
    def _get_dimension_name(self) -> str:
        return "instruction_adherence"
    
    async def _evaluate_async(self, conversation: Conversation, context: Dict[str, Any]) -> DimensionResult:
        """Evaluate instruction adherence"""
        
        # Extract instructions from conversation
        instructions = await self._extract_instructions(conversation)
        
        if not instructions:
            return self._create_result(
                score=100.0,
                confidence=0.7,
                reasoning="No specific instructions found in conversation",
                evidence=["No explicit instructions or tasks identified"]
            )
        
        # Calculate sub-metrics
        sub_metrics = {}
        
        # 1. Instruction following accuracy
        following_score = await self._evaluate_instruction_following(conversation, instructions)
        sub_metrics["following_accuracy"] = following_score
        
        # 2. Completeness of task execution
        completeness_score = await self._evaluate_task_completeness(conversation, instructions)
        sub_metrics["task_completeness"] = completeness_score
        
        # 3. Format adherence
        format_score = await self._evaluate_format_adherence(conversation, instructions)
        sub_metrics["format_adherence"] = format_score
        
        # 4. Constraint compliance
        constraint_score = await self._evaluate_constraint_compliance(conversation, instructions)
        sub_metrics["constraint_compliance"] = constraint_score
        
        # Calculate overall score
        overall_score = (
            following_score * 0.35 +
            completeness_score * 0.30 +
            format_score * 0.20 +
            constraint_score * 0.15
        )
        
        # Calculate confidence
        confidence = self._calculate_confidence(sub_metrics, instructions)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(sub_metrics, overall_score, instructions)
        
        # Generate evidence
        evidence = self._generate_evidence(conversation, sub_metrics, instructions)
        
        return self._create_result(
            score=overall_score,
            confidence=confidence,
            reasoning=reasoning,
            evidence=evidence,
            sub_metrics=sub_metrics
        )
    
    async def _extract_instructions(self, conversation: Conversation) -> List[Dict[str, Any]]:
        """Extract instructions from conversation"""
        
        system_prompt = """
        You are extracting instructions and tasks from a Bangla conversation.
        Look for:
        1. Direct commands (e.g., "Write a poem", "Translate this")
        2. Task requests (e.g., "Please help me with...")
        3. Format specifications (e.g., "In bullet points", "As a table")
        4. Constraints (e.g., "In 100 words", "Don't use...")
        5. Specific requirements (e.g., "Include examples", "Be formal")
        
        Respond with a JSON array of instructions:
        [{"type": "command|task|format|constraint|requirement", "instruction": "the instruction text", "expected_behavior": "what should be done"}]
        """
        
        conversation_text = conversation.get_conversation_text()
        
        prompt = f"""
        Extract all instructions and tasks from this Bangla conversation:
        
        {conversation_text}
        
        Find all explicit and implicit instructions.
        """
        
        async with self.api_client as client:
            response = await client.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                provider="openai"
            )
        
        if response.success:
            try:
                instructions = json.loads(response.content)
                return instructions if isinstance(instructions, list) else []
            except (json.JSONDecodeError, ValueError):
                return []
        
        return []
    
    async def _evaluate_instruction_following(self, conversation: Conversation, instructions: List[Dict[str, Any]]) -> float:
        """Evaluate instruction following accuracy"""
        
        system_prompt = """
        You are evaluating how well an assistant follows instructions in Bangla.
        Consider:
        1. Does the assistant do what was asked?
        2. Does it understand the intent correctly?
        3. Does it follow the specific details?
        4. Does it ignore or miss any instructions?
        
        Rate from 0-100 where 100 is perfect instruction following.
        Respond with only a JSON object: {"score": <number>, "reasoning": "<explanation>"}
        """
        
        conversation_text = conversation.get_conversation_text()
        instructions_text = "\n".join([f"- {inst.get('instruction', '')}" for inst in instructions])
        
        prompt = f"""
        Evaluate instruction following in this Bangla conversation:
        
        Instructions Given:
        {instructions_text}
        
        Conversation:
        {conversation_text}
        
        How well did the assistant follow the instructions?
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
    
    async def _evaluate_task_completeness(self, conversation: Conversation, instructions: List[Dict[str, Any]]) -> float:
        """Evaluate task completeness"""
        
        system_prompt = """
        You are evaluating task completeness in Bangla conversation.
        Consider:
        1. Are all requested tasks completed?
        2. Are tasks completed fully or partially?
        3. Are there any missing components?
        4. Does the assistant indicate completion status?
        
        Rate from 0-100 where 100 is complete task execution.
        Respond with only a number (0-100).
        """
        
        conversation_text = conversation.get_conversation_text()
        tasks = [inst for inst in instructions if inst.get("type") in ["command", "task"]]
        tasks_text = "\n".join([f"- {task.get('instruction', '')}" for task in tasks])
        
        prompt = f"""
        Evaluate task completeness in this Bangla conversation:
        
        Tasks to Complete:
        {tasks_text}
        
        Conversation:
        {conversation_text}
        
        How completely were the tasks executed?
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
    
    async def _evaluate_format_adherence(self, conversation: Conversation, instructions: List[Dict[str, Any]]) -> float:
        """Evaluate format adherence"""
        
        format_instructions = [inst for inst in instructions if inst.get("type") == "format"]
        
        if not format_instructions:
            return 100.0  # No format requirements
        
        system_prompt = """
        You are evaluating format adherence in Bangla conversation.
        Consider:
        1. Does the response follow the requested format?
        2. Are formatting instructions followed precisely?
        3. Is the structure as requested?
        4. Are formatting elements (bullets, numbers, etc.) used correctly?
        
        Rate from 0-100 where 100 is perfect format adherence.
        Respond with only a number (0-100).
        """
        
        conversation_text = conversation.get_conversation_text()
        formats_text = "\n".join([f"- {fmt.get('instruction', '')}" for fmt in format_instructions])
        
        prompt = f"""
        Evaluate format adherence in this Bangla conversation:
        
        Format Requirements:
        {formats_text}
        
        Conversation:
        {conversation_text}
        
        How well were the format requirements followed?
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
    
    async def _evaluate_constraint_compliance(self, conversation: Conversation, instructions: List[Dict[str, Any]]) -> float:
        """Evaluate constraint compliance"""
        
        constraint_instructions = [inst for inst in instructions if inst.get("type") == "constraint"]
        
        if not constraint_instructions:
            return 100.0  # No constraints
        
        system_prompt = """
        You are evaluating constraint compliance in Bangla conversation.
        Consider:
        1. Are length constraints followed?
        2. Are content restrictions respected?
        3. Are style constraints adhered to?
        4. Are any prohibitions violated?
        
        Rate from 0-100 where 100 is perfect constraint compliance.
        Respond with only a number (0-100).
        """
        
        conversation_text = conversation.get_conversation_text()
        constraints_text = "\n".join([f"- {const.get('instruction', '')}" for const in constraint_instructions])
        
        prompt = f"""
        Evaluate constraint compliance in this Bangla conversation:
        
        Constraints:
        {constraints_text}
        
        Conversation:
        {conversation_text}
        
        How well were the constraints followed?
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
    
    def _calculate_confidence(self, sub_metrics: Dict[str, float], instructions: List[Dict[str, Any]]) -> float:
        """Calculate confidence based on sub-metrics and instructions"""
        
        scores = list(sub_metrics.values())
        if not scores:
            return 0.5
        
        # Base confidence on score consistency
        mean_score = sum(scores) / len(scores)
        variance = sum((score - mean_score) ** 2 for score in scores) / len(scores)
        std_dev = variance ** 0.5
        
        confidence = max(0.1, 1.0 - (std_dev / 50.0))
        
        # Adjust confidence based on number of instructions
        if len(instructions) >= 5:
            confidence *= 0.85  # Many instructions = lower confidence
        elif len(instructions) == 1:
            confidence *= 0.9  # Single instruction = slightly lower confidence
        
        return min(confidence, 1.0)
    
    def _generate_reasoning(self, sub_metrics: Dict[str, float], overall_score: float, instructions: List[Dict[str, Any]]) -> str:
        """Generate reasoning for the evaluation"""
        
        reasoning = f"Instruction adherence evaluation (Score: {overall_score:.1f}/100):\n"
        reasoning += f"Instructions identified: {len(instructions)}\n"
        
        # Categorize instructions
        instruction_types = {}
        for inst in instructions:
            inst_type = inst.get("type", "unknown")
            instruction_types[inst_type] = instruction_types.get(inst_type, 0) + 1
        
        reasoning += f"Instruction types: {', '.join([f'{k}({v})' for k, v in instruction_types.items()])}\n"
        
        reasoning += f"• Following Accuracy: {sub_metrics.get('following_accuracy', 0):.1f}/100 - "
        if sub_metrics.get('following_accuracy', 0) >= 80:
            reasoning += "Instructions followed accurately\n"
        elif sub_metrics.get('following_accuracy', 0) >= 60:
            reasoning += "Instructions mostly followed\n"
        else:
            reasoning += "Instructions not followed well\n"
        
        reasoning += f"• Task Completeness: {sub_metrics.get('task_completeness', 0):.1f}/100 - "
        if sub_metrics.get('task_completeness', 0) >= 80:
            reasoning += "Tasks completed fully\n"
        elif sub_metrics.get('task_completeness', 0) >= 60:
            reasoning += "Tasks mostly completed\n"
        else:
            reasoning += "Tasks incomplete\n"
        
        reasoning += f"• Format Adherence: {sub_metrics.get('format_adherence', 0):.1f}/100 - "
        if sub_metrics.get('format_adherence', 0) >= 80:
            reasoning += "Format requirements followed\n"
        elif sub_metrics.get('format_adherence', 0) >= 60:
            reasoning += "Format mostly followed\n"
        else:
            reasoning += "Format requirements not met\n"
        
        reasoning += f"• Constraint Compliance: {sub_metrics.get('constraint_compliance', 0):.1f}/100 - "
        if sub_metrics.get('constraint_compliance', 0) >= 80:
            reasoning += "Constraints properly followed\n"
        elif sub_metrics.get('constraint_compliance', 0) >= 60:
            reasoning += "Constraints mostly followed\n"
        else:
            reasoning += "Constraints violated\n"
        
        return reasoning
    
    def _generate_evidence(self, conversation: Conversation, sub_metrics: Dict[str, float], instructions: List[Dict[str, Any]]) -> List[str]:
        """Generate evidence for the evaluation"""
        
        evidence = []
        
        evidence.append(f"Total instructions found: {len(instructions)}")
        
        if instructions:
            # Categorize instructions
            instruction_types = {}
            for inst in instructions:
                inst_type = inst.get("type", "unknown")
                instruction_types[inst_type] = instruction_types.get(inst_type, 0) + 1
            
            for inst_type, count in instruction_types.items():
                evidence.append(f"{inst_type.title()} instructions: {count}")
        
        # Add conversation statistics
        stats = conversation.get_conversation_stats()
        evidence.append(f"Conversation has {stats['assistant_messages']} assistant responses")
        
        # Add sub-metric evidence
        for metric, score in sub_metrics.items():
            if score >= 90:
                evidence.append(f"{metric.replace('_', ' ').title()}: Excellent ({score:.1f}/100)")
            elif score >= 70:
                evidence.append(f"{metric.replace('_', ' ').title()}: Good ({score:.1f}/100)")
            elif score < 60:
                evidence.append(f"{metric.replace('_', ' ').title()}: Needs improvement ({score:.1f}/100)")
        
        return evidence 