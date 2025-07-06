"""
Base evaluator class for all dimension evaluators
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import time
import asyncio
from datetime import datetime

from .conversation import Conversation
from .result import DimensionResult
from ..utils.logger import get_logger


class BaseEvaluator(ABC):
    """Abstract base class for all dimension evaluators"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = get_logger(self.__class__.__name__)
        self.dimension_name = self._get_dimension_name()
        
    @abstractmethod
    def _get_dimension_name(self) -> str:
        """Get the dimension name for this evaluator"""
        pass
    
    @abstractmethod
    async def _evaluate_async(self, conversation: Conversation, context: Dict[str, Any]) -> DimensionResult:
        """Async evaluation implementation (to be overridden by subclasses)"""
        pass
    
    def evaluate(self, conversation: Conversation, context: Dict[str, Any] = None) -> DimensionResult:
        """Synchronous evaluation wrapper"""
        return asyncio.run(self.evaluate_async(conversation, context))
    
    async def evaluate_async(self, conversation: Conversation, context: Dict[str, Any] = None) -> DimensionResult:
        """Asynchronous evaluation with timing and error handling"""
        start_time = time.time()
        context = context or {}
        
        try:
            self.logger.info(f"Starting evaluation for dimension: {self.dimension_name}")
            
            # Pre-evaluation validation
            self._validate_conversation(conversation)
            
            # Run the actual evaluation
            result = await self._evaluate_async(conversation, context)
            
            # Post-evaluation validation
            self._validate_result(result)
            
            # Set execution time
            result.execution_time = time.time() - start_time
            
            self.logger.info(f"Completed evaluation for {self.dimension_name}: {result.score:.1f}/100")
            return result
            
        except Exception as e:
            self.logger.error(f"Evaluation failed for {self.dimension_name}: {str(e)}")
            return self._create_error_result(str(e), time.time() - start_time)
    
    def _validate_conversation(self, conversation: Conversation) -> None:
        """Validate conversation input"""
        if not conversation.messages:
            raise ValueError("Conversation must have at least one message")
        
        if not conversation.id:
            raise ValueError("Conversation must have an ID")
    
    def _validate_result(self, result: DimensionResult) -> None:
        """Validate evaluation result"""
        if not isinstance(result, DimensionResult):
            raise ValueError("Result must be a DimensionResult instance")
        
        if result.dimension != self.dimension_name:
            raise ValueError(f"Result dimension mismatch: expected {self.dimension_name}, got {result.dimension}")
        
        if not (0 <= result.score <= 100):
            raise ValueError(f"Score must be between 0 and 100, got {result.score}")
        
        if not (0 <= result.confidence <= 1):
            raise ValueError(f"Confidence must be between 0 and 1, got {result.confidence}")
    
    def _create_error_result(self, error_message: str, execution_time: float) -> DimensionResult:
        """Create an error result when evaluation fails"""
        return DimensionResult(
            dimension=self.dimension_name,
            score=0.0,
            confidence=0.0,
            threshold=self.config.get("threshold", 75),
            passed=False,
            reasoning=f"Evaluation failed: {error_message}",
            evidence=[],
            execution_time=execution_time
        )
    
    def get_dimension_config(self) -> Dict[str, Any]:
        """Get configuration for this dimension"""
        return self.config.get("dimensions", {}).get(self.dimension_name, {})
    
    def is_enabled(self) -> bool:
        """Check if this dimension is enabled"""
        return self.get_dimension_config().get("enabled", True)
    
    def get_threshold(self) -> float:
        """Get the passing threshold for this dimension"""
        return self.get_dimension_config().get("threshold", 75)
    
    def get_weight(self) -> float:
        """Get the weight for this dimension"""
        return self.get_dimension_config().get("weight", 1.0)
    
    def _calculate_passed(self, score: float, threshold: float = None) -> bool:
        """Calculate if the score passes the threshold"""
        if threshold is None:
            threshold = self.get_threshold()
        return score >= threshold
    
    def _create_result(self, score: float, confidence: float, reasoning: str = None, 
                      evidence: list = None, sub_metrics: Dict[str, float] = None,
                      tokens_used: int = None, llm_model_used: str = None) -> DimensionResult:
        """Helper method to create a DimensionResult"""
        threshold = self.get_threshold()
        
        return DimensionResult(
            dimension=self.dimension_name,
            score=score,
            confidence=confidence,
            threshold=threshold,
            passed=self._calculate_passed(score, threshold),
            reasoning=reasoning,
            evidence=evidence or [],
            sub_metrics=sub_metrics or {},
            tokens_used=tokens_used,
            llm_model_used=llm_model_used
        )
    
    def __str__(self) -> str:
        return f"{self.__class__.__name__}(dimension={self.dimension_name})" 