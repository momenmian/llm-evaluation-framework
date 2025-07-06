"""
Dimension Scorer for individual evaluation scoring
"""

from typing import Dict, Any, List, Optional, Tuple
from ..core.result import DimensionResult


class DimensionScorer:
    """Handles scoring logic for individual dimensions"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
    def calculate_weighted_score(self, dimension_results: Dict[str, DimensionResult], 
                                weights: Dict[str, float]) -> float:
        """Calculate weighted average score across dimensions"""
        
        if not dimension_results or not weights:
            return 0.0
        
        total_weight = 0.0
        weighted_sum = 0.0
        
        for dimension, result in dimension_results.items():
            weight = weights.get(dimension, 0.0)
            weighted_sum += result.score * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def calculate_confidence_score(self, dimension_results: Dict[str, DimensionResult]) -> float:
        """Calculate overall confidence score"""
        
        if not dimension_results:
            return 0.0
        
        confidences = [result.confidence for result in dimension_results.values()]
        return sum(confidences) / len(confidences)
    
    def determine_pass_status(self, overall_score: float, dimension_results: Dict[str, DimensionResult],
                            pass_threshold: float = None) -> bool:
        """Determine if evaluation passes based on scores and thresholds"""
        
        if pass_threshold is None:
            pass_threshold = self.config.get("scoring", {}).get("pass_threshold", 75)
        
        # Check overall score
        if overall_score < pass_threshold:
            return False
        
        # Check critical dimensions (can be configured)
        critical_dimensions = self.config.get("scoring", {}).get("critical_dimensions", [])
        
        for dimension in critical_dimensions:
            if dimension in dimension_results:
                result = dimension_results[dimension]
                if not result.passed:
                    return False
        
        return True
    
    def calculate_sub_scores(self, sub_metrics: Dict[str, float], weights: Dict[str, float] = None) -> float:
        """Calculate score from sub-metrics with optional weights"""
        
        if not sub_metrics:
            return 0.0
        
        if weights is None:
            # Equal weights
            return sum(sub_metrics.values()) / len(sub_metrics)
        
        # Weighted average
        total_weight = 0.0
        weighted_sum = 0.0
        
        for metric, score in sub_metrics.items():
            weight = weights.get(metric, 1.0)
            weighted_sum += score * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def normalize_score(self, raw_score: float, min_score: float = 0, max_score: float = 100) -> float:
        """Normalize score to a specified range"""
        
        if max_score <= min_score:
            raise ValueError("max_score must be greater than min_score")
        
        # Clamp to range
        clamped_score = max(min_score, min(max_score, raw_score))
        
        # Normalize to 0-100 scale
        normalized = ((clamped_score - min_score) / (max_score - min_score)) * 100
        
        return normalized
    
    def apply_penalties(self, base_score: float, penalties: List[Dict[str, Any]]) -> float:
        """Apply penalties to base score"""
        
        final_score = base_score
        
        for penalty in penalties:
            penalty_type = penalty.get("type", "absolute")
            penalty_value = penalty.get("value", 0)
            condition = penalty.get("condition", True)
            
            if not condition:
                continue
            
            if penalty_type == "absolute":
                final_score -= penalty_value
            elif penalty_type == "percentage":
                final_score *= (1 - penalty_value / 100)
            elif penalty_type == "multiplicative":
                final_score *= penalty_value
        
        return max(0, final_score)  # Ensure score doesn't go below 0
    
    def apply_bonuses(self, base_score: float, bonuses: List[Dict[str, Any]]) -> float:
        """Apply bonuses to base score"""
        
        final_score = base_score
        
        for bonus in bonuses:
            bonus_type = bonus.get("type", "absolute")
            bonus_value = bonus.get("value", 0)
            condition = bonus.get("condition", True)
            max_score = bonus.get("max_score", 100)
            
            if not condition:
                continue
            
            if bonus_type == "absolute":
                final_score += bonus_value
            elif bonus_type == "percentage":
                final_score *= (1 + bonus_value / 100)
            elif bonus_type == "multiplicative":
                final_score *= bonus_value
        
        return min(max_score, final_score)  # Ensure score doesn't exceed maximum
    
    def calculate_percentile_rank(self, score: float, score_distribution: List[float]) -> float:
        """Calculate percentile rank of a score within a distribution"""
        
        if not score_distribution:
            return 50.0  # Default to 50th percentile
        
        sorted_scores = sorted(score_distribution)
        
        # Count scores less than the given score
        count_below = sum(1 for s in sorted_scores if s < score)
        
        # Count scores equal to the given score
        count_equal = sum(1 for s in sorted_scores if s == score)
        
        # Calculate percentile rank
        percentile = (count_below + 0.5 * count_equal) / len(sorted_scores) * 100
        
        return percentile
    
    def generate_score_explanation(self, result: DimensionResult) -> str:
        """Generate detailed explanation for a dimension score"""
        
        explanation = f"Score Breakdown for {result.dimension}:\n"
        explanation += f"Final Score: {result.score:.1f}/100\n"
        explanation += f"Threshold: {result.threshold:.1f}/100\n"
        explanation += f"Status: {'PASS' if result.passed else 'FAIL'}\n"
        explanation += f"Confidence: {result.confidence:.1%}\n"
        
        if result.sub_metrics:
            explanation += "\nSub-metrics:\n"
            for metric, value in result.sub_metrics.items():
                explanation += f"  • {metric.replace('_', ' ').title()}: {value:.1f}\n"
        
        if result.reasoning:
            explanation += f"\nReasoning:\n{result.reasoning}\n"
        
        if result.evidence:
            explanation += f"\nEvidence:\n"
            for evidence in result.evidence:
                explanation += f"  • {evidence}\n"
        
        return explanation
    
    def compare_scores(self, score1: float, score2: float, tolerance: float = 1.0) -> str:
        """Compare two scores and return comparison result"""
        
        diff = abs(score1 - score2)
        
        if diff <= tolerance:
            return "equivalent"
        elif score1 > score2:
            return "higher"
        else:
            return "lower"
    
    def calculate_improvement_needed(self, current_score: float, target_score: float,
                                   current_weights: Dict[str, float] = None) -> Dict[str, float]:
        """Calculate how much improvement is needed in each area to reach target"""
        
        if current_score >= target_score:
            return {}  # No improvement needed
        
        improvement_needed = target_score - current_score
        
        if current_weights is None:
            # Assume equal distribution of improvement needed
            num_dimensions = len(current_weights) if current_weights else 1
            return {"overall": improvement_needed / num_dimensions}
        
        # Distribute improvement based on weights
        improvements = {}
        for dimension, weight in current_weights.items():
            improvements[dimension] = improvement_needed * weight
        
        return improvements
    
    def validate_score_range(self, score: float, min_val: float = 0, max_val: float = 100) -> bool:
        """Validate that score is within acceptable range"""
        
        return min_val <= score <= max_val
    
    def round_score(self, score: float, decimal_places: int = 1) -> float:
        """Round score to specified decimal places"""
        
        return round(score, decimal_places) 