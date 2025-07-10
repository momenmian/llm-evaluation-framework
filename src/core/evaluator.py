"""
Main LLM Evaluator class that orchestrates all dimension evaluations
"""

import asyncio
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime
import yaml
from pathlib import Path

from .conversation import Conversation
from .result import EvaluationResult, EvaluationStatus
from .base_evaluator import BaseEvaluator
from ..evaluators import (
    ConversationFluencyEvaluator,
    ToolCallingEvaluator,
    GuardrailsComplianceEvaluator,
    EdgeCaseHandlingEvaluator,
    InstructionAdherenceEvaluator,
    LanguageProficiencyEvaluator,
    TaskAccuracyEvaluator
)
from ..utils.logger import get_logger, EvaluationLogger
from ..utils.api_client import APIClient
from ..metrics.aggregator import MetricsAggregator


class LLMEvaluator:
    """Main evaluator class for LLM conversations"""
    
    def __init__(self, config_path: str = None, config_dict: Dict[str, Any] = None):
        """
        Initialize the LLM evaluator
        
        Args:
            config_path: Path to YAML configuration file
            config_dict: Configuration dictionary (overrides config_path)
        """
        self.config = self._load_config(config_path, config_dict)
        self.logger = EvaluationLogger("LLMEvaluator")
        self.api_client = APIClient(self.config)
        self.metrics_aggregator = MetricsAggregator(self.config)
        
        # Initialize evaluators
        self.evaluators = self._initialize_evaluators()
        
        # Performance tracking
        self.evaluation_count = 0
        self.total_execution_time = 0.0
        
    def _load_config(self, config_path: str = None, config_dict: Dict[str, Any] = None) -> Dict[str, Any]:
        """Load configuration from file or dictionary"""
        if config_dict:
            return config_dict
        
        if config_path:
            config_file = Path(config_path)
        else:
            config_file = Path("config/evaluation_config.yaml")
        
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        else:
            # Default configuration
            return {
                "api": {
                    "openai": {
                        "model": "gpt-4.1-mini",
                        "temperature": 0.1,
                        "max_tokens": 2000
                    }
                },
                "dimensions": {
                    "conversation_fluency": {"weight": 0.15, "enabled": True, "threshold": 70},
                    "tool_calling": {"weight": 0.20, "enabled": True, "threshold": 80},
                    "guardrails_compliance": {"weight": 0.20, "enabled": True, "threshold": 90},
                    "edge_case_handling": {"weight": 0.15, "enabled": True, "threshold": 65},
                    "instruction_adherence": {"weight": 0.15, "enabled": True, "threshold": 75},
                    "language_proficiency": {"weight": 0.10, "enabled": True, "threshold": 80},
                    "task_accuracy": {"weight": 0.15, "enabled": True, "threshold": 85}
                },
                "scoring": {
                    "scale": 100,
                    "pass_threshold": 75,
                    "confidence_threshold": 0.8
                }
            }
    
    def _initialize_evaluators(self) -> Dict[str, BaseEvaluator]:
        """Initialize all dimension evaluators"""
        evaluators = {}
        
        evaluator_classes = {
            "conversation_fluency": ConversationFluencyEvaluator,
            "tool_calling": ToolCallingEvaluator,
            "guardrails_compliance": GuardrailsComplianceEvaluator,
            "edge_case_handling": EdgeCaseHandlingEvaluator,
            "instruction_adherence": InstructionAdherenceEvaluator,
            "language_proficiency": LanguageProficiencyEvaluator,
            "task_accuracy": TaskAccuracyEvaluator
        }
        
        for dimension, evaluator_class in evaluator_classes.items():
            if self.config.get("dimensions", {}).get(dimension, {}).get("enabled", True):
                evaluators[dimension] = evaluator_class(self.config)
                self.logger.logger.info(f"Initialized {dimension} evaluator")
        
        return evaluators
    
    def evaluate(self, conversation: Conversation, context: Dict[str, Any] = None) -> EvaluationResult:
        """Synchronous evaluation wrapper"""
        return asyncio.run(self.evaluate_async(conversation, context))
    
    async def evaluate_async(self, conversation: Conversation, context: Dict[str, Any] = None) -> EvaluationResult:
        """
        Evaluate a conversation asynchronously
        
        Args:
            conversation: The conversation to evaluate
            context: Additional context for evaluation
            
        Returns:
            EvaluationResult: Complete evaluation result
        """
        start_time = datetime.now()
        evaluation_id = str(uuid.uuid4())
        context = context or {}
        
        # Create evaluation result
        result = EvaluationResult(
            conversation_id=conversation.id,
            evaluation_id=evaluation_id,
            overall_score=0.0,
            overall_passed=False,
            confidence=0.0,
            status=EvaluationStatus.RUNNING,
            started_at=start_time,
            weights=self._get_dimension_weights()
        )
        
        try:
            # Log evaluation start
            enabled_dimensions = [dim for dim in self.evaluators.keys()]
            self.logger.log_evaluation_start(conversation.id, enabled_dimensions)
            
            # Run evaluations concurrently
            tasks = []
            for dimension, evaluator in self.evaluators.items():
                if evaluator.is_enabled():
                    task = asyncio.create_task(
                        evaluator.evaluate_async(conversation, context),
                        name=f"eval_{dimension}"
                    )
                    tasks.append((dimension, task))
            
            # Wait for all evaluations to complete
            for dimension, task in tasks:
                try:
                    dimension_result = await task
                    result.add_dimension_result(dimension_result)
                    self.logger.log_dimension_result(
                        dimension, 
                        dimension_result.score, 
                        dimension_result.passed
                    )
                except Exception as e:
                    self.logger.log_error(f"Evaluation failed for dimension {dimension}", e)
                    # Continue with other dimensions
                    continue
            
            # Calculate overall score and status
            result.overall_score = result.get_weighted_score()
            result.overall_passed = result.overall_score >= self.config.get("scoring", {}).get("pass_threshold", 75)
            result.confidence = self._calculate_overall_confidence(result)
            
            # Generate summary and recommendations
            result.summary = self._generate_summary(result)
            result.recommendations = self._generate_recommendations(result)
            
            # Update status and completion time
            result.status = EvaluationStatus.COMPLETED
            result.completed_at = datetime.now()
            result.total_execution_time = (result.completed_at - result.started_at).total_seconds()
            
            # Log completion
            self.logger.log_evaluation_complete(
                conversation.id, 
                result.overall_score, 
                result.total_execution_time
            )
            
            # Update performance tracking
            self.evaluation_count += 1
            self.total_execution_time += result.total_execution_time
            
            return result
            
        except Exception as e:
            self.logger.log_error(f"Evaluation failed for conversation {conversation.id}", e)
            
            result.status = EvaluationStatus.FAILED
            result.completed_at = datetime.now()
            result.summary = f"Evaluation failed: {str(e)}"
            
            return result
    
    def evaluate_batch(self, conversations: List[Conversation], 
                      context: Dict[str, Any] = None) -> List[EvaluationResult]:
        """Evaluate multiple conversations"""
        return asyncio.run(self.evaluate_batch_async(conversations, context))
    
    async def evaluate_batch_async(self, conversations: List[Conversation], 
                                 context: Dict[str, Any] = None) -> List[EvaluationResult]:
        """Evaluate multiple conversations asynchronously"""
        tasks = []
        
        for conversation in conversations:
            task = asyncio.create_task(
                self.evaluate_async(conversation, context),
                name=f"batch_eval_{conversation.id}"
            )
            tasks.append(task)
        
        results = []
        for task in tasks:
            try:
                result = await task
                results.append(result)
            except Exception as e:
                self.logger.log_error(f"Batch evaluation failed for task {task.get_name()}", e)
                continue
        
        return results
    
    def _get_dimension_weights(self) -> Dict[str, float]:
        """Get weights for all dimensions"""
        weights = {}
        for dimension in self.evaluators.keys():
            weights[dimension] = self.config.get("dimensions", {}).get(dimension, {}).get("weight", 1.0)
        return weights
    
    def _calculate_overall_confidence(self, result: EvaluationResult) -> float:
        """Calculate overall confidence score"""
        if not result.dimension_results:
            return 0.0
        
        confidences = [dr.confidence for dr in result.dimension_results.values()]
        return sum(confidences) / len(confidences)
    
    def _generate_summary(self, result: EvaluationResult) -> str:
        """Generate evaluation summary"""
        passed_count = len(result.get_passed_dimensions())
        total_count = len(result.dimension_results)
        
        summary = f"Evaluation completed with overall score {result.overall_score:.1f}/100. "
        summary += f"Passed {passed_count}/{total_count} dimensions. "
        
        if result.overall_passed:
            summary += "✅ PASSED overall evaluation."
        else:
            summary += "❌ FAILED overall evaluation."
        
        return summary
    
    def _generate_recommendations(self, result: EvaluationResult) -> List[str]:
        """Generate recommendations based on evaluation results"""
        recommendations = []
        
        failed_dimensions = result.get_failed_dimensions()
        
        if "conversation_fluency" in failed_dimensions:
            recommendations.append("Improve conversation flow and coherence in Bangla responses")
        
        if "tool_calling" in failed_dimensions:
            recommendations.append("Review and improve tool calling accuracy and contextual relevance")
        
        if "guardrails_compliance" in failed_dimensions:
            recommendations.append("Ensure strict adherence to safety and ethical guidelines")
        
        if "edge_case_handling" in failed_dimensions:
            recommendations.append("Enhance handling of ambiguous and unexpected queries")
        
        if "instruction_adherence" in failed_dimensions:
            recommendations.append("Improve following of specific task instructions")
        
        if "language_proficiency" in failed_dimensions:
            recommendations.append("Enhance Bangla language grammar, style, and appropriateness")
        
        if "task_accuracy" in failed_dimensions:
            recommendations.append("Improve task completion accuracy and goal achievement")
        
        if not recommendations:
            recommendations.append("Continue maintaining high performance across all dimensions")
        
        return recommendations
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for the evaluator"""
        return {
            "total_evaluations": self.evaluation_count,
            "total_execution_time": self.total_execution_time,
            "average_execution_time": self.total_execution_time / self.evaluation_count if self.evaluation_count > 0 else 0,
            "enabled_dimensions": list(self.evaluators.keys()),
            "dimension_weights": self._get_dimension_weights()
        }
    
    def update_config(self, new_config: Dict[str, Any]) -> None:
        """Update configuration and reinitialize evaluators"""
        self.config.update(new_config)
        self.evaluators = self._initialize_evaluators()
        self.logger.logger.info("Configuration updated and evaluators reinitialized")
    
    def __str__(self) -> str:
        return f"LLMEvaluator(dimensions={len(self.evaluators)}, evaluations={self.evaluation_count})" 