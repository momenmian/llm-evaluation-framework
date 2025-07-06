"""
Logging utility for the LLM evaluation framework
"""

import logging
import sys
from typing import Optional
from pathlib import Path
from datetime import datetime


def setup_logging(log_level: str = "INFO", log_file: Optional[str] = None) -> None:
    """Setup logging configuration"""
    # Create logs directory if it doesn't exist
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Configure logging format
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Configure handlers
    handlers = [logging.StreamHandler(sys.stdout)]
    if log_file:
        handlers.append(logging.FileHandler(log_file))
    
    # Setup logging
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
        handlers=handlers
    )


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance"""
    return logging.getLogger(name)


class EvaluationLogger:
    """Specialized logger for evaluation framework"""
    
    def __init__(self, name: str, log_file: Optional[str] = None):
        self.logger = get_logger(name)
        self.log_file = log_file
        
    def log_evaluation_start(self, conversation_id: str, dimensions: list) -> None:
        """Log evaluation start"""
        self.logger.info(f"Starting evaluation for conversation {conversation_id}")
        self.logger.info(f"Dimensions to evaluate: {', '.join(dimensions)}")
        
    def log_evaluation_complete(self, conversation_id: str, overall_score: float, 
                              execution_time: float) -> None:
        """Log evaluation completion"""
        self.logger.info(f"Completed evaluation for conversation {conversation_id}")
        self.logger.info(f"Overall score: {overall_score:.1f}/100")
        self.logger.info(f"Execution time: {execution_time:.2f}s")
        
    def log_dimension_result(self, dimension: str, score: float, passed: bool) -> None:
        """Log dimension result"""
        status = "PASS" if passed else "FAIL"
        self.logger.info(f"Dimension '{dimension}': {score:.1f}/100 ({status})")
        
    def log_error(self, message: str, exception: Exception = None) -> None:
        """Log error with optional exception"""
        self.logger.error(message)
        if exception:
            self.logger.exception(exception)
    
    def log_api_call(self, model: str, tokens_used: int, response_time: float) -> None:
        """Log API call details"""
        self.logger.debug(f"API call - Model: {model}, Tokens: {tokens_used}, Time: {response_time:.2f}s")
    
    def log_performance_metrics(self, metrics: dict) -> None:
        """Log performance metrics"""
        self.logger.info("Performance Metrics:")
        for metric, value in metrics.items():
            self.logger.info(f"  {metric}: {value}") 