"""
LLM Evaluation Framework for Bangla Language Conversational Agents
================================================================

A comprehensive evaluation framework designed specifically for assessing
the performance of Bangla-language conversational agents across multiple
dimensions including fluency, tool calling, guardrails compliance, and more.

Author: LLM Judge Framework Team
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "LLM Judge Framework Team"

from .core.evaluator import LLMEvaluator
from .core.conversation import Conversation
from .core.result import EvaluationResult
from .metrics.aggregator import MetricsAggregator

__all__ = [
    "LLMEvaluator",
    "Conversation", 
    "EvaluationResult",
    "MetricsAggregator"
] 