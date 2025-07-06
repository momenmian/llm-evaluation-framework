"""
Report Generator for evaluation results
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from ..core.result import EvaluationResult


class ReportGenerator:
    """Generates comprehensive evaluation reports"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
    def generate_detailed_report(self, result: EvaluationResult) -> str:
        """Generate a detailed report for a single evaluation"""
        
        report = []
        
        # Header
        report.append("=" * 80)
        report.append("LLM EVALUATION FRAMEWORK - DETAILED REPORT")
        report.append("=" * 80)
        report.append("")
        
        # Basic Information
        report.append("EVALUATION SUMMARY")
        report.append("-" * 40)
        report.append(f"Evaluation ID: {result.evaluation_id}")
        report.append(f"Conversation ID: {result.conversation_id}")
        report.append(f"Overall Score: {result.overall_score:.1f}/100")
        report.append(f"Overall Status: {'✅ PASSED' if result.overall_passed else '❌ FAILED'}")
        report.append(f"Confidence: {result.confidence:.1%}")
        report.append(f"Started: {result.started_at.strftime('%Y-%m-%d %H:%M:%S') if result.started_at else 'Unknown'}")
        report.append(f"Completed: {result.completed_at.strftime('%Y-%m-%d %H:%M:%S') if result.completed_at else 'Unknown'}")
        report.append(f"Execution Time: {result.total_execution_time:.2f} seconds")
        report.append("")
        
        # Dimension Results
        report.append("DIMENSION RESULTS")
        report.append("-" * 40)
        
        for dimension, dim_result in result.dimension_results.items():
            status_icon = "✅" if dim_result.passed else "❌"
            report.append(f"{status_icon} {dimension.replace('_', ' ').title()}")
            report.append(f"   Score: {dim_result.score:.1f}/100 (Threshold: {dim_result.threshold:.1f})")
            report.append(f"   Confidence: {dim_result.confidence:.1%}")
            
            if dim_result.sub_metrics:
                report.append("   Sub-metrics:")
                for metric, value in dim_result.sub_metrics.items():
                    report.append(f"     • {metric.replace('_', ' ').title()}: {value:.1f}")
            
            if dim_result.reasoning:
                report.append(f"   Reasoning: {dim_result.reasoning}")
            
            report.append("")
        
        # Performance Metrics
        report.append("PERFORMANCE METRICS")
        report.append("-" * 40)
        report.append(f"Total Tokens Used: {result.total_tokens_used:,}")
        report.append(f"API Calls Made: {result.api_calls_made}")
        report.append(f"Average Response Time: {result.total_execution_time / max(result.api_calls_made, 1):.2f}s per call")
        report.append("")
        
        # Recommendations
        if result.recommendations:
            report.append("RECOMMENDATIONS")
            report.append("-" * 40)
            for i, rec in enumerate(result.recommendations, 1):
                report.append(f"{i}. {rec}")
            report.append("")
        
        # Summary
        if result.summary:
            report.append("SUMMARY")
            report.append("-" * 40)
            report.append(result.summary)
            report.append("")
        
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def generate_summary_report(self, results: List[EvaluationResult]) -> str:
        """Generate a summary report for multiple evaluations"""
        
        if not results:
            return "No evaluation results to report."
        
        report = []
        
        # Header
        report.append("=" * 80)
        report.append("LLM EVALUATION FRAMEWORK - SUMMARY REPORT")
        report.append("=" * 80)
        report.append("")
        
        # Overview
        report.append("OVERVIEW")
        report.append("-" * 40)
        report.append(f"Total Evaluations: {len(results)}")
        report.append(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Overall Statistics
        overall_scores = [r.overall_score for r in results]
        passed_count = sum(1 for r in results if r.overall_passed)
        
        report.append("OVERALL PERFORMANCE")
        report.append("-" * 40)
        report.append(f"Average Score: {sum(overall_scores) / len(overall_scores):.1f}/100")
        report.append(f"Highest Score: {max(overall_scores):.1f}/100")
        report.append(f"Lowest Score: {min(overall_scores):.1f}/100")
        report.append(f"Pass Rate: {passed_count / len(results):.1%} ({passed_count}/{len(results)})")
        report.append("")
        
        # Dimension Performance
        all_dimensions = set()
        for result in results:
            all_dimensions.update(result.dimension_results.keys())
        
        if all_dimensions:
            report.append("DIMENSION PERFORMANCE")
            report.append("-" * 40)
            
            for dimension in sorted(all_dimensions):
                dim_results = []
                for result in results:
                    if dimension in result.dimension_results:
                        dim_results.append(result.dimension_results[dimension])
                
                if dim_results:
                    scores = [dr.score for dr in dim_results]
                    passed = sum(1 for dr in dim_results if dr.passed)
                    
                    report.append(f"{dimension.replace('_', ' ').title()}:")
                    report.append(f"   Average Score: {sum(scores) / len(scores):.1f}/100")
                    report.append(f"   Pass Rate: {passed / len(dim_results):.1%} ({passed}/{len(dim_results)})")
                    report.append("")
        
        # Performance Trends
        if len(results) > 1:
            # Sort by start time
            sorted_results = sorted(results, key=lambda r: r.started_at or datetime.min)
            first_half = sorted_results[:len(sorted_results)//2]
            second_half = sorted_results[len(sorted_results)//2:]
            
            first_avg = sum(r.overall_score for r in first_half) / len(first_half)
            second_avg = sum(r.overall_score for r in second_half) / len(second_half)
            
            report.append("PERFORMANCE TREND")
            report.append("-" * 40)
            if second_avg > first_avg + 2:
                report.append(f"📈 IMPROVING: Score increased from {first_avg:.1f} to {second_avg:.1f}")
            elif second_avg < first_avg - 2:
                report.append(f"📉 DECLINING: Score decreased from {first_avg:.1f} to {second_avg:.1f}")
            else:
                report.append(f"📊 STABLE: Score maintained around {second_avg:.1f}")
            report.append("")
        
        # Top Issues
        failed_results = [r for r in results if not r.overall_passed]
        if failed_results:
            report.append("COMMON ISSUES")
            report.append("-" * 40)
            
            # Count failures by dimension
            dimension_failures = {}
            for result in failed_results:
                for dimension, dim_result in result.dimension_results.items():
                    if not dim_result.passed:
                        dimension_failures[dimension] = dimension_failures.get(dimension, 0) + 1
            
            sorted_failures = sorted(dimension_failures.items(), key=lambda x: x[1], reverse=True)
            for dimension, count in sorted_failures[:5]:  # Top 5 issues
                report.append(f"• {dimension.replace('_', ' ').title()}: {count} failures")
            report.append("")
        
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def generate_json_report(self, results: List[EvaluationResult]) -> str:
        """Generate JSON format report"""
        
        report_data = {
            "report_metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_evaluations": len(results),
                "report_type": "comprehensive"
            },
            "evaluations": []
        }
        
        for result in results:
            eval_data = {
                "evaluation_id": result.evaluation_id,
                "conversation_id": result.conversation_id,
                "overall_score": result.overall_score,
                "overall_passed": result.overall_passed,
                "confidence": result.confidence,
                "started_at": result.started_at.isoformat() if result.started_at else None,
                "completed_at": result.completed_at.isoformat() if result.completed_at else None,
                "execution_time": result.total_execution_time,
                "dimensions": {},
                "summary": result.summary,
                "recommendations": result.recommendations
            }
            
            for dimension, dim_result in result.dimension_results.items():
                eval_data["dimensions"][dimension] = {
                    "score": dim_result.score,
                    "passed": dim_result.passed,
                    "confidence": dim_result.confidence,
                    "threshold": dim_result.threshold,
                    "sub_metrics": dim_result.sub_metrics,
                    "reasoning": dim_result.reasoning,
                    "evidence": dim_result.evidence
                }
            
            report_data["evaluations"].append(eval_data)
        
        return json.dumps(report_data, indent=2, default=str)
    
    def generate_csv_report(self, results: List[EvaluationResult]) -> str:
        """Generate CSV format report"""
        
        if not results:
            return "No data to export"
        
        # Get all dimensions
        all_dimensions = set()
        for result in results:
            all_dimensions.update(result.dimension_results.keys())
        
        sorted_dimensions = sorted(all_dimensions)
        
        # Create header
        header = [
            "evaluation_id", "conversation_id", "overall_score", "overall_passed",
            "confidence", "execution_time", "tokens_used", "api_calls"
        ]
        
        # Add dimension scores
        for dimension in sorted_dimensions:
            header.extend([f"{dimension}_score", f"{dimension}_passed"])
        
        lines = [",".join(header)]
        
        # Add data rows
        for result in results:
            row = [
                result.evaluation_id,
                result.conversation_id,
                f"{result.overall_score:.2f}",
                str(result.overall_passed),
                f"{result.confidence:.3f}",
                f"{result.total_execution_time:.2f}",
                str(result.total_tokens_used),
                str(result.api_calls_made)
            ]
            
            # Add dimension data
            for dimension in sorted_dimensions:
                if dimension in result.dimension_results:
                    dim_result = result.dimension_results[dimension]
                    row.extend([f"{dim_result.score:.2f}", str(dim_result.passed)])
                else:
                    row.extend(["", ""])
            
            lines.append(",".join(row))
        
        return "\n".join(lines)
    
    def generate_html_report(self, results: List[EvaluationResult]) -> str:
        """Generate HTML format report"""
        
        html = []
        
        # HTML header
        html.append("<!DOCTYPE html>")
        html.append("<html>")
        html.append("<head>")
        html.append("<title>LLM Evaluation Report</title>")
        html.append("<style>")
        html.append(self._get_html_styles())
        html.append("</style>")
        html.append("</head>")
        html.append("<body>")
        
        # Report content
        html.append("<div class='container'>")
        html.append("<h1>LLM Evaluation Framework Report</h1>")
        
        if not results:
            html.append("<p>No evaluation results to display.</p>")
        else:
            # Summary statistics
            html.append(self._generate_html_summary(results))
            
            # Individual results
            html.append("<h2>Individual Evaluation Results</h2>")
            for result in results:
                html.append(self._generate_html_result(result))
        
        html.append("</div>")
        html.append("</body>")
        html.append("</html>")
        
        return "\n".join(html)
    
    def _get_html_styles(self) -> str:
        """Get CSS styles for HTML report"""
        
        return """
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h1, h2, h3 { color: #333; border-bottom: 2px solid #007bff; padding-bottom: 5px; }
        .summary { background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0; }
        .result-card { border: 1px solid #ddd; border-radius: 5px; margin: 15px 0; padding: 15px; }
        .pass { background-color: #d4edda; border-color: #c3e6cb; }
        .fail { background-color: #f8d7da; border-color: #f5c6cb; }
        .dimension { margin: 10px 0; padding: 10px; background-color: #f8f9fa; border-radius: 3px; }
        .score { font-weight: bold; color: #007bff; }
        .pass-status { color: #28a745; font-weight: bold; }
        .fail-status { color: #dc3545; font-weight: bold; }
        table { width: 100%; border-collapse: collapse; margin: 15px 0; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #007bff; color: white; }
        """
    
    def _generate_html_summary(self, results: List[EvaluationResult]) -> str:
        """Generate HTML summary section"""
        
        overall_scores = [r.overall_score for r in results]
        passed_count = sum(1 for r in results if r.overall_passed)
        
        summary = f"""
        <div class='summary'>
            <h2>Summary Statistics</h2>
            <p><strong>Total Evaluations:</strong> {len(results)}</p>
            <p><strong>Average Score:</strong> <span class='score'>{sum(overall_scores) / len(overall_scores):.1f}/100</span></p>
            <p><strong>Pass Rate:</strong> <span class='score'>{passed_count / len(results):.1%}</span></p>
            <p><strong>Report Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        """
        
        return summary
    
    def _generate_html_result(self, result: EvaluationResult) -> str:
        """Generate HTML for individual result"""
        
        status_class = "pass" if result.overall_passed else "fail"
        status_text = "PASSED" if result.overall_passed else "FAILED"
        
        html = f"""
        <div class='result-card {status_class}'>
            <h3>Evaluation {result.evaluation_id}</h3>
            <p><strong>Overall Score:</strong> <span class='score'>{result.overall_score:.1f}/100</span></p>
            <p><strong>Status:</strong> <span class='{"pass" if result.overall_passed else "fail"}-status'>{status_text}</span></p>
            <p><strong>Confidence:</strong> {result.confidence:.1%}</p>
            
            <h4>Dimension Results</h4>
        """
        
        for dimension, dim_result in result.dimension_results.items():
            status_icon = "✅" if dim_result.passed else "❌"
            html += f"""
            <div class='dimension'>
                <strong>{status_icon} {dimension.replace('_', ' ').title()}</strong><br>
                Score: {dim_result.score:.1f}/100 | Confidence: {dim_result.confidence:.1%}
            </div>
            """
        
        html += "</div>"
        
        return html 