"""
Metrics Aggregator for combining and analyzing evaluation results
"""

from typing import Dict, Any, List, Optional
import json
from datetime import datetime
from ..core.result import EvaluationResult, DimensionResult


class MetricsAggregator:
    """Aggregates and analyzes evaluation metrics"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
    def aggregate_results(self, results: List[EvaluationResult]) -> Dict[str, Any]:
        """Aggregate multiple evaluation results"""
        
        if not results:
            return {
                "summary": "No results to aggregate",
                "total_evaluations": 0,
                "overall_statistics": {},
                "dimension_statistics": {},
                "trends": {}
            }
        
        # Calculate overall statistics
        overall_stats = self._calculate_overall_statistics(results)
        
        # Calculate dimension-wise statistics
        dimension_stats = self._calculate_dimension_statistics(results)
        
        # Analyze trends
        trends = self._analyze_trends(results)
        
        # Generate summary
        summary = self._generate_summary(overall_stats, dimension_stats)
        
        return {
            "summary": summary,
            "total_evaluations": len(results),
            "overall_statistics": overall_stats,
            "dimension_statistics": dimension_stats,
            "trends": trends,
            "aggregated_at": datetime.now().isoformat()
        }
    
    def _calculate_overall_statistics(self, results: List[EvaluationResult]) -> Dict[str, Any]:
        """Calculate overall statistics across all results"""
        
        scores = [result.overall_score for result in results]
        passed_count = len([result for result in results if result.overall_passed])
        
        return {
            "mean_score": sum(scores) / len(scores),
            "median_score": sorted(scores)[len(scores) // 2],
            "min_score": min(scores),
            "max_score": max(scores),
            "pass_rate": passed_count / len(results),
            "total_passed": passed_count,
            "total_failed": len(results) - passed_count,
            "score_distribution": self._calculate_score_distribution(scores),
            "average_confidence": sum(result.confidence for result in results) / len(results),
            "average_execution_time": sum(result.total_execution_time for result in results) / len(results),
            "total_tokens_used": sum(result.total_tokens_used for result in results),
            "total_api_calls": sum(result.api_calls_made for result in results)
        }
    
    def _calculate_dimension_statistics(self, results: List[EvaluationResult]) -> Dict[str, Dict[str, Any]]:
        """Calculate statistics for each dimension"""
        
        dimension_stats = {}
        
        # Get all dimensions
        all_dimensions = set()
        for result in results:
            all_dimensions.update(result.dimension_results.keys())
        
        for dimension in all_dimensions:
            dimension_results = []
            for result in results:
                if dimension in result.dimension_results:
                    dimension_results.append(result.dimension_results[dimension])
            
            if dimension_results:
                scores = [dr.score for dr in dimension_results]
                passed_count = len([dr for dr in dimension_results if dr.passed])
                
                dimension_stats[dimension] = {
                    "mean_score": sum(scores) / len(scores),
                    "median_score": sorted(scores)[len(scores) // 2],
                    "min_score": min(scores),
                    "max_score": max(scores),
                    "pass_rate": passed_count / len(dimension_results),
                    "total_evaluations": len(dimension_results),
                    "score_distribution": self._calculate_score_distribution(scores),
                    "average_confidence": sum(dr.confidence for dr in dimension_results) / len(dimension_results),
                    "common_issues": self._identify_common_issues(dimension_results)
                }
        
        return dimension_stats
    
    def _calculate_score_distribution(self, scores: List[float]) -> Dict[str, int]:
        """Calculate score distribution into ranges"""
        
        distribution = {
            "90-100": 0,
            "80-89": 0,
            "70-79": 0,
            "60-69": 0,
            "50-59": 0,
            "0-49": 0
        }
        
        for score in scores:
            if score >= 90:
                distribution["90-100"] += 1
            elif score >= 80:
                distribution["80-89"] += 1
            elif score >= 70:
                distribution["70-79"] += 1
            elif score >= 60:
                distribution["60-69"] += 1
            elif score >= 50:
                distribution["50-59"] += 1
            else:
                distribution["0-49"] += 1
        
        return distribution
    
    def _identify_common_issues(self, dimension_results: List[DimensionResult]) -> List[str]:
        """Identify common issues in dimension results"""
        
        issues = []
        failed_results = [dr for dr in dimension_results if not dr.passed]
        
        if len(failed_results) > len(dimension_results) * 0.3:  # More than 30% failed
            issues.append("High failure rate")
        
        low_confidence = [dr for dr in dimension_results if dr.confidence < 0.7]
        if len(low_confidence) > len(dimension_results) * 0.2:  # More than 20% low confidence
            issues.append("Low confidence scores")
        
        low_scores = [dr for dr in dimension_results if dr.score < 60]
        if len(low_scores) > len(dimension_results) * 0.25:  # More than 25% low scores
            issues.append("Consistently low scores")
        
        return issues
    
    def _analyze_trends(self, results: List[EvaluationResult]) -> Dict[str, Any]:
        """Analyze trends in evaluation results"""
        
        # Sort results by timestamp
        sorted_results = sorted(results, key=lambda r: r.started_at or datetime.min)
        
        if len(sorted_results) < 2:
            return {"trend_analysis": "Insufficient data for trend analysis"}
        
        # Calculate trend for overall scores
        scores = [result.overall_score for result in sorted_results]
        overall_trend = self._calculate_trend(scores)
        
        # Calculate trends for each dimension
        dimension_trends = {}
        all_dimensions = set()
        for result in results:
            all_dimensions.update(result.dimension_results.keys())
        
        for dimension in all_dimensions:
            dim_scores = []
            for result in sorted_results:
                if dimension in result.dimension_results:
                    dim_scores.append(result.dimension_results[dimension].score)
            
            if len(dim_scores) >= 2:
                dimension_trends[dimension] = self._calculate_trend(dim_scores)
        
        return {
            "overall_trend": overall_trend,
            "dimension_trends": dimension_trends,
            "sample_size": len(sorted_results)
        }
    
    def _calculate_trend(self, values: List[float]) -> Dict[str, Any]:
        """Calculate trend direction and magnitude"""
        
        if len(values) < 2:
            return {"direction": "insufficient_data", "magnitude": 0}
        
        # Simple linear trend calculation
        n = len(values)
        x_sum = sum(range(n))
        y_sum = sum(values)
        xy_sum = sum(i * values[i] for i in range(n))
        x_squared_sum = sum(i * i for i in range(n))
        
        # Calculate slope
        numerator = n * xy_sum - x_sum * y_sum
        denominator = n * x_squared_sum - x_sum * x_sum
        
        if denominator == 0:
            slope = 0
        else:
            slope = numerator / denominator
        
        # Determine trend direction
        if slope > 0.5:
            direction = "improving"
        elif slope < -0.5:
            direction = "declining"
        else:
            direction = "stable"
        
        return {
            "direction": direction,
            "magnitude": abs(slope),
            "slope": slope,
            "first_value": values[0],
            "last_value": values[-1],
            "change": values[-1] - values[0]
        }
    
    def _generate_summary(self, overall_stats: Dict[str, Any], dimension_stats: Dict[str, Dict[str, Any]]) -> str:
        """Generate a summary of the aggregated results"""
        
        summary = f"Evaluation Summary:\n"
        summary += f"Overall Performance: {overall_stats['mean_score']:.1f}/100 "
        summary += f"(Pass Rate: {overall_stats['pass_rate']:.1%})\n"
        
        # Identify best and worst performing dimensions
        if dimension_stats:
            dim_scores = {dim: stats['mean_score'] for dim, stats in dimension_stats.items()}
            best_dim = max(dim_scores, key=dim_scores.get)
            worst_dim = min(dim_scores, key=dim_scores.get)
            
            summary += f"Best Performing Dimension: {best_dim} ({dim_scores[best_dim]:.1f}/100)\n"
            summary += f"Lowest Performing Dimension: {worst_dim} ({dim_scores[worst_dim]:.1f}/100)\n"
        
        # Identify areas needing improvement
        if dimension_stats:
            low_performing = [dim for dim, stats in dimension_stats.items() if stats['mean_score'] < 70]
            if low_performing:
                summary += f"Dimensions Needing Improvement: {', '.join(low_performing)}\n"
        
        return summary
    
    def export_metrics(self, aggregated_data: Dict[str, Any], format: str = "json") -> str:
        """Export aggregated metrics in specified format"""
        
        if format.lower() == "json":
            return json.dumps(aggregated_data, indent=2, default=str)
        elif format.lower() == "csv":
            return self._export_to_csv(aggregated_data)
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def _export_to_csv(self, data: Dict[str, Any]) -> str:
        """Export data to CSV format"""
        
        csv_lines = []
        
        # Overall statistics
        csv_lines.append("Overall Statistics")
        csv_lines.append("Metric,Value")
        for key, value in data.get("overall_statistics", {}).items():
            if isinstance(value, (int, float)):
                csv_lines.append(f"{key},{value}")
        
        csv_lines.append("")
        
        # Dimension statistics
        csv_lines.append("Dimension Statistics")
        csv_lines.append("Dimension,Mean Score,Pass Rate,Total Evaluations")
        for dim, stats in data.get("dimension_statistics", {}).items():
            csv_lines.append(f"{dim},{stats['mean_score']:.2f},{stats['pass_rate']:.2%},{stats['total_evaluations']}")
        
        return "\n".join(csv_lines)
    
    def generate_recommendations(self, aggregated_data: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on aggregated metrics"""
        
        recommendations = []
        overall_stats = aggregated_data.get("overall_statistics", {})
        dimension_stats = aggregated_data.get("dimension_statistics", {})
        
        # Overall performance recommendations
        if overall_stats.get("pass_rate", 0) < 0.7:
            recommendations.append("Overall pass rate is below 70%. Consider reviewing evaluation criteria or improving agent performance.")
        
        if overall_stats.get("mean_score", 0) < 75:
            recommendations.append("Overall mean score is below 75. Focus on improving core capabilities.")
        
        # Dimension-specific recommendations
        for dim, stats in dimension_stats.items():
            if stats.get("pass_rate", 0) < 0.6:
                recommendations.append(f"Dimension '{dim}' has low pass rate ({stats['pass_rate']:.1%}). Prioritize improvements in this area.")
            
            if stats.get("mean_score", 0) < 60:
                recommendations.append(f"Dimension '{dim}' has critically low scores. Immediate attention required.")
            
            if "Low confidence scores" in stats.get("common_issues", []):
                recommendations.append(f"Dimension '{dim}' shows low confidence. Review evaluation methodology or increase sample size.")
        
        # Trend-based recommendations
        trends = aggregated_data.get("trends", {})
        if trends.get("overall_trend", {}).get("direction") == "declining":
            recommendations.append("Overall performance is declining. Investigate recent changes and implement corrective measures.")
        
        if not recommendations:
            recommendations.append("Performance is generally good. Continue monitoring and maintain current quality standards.")
        
        return recommendations 