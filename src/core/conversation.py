"""
Conversation data model for LLM evaluation framework
"""

from typing import List, Dict, Any, Optional, Union
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class MessageRole(str, Enum):
    """Message roles in a conversation"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


class Message(BaseModel):
    """Individual message in a conversation"""
    role: MessageRole
    content: str
    timestamp: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    def __str__(self) -> str:
        return f"{self.role.value}: {self.content[:100]}..."


class ToolCall(BaseModel):
    """Tool call information"""
    name: str
    arguments: Dict[str, Any]
    result: Optional[Any] = None
    timestamp: Optional[datetime] = None
    success: bool = True
    error_message: Optional[str] = None


class Conversation(BaseModel):
    """Complete conversation with metadata"""
    id: str
    messages: List[Message] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    tool_calls: List[ToolCall] = Field(default_factory=list)
    language: str = "bangla"
    created_at: datetime = Field(default_factory=datetime.now)
    
    # Conversation context
    topic: Optional[str] = None
    expected_task: Optional[str] = None
    user_intent: Optional[str] = None
    difficulty_level: Optional[str] = None  # easy, medium, hard
    
    # Evaluation context
    ground_truth: Optional[Dict[str, Any]] = None
    expected_outcome: Optional[str] = None
    evaluation_notes: Optional[str] = None

    def get_user_messages(self) -> List[Message]:
        """Get all user messages"""
        return [msg for msg in self.messages if msg.role == MessageRole.USER]
    
    def get_assistant_messages(self) -> List[Message]:
        """Get all assistant messages"""
        return [msg for msg in self.messages if msg.role == MessageRole.ASSISTANT]
    
    def get_conversation_text(self) -> str:
        """Get full conversation as text"""
        return "\n".join([f"{msg.role.value}: {msg.content}" for msg in self.messages])
    
    def get_last_assistant_message(self) -> Optional[Message]:
        """Get the last assistant message"""
        assistant_messages = self.get_assistant_messages()
        return assistant_messages[-1] if assistant_messages else None
    
    def add_message(self, role: MessageRole, content: str, metadata: Dict[str, Any] = None) -> None:
        """Add a new message to the conversation"""
        message = Message(
            role=role,
            content=content,
            timestamp=datetime.now(),
            metadata=metadata or {}
        )
        self.messages.append(message)
    
    def add_tool_call(self, name: str, arguments: Dict[str, Any], result: Any = None, 
                     success: bool = True, error_message: Optional[str] = None) -> None:
        """Add a tool call to the conversation"""
        tool_call = ToolCall(
            name=name,
            arguments=arguments,
            result=result,
            timestamp=datetime.now(),
            success=success,
            error_message=error_message
        )
        self.tool_calls.append(tool_call)
    
    def get_conversation_stats(self) -> Dict[str, Any]:
        """Get basic conversation statistics"""
        return {
            "total_messages": len(self.messages),
            "user_messages": len(self.get_user_messages()),
            "assistant_messages": len(self.get_assistant_messages()),
            "tool_calls": len(self.tool_calls),
            "successful_tool_calls": len([tc for tc in self.tool_calls if tc.success]),
            "conversation_length": len(self.get_conversation_text()),
            "duration": (datetime.now() - self.created_at).total_seconds() if self.created_at else 0
        }
    
    def __str__(self) -> str:
        return f"Conversation(id={self.id}, messages={len(self.messages)}, language={self.language})" 