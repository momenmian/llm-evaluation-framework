"""
Simple data models for LLM evaluation framework
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from datetime import datetime


class Message(BaseModel):
    """Single message in a conversation"""
    role: str  # "user" or "assistant" 
    content: str
    timestamp: Optional[datetime] = None


class ToolCall(BaseModel):
    """Tool call information"""
    name: str
    arguments: Dict[str, Any]
    result: Optional[Any] = None
    success: bool = True


class Conversation(BaseModel):
    """Complete conversation with metadata"""
    id: str
    messages: List[Message]
    tool_calls: List[ToolCall] = []
    language: str = "bangla"
    topic: Optional[str] = None
    expected_task: Optional[str] = None
    difficulty: str = "medium"  # easy, medium, hard


class DimensionResult(BaseModel):
    """Result for a single evaluation dimension"""
    name: str
    score: float  # 0-100
    passed: bool
    reasoning: str
    details: Dict[str, Any] = {}


class EvaluationResult(BaseModel):
    """Complete evaluation result"""
    conversation_id: str
    overall_score: float
    overall_passed: bool
    dimension_results: List[DimensionResult]
    summary: str
    recommendations: List[str] = []
    execution_time: float = 0.0
    timestamp: datetime = datetime.now()
    
    def get_dimension_score(self, dimension_name: str) -> Optional[float]:
        """Get score for a specific dimension"""
        for result in self.dimension_results:
            if result.name == dimension_name:
                return result.score
        return None 