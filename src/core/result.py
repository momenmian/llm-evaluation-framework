"""
Evaluation result data models
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class EvaluationStatus(str, Enum):
    """Evaluation status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class DimensionResult(BaseModel):
    """Result for a single evaluation dimension"""
    dimension: str
    score: float = Field(ge=0, le=100)
    confidence: float = Field(ge=0, le=1)
    threshold: float = Field(ge=0, le=100)
    passed: bool
    
    # Detailed breakdown
    sub_metrics: Dict[str, float] = Field(default_factory=dict)
    reasoning: Optional[str] = None
    evidence: List[str] = Field(default_factory=list)
    
    # Execution metadata
    execution_time: float = 0.0
    llm_model_used: Optional[str] = None
    tokens_used: Optional[int] = None
    
    def __str__(self) -> str:
        status = "PASS" if self.passed else "FAIL"
        return f"{self.dimension}: {self.score:.1f}/100 ({status})"


class EvaluationResult(BaseModel):
    """Complete evaluation result for a conversation"""
    conversation_id: str
    overall_score: float = Field(ge=0, le=100)
    overall_passed: bool
    confidence: float = Field(ge=0, le=1)
    
    # Dimension results
    dimension_results: Dict[str, DimensionResult] = Field(default_factory=dict)
    
    # Metadata
    evaluation_id: str
    status: EvaluationStatus = EvaluationStatus.PENDING
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Configuration used
    config_version: Optional[str] = None
    weights: Dict[str, float] = Field(default_factory=dict)
    
    # Summary
    summary: Optional[str] = None
    recommendations: List[str] = Field(default_factory=list)
    
    # Performance metrics
    total_execution_time: float = 0.0
    total_tokens_used: int = 0
    api_calls_made: int = 0
    
    def add_dimension_result(self, result: DimensionResult) -> None:
        """Add a dimension result"""
        self.dimension_results[result.dimension] = result
        
        # Update totals
        self.total_execution_time += result.execution_time
        if result.tokens_used:
            self.total_tokens_used += result.tokens_used
    
    def get_passed_dimensions(self) -> List[str]:
        """Get list of dimensions that passed"""
        return [dim for dim, result in self.dimension_results.items() if result.passed]
    
    def get_failed_dimensions(self) -> List[str]:
        """Get list of dimensions that failed"""
        return [dim for dim, result in self.dimension_results.items() if not result.passed]
    
    def get_dimension_scores(self) -> Dict[str, float]:
        """Get scores for all dimensions"""
        return {dim: result.score for dim, result in self.dimension_results.items()}
    
    def get_weighted_score(self) -> float:
        """Calculate weighted average score"""
        if not self.dimension_results or not self.weights:
            return 0.0
        
        total_weight = 0.0
        weighted_sum = 0.0
        
        for dim, result in self.dimension_results.items():
            weight = self.weights.get(dim, 0.0)
            weighted_sum += result.score * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """Get summary statistics"""
        return {
            "total_dimensions": len(self.dimension_results),
            "passed_dimensions": len(self.get_passed_dimensions()),
            "failed_dimensions": len(self.get_failed_dimensions()),
            "overall_score": self.overall_score,
            "overall_passed": self.overall_passed,
            "confidence": self.confidence,
            "execution_time": self.total_execution_time,
            "tokens_used": self.total_tokens_used,
            "api_calls": self.api_calls_made
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "conversation_id": self.conversation_id,
            "evaluation_id": self.evaluation_id,
            "overall_score": self.overall_score,
            "overall_passed": self.overall_passed,
            "confidence": self.confidence,
            "status": self.status.value,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "dimension_results": {
                dim: {
                    "score": result.score,
                    "passed": result.passed,
                    "confidence": result.confidence,
                    "reasoning": result.reasoning
                }
                for dim, result in self.dimension_results.items()
            },
            "summary": self.summary,
            "recommendations": self.recommendations,
            "performance": {
                "execution_time": self.total_execution_time,
                "tokens_used": self.total_tokens_used,
                "api_calls": self.api_calls_made
            }
        }
    
    def __str__(self) -> str:
        status = "PASS" if self.overall_passed else "FAIL"
        return f"EvaluationResult(score={self.overall_score:.1f}/100, status={status}, dimensions={len(self.dimension_results)})" 