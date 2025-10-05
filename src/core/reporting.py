#!/usr/bin/env python3
"""
Comprehensive Reporting System - Generates detailed reports and analytics
"""

import json
import logging
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import base64

logger = logging.getLogger(__name__)


@dataclass
class ReportConfig:
    """Configuration for report generation"""
    include_charts: bool = True
    include_detailed_data: bool = True
    include_recommendations: bool = True
    chart_format: str = 'png'  # 'png', 'svg', 'pdf'
    report_format: str = 'json'  # 'json', 'html', 'pdf'
    output_directory: str = 'reports'


@dataclass
class ProcessingSummary:
    """Summary of processing results"""
    total_files: int
    successful_files: int
    failed_files: int
    total_pii_detected: int
    total_logos_detected: int
    total_security_findings: int
    avg_processing_time: float
    total_file_size: int
    verification_accuracy: float
    file_types_processed: Dict[str, int]
    processing_timeline: List[Dict[str, Any]]


class ReportGenerator:
    """Comprehensive report generator"""
    
    def __init__(self, config: ReportConfig = None):
        """
        Initialize report generator
        
        Args:
            config: Report configuration
        """
        self.config = config or ReportConfig()
        self._setup_output_directory()
    
    def _setup_output_directory(self):
        """Setup output directory for reports"""
        Path(self.config.output_directory).mkdir(parents=True, exist_ok=True)
    
    def generate_processing_report(self, 
                                 audit_data: List[Dict[str, Any]],
                                 stats_data: List[Dict[str, Any]],
                                 verification_data: Dict[str, Any],
                                 performance_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive processing report"""
        
        # Calculate summary metrics
        summary = self._calculate_processing_summary(audit_data, stats_data)
        
        # Generate report sections
        report = {
            'report_metadata': {
                'generated_at': datetime.now().isoformat(),
                'report_type': 'processing_summary',
                'data_period': self._get_data_period(audit_data),
                'total_records': len(audit_data)
            },
            'executive_summary': self._generate_executive_summary(summary),
            'processing_metrics': self._generate_processing_metrics(summary),
            'detection_analysis': self._generate_detection_analysis(audit_data),
            'verification_analysis': self._generate_verification_analysis(verification_data),
            'performance_analysis': self._generate_performance_analysis(performance_data),
            'file_type_analysis': self._generate_file_type_analysis(audit_data),
            'timeline_analysis': self._generate_timeline_analysis(audit_data),
            'recommendations': self._generate_recommendations(summary, audit_data, verification_data)
        }
        
        # Add charts if enabled
        if self.config.include_charts:
            report['charts'] = self._generate_charts(summary, audit_data, verification_data)
        
        return report
    
    def generate_security_report(self, 
                               security_events: List[Dict[str, Any]],
                               audit_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate security-focused report"""
        
        report = {
            'report_metadata': {
                'generated_at': datetime.now().isoformat(),
                'report_type': 'security_analysis',
                'total_security_events': len(security_events)
            },
            'security_summary': self._generate_security_summary(security_events),
            'threat_analysis': self._generate_threat_analysis(security_events),
            'compliance_metrics': self._generate_compliance_metrics(security_events, audit_data),
            'incident_timeline': self._generate_incident_timeline(security_events),
            'resolution_status': self._generate_resolution_status(security_events),
            'security_recommendations': self._generate_security_recommendations(security_events)
        }
        
        return report
    
    def generate_compliance_report(self, 
                                 audit_data: List[Dict[str, Any]],
                                 security_events: List[Dict[str, Any]],
                                 verification_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate compliance report"""
        
        report = {
            'report_metadata': {
                'generated_at': datetime.now().isoformat(),
                'report_type': 'compliance_audit',
                'compliance_standards': ['GDPR', 'CCPA', 'HIPAA', 'SOX']
            },
            'compliance_summary': self._generate_compliance_summary(audit_data, security_events),
            'data_protection_metrics': self._generate_data_protection_metrics(audit_data),
            'privacy_controls': self._generate_privacy_controls_analysis(audit_data),
            'audit_trail_completeness': self._generate_audit_trail_analysis(audit_data),
            'verification_compliance': self._generate_verification_compliance(verification_data),
            'compliance_gaps': self._identify_compliance_gaps(audit_data, security_events),
            'remediation_plan': self._generate_remediation_plan(audit_data, security_events)
        }
        
        return report
    
    def _calculate_processing_summary(self, 
                                    audit_data: List[Dict[str, Any]],
                                    stats_data: List[Dict[str, Any]]) -> ProcessingSummary:
        """Calculate processing summary metrics"""
        
        total_files = len(audit_data)
        successful_files = sum(1 for event in audit_data if event['processing_status'] == 'completed')
        failed_files = total_files - successful_files
        
        total_pii = sum(len(event['pii_detected']) for event in audit_data)
        total_logos = sum(len(event['logos_detected']) for event in audit_data)
        total_security = sum(len(event['security_findings']) for event in audit_data)
        
        avg_processing_time = sum(event['processing_time'] for event in audit_data) / total_files if total_files > 0 else 0
        total_file_size = sum(event['file_size'] for event in audit_data)
        
        # Calculate verification accuracy
        verification_accuracy = 0.0
        if audit_data:
            verified_detections = 0
            total_detections = 0
            for event in audit_data:
                verification_results = event.get('verification_results', {})
                verified_detections += verification_results.get('verified_count', 0)
                total_detections += verification_results.get('total_count', 0)
            
            verification_accuracy = verified_detections / total_detections if total_detections > 0 else 0.0
        
        # File types breakdown
        file_types = {}
        for event in audit_data:
            file_type = event['file_type']
            file_types[file_type] = file_types.get(file_type, 0) + 1
        
        # Processing timeline
        timeline = []
        for event in audit_data:
            timeline.append({
                'timestamp': event['timestamp'],
                'filename': event['filename'],
                'processing_time': event['processing_time'],
                'status': event['processing_status']
            })
        
        return ProcessingSummary(
            total_files=total_files,
            successful_files=successful_files,
            failed_files=failed_files,
            total_pii_detected=total_pii,
            total_logos_detected=total_logos,
            total_security_findings=total_security,
            avg_processing_time=avg_processing_time,
            total_file_size=total_file_size,
            verification_accuracy=verification_accuracy,
            file_types_processed=file_types,
            processing_timeline=timeline
        )
    
    def _generate_executive_summary(self, summary: ProcessingSummary) -> Dict[str, Any]:
        """Generate executive summary"""
        success_rate = (summary.successful_files / summary.total_files * 100) if summary.total_files > 0 else 0
        
        return {
            'overview': f"Processed {summary.total_files} files with {success_rate:.1f}% success rate",
            'key_metrics': {
                'total_files_processed': summary.total_files,
                'processing_success_rate': f"{success_rate:.1f}%",
                'total_pii_items_detected': summary.total_pii_detected,
                'total_logos_detected': summary.total_logos_detected,
                'average_processing_time': f"{summary.avg_processing_time:.2f} seconds",
                'verification_accuracy': f"{summary.verification_accuracy:.1%}"
            },
            'highlights': [
                f"Successfully processed {summary.successful_files} out of {summary.total_files} files",
                f"Detected {summary.total_pii_detected} PII items requiring redaction",
                f"Identified {summary.total_logos_detected} logos for masking",
                f"Average processing time: {summary.avg_processing_time:.2f} seconds per file"
            ]
        }
    
    def _generate_processing_metrics(self, summary: ProcessingSummary) -> Dict[str, Any]:
        """Generate detailed processing metrics"""
        return {
            'file_processing': {
                'total_files': summary.total_files,
                'successful_files': summary.successful_files,
                'failed_files': summary.failed_files,
                'success_rate': (summary.successful_files / summary.total_files * 100) if summary.total_files > 0 else 0
            },
            'detection_metrics': {
                'pii_detected': summary.total_pii_detected,
                'logos_detected': summary.total_logos_detected,
                'security_findings': summary.total_security_findings,
                'avg_pii_per_file': summary.total_pii_detected / summary.total_files if summary.total_files > 0 else 0,
                'avg_logos_per_file': summary.total_logos_detected / summary.total_files if summary.total_files > 0 else 0
            },
            'performance_metrics': {
                'avg_processing_time': summary.avg_processing_time,
                'total_file_size_mb': summary.total_file_size / (1024 * 1024),
                'avg_file_size_mb': (summary.total_file_size / summary.total_files) / (1024 * 1024) if summary.total_files > 0 else 0,
                'processing_throughput': summary.total_files / (summary.avg_processing_time * summary.total_files) if summary.total_files > 0 else 0
            },
            'verification_metrics': {
                'overall_accuracy': summary.verification_accuracy,
                'verification_rate': f"{summary.verification_accuracy:.1%}"
            }
        }
    
    def _generate_detection_analysis(self, audit_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate detection analysis"""
        pii_by_type = {}
        logos_by_method = {}
        
        for event in audit_data:
            # Analyze PII by type
            for pii_item in event['pii_detected']:
                pii_type = pii_item.get('type', 'unknown')
                pii_by_type[pii_type] = pii_by_type.get(pii_type, 0) + 1
            
            # Analyze logos by detection method
            for logo_item in event['logos_detected']:
                method = logo_item.get('method', 'unknown')
                logos_by_method[method] = logos_by_method.get(method, 0) + 1
        
        return {
            'pii_detection_breakdown': pii_by_type,
            'logo_detection_breakdown': logos_by_method,
            'detection_effectiveness': {
                'most_common_pii': max(pii_by_type.items(), key=lambda x: x[1]) if pii_by_type else ('none', 0),
                'most_effective_logo_method': max(logos_by_method.items(), key=lambda x: x[1]) if logos_by_method else ('none', 0)
            }
        }
    
    def _generate_verification_analysis(self, verification_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate verification analysis"""
        if not verification_data:
            return {'status': 'no_verification_data'}
        
        analysis = {
            'verification_by_type': {},
            'overall_accuracy': 0.0,
            'verification_trends': {}
        }
        
        total_verifications = 0
        total_successful = 0
        
        for detection_type, metrics in verification_data.items():
            analysis['verification_by_type'][detection_type] = {
                'total_verifications': metrics['total_verifications'],
                'accuracy_rate': metrics['accuracy_rate'],
                'avg_confidence': metrics['avg_confidence'],
                'successful_verifications': metrics['successful_verifications']
            }
            
            total_verifications += metrics['total_verifications']
            total_successful += metrics['successful_verifications']
        
        analysis['overall_accuracy'] = total_successful / total_verifications if total_verifications > 0 else 0.0
        
        return analysis
    
    def _generate_performance_analysis(self, performance_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate performance analysis"""
        if not performance_data:
            return {'status': 'no_performance_data'}
        
        df = pd.DataFrame(performance_data)
        
        analysis = {
            'operation_performance': {},
            'performance_trends': {},
            'bottlenecks': []
        }
        
        # Analyze by operation type
        for operation_type in df['operation_type'].unique():
            operation_data = df[df['operation_type'] == operation_type]
            
            analysis['operation_performance'][operation_type] = {
                'avg_duration': operation_data['duration'].mean(),
                'min_duration': operation_data['duration'].min(),
                'max_duration': operation_data['duration'].max(),
                'success_rate': operation_data['success'].mean(),
                'total_operations': len(operation_data)
            }
        
        # Identify bottlenecks
        slow_operations = df[df['duration'] > df['duration'].quantile(0.9)]
        if not slow_operations.empty:
            analysis['bottlenecks'] = slow_operations['operation_type'].value_counts().to_dict()
        
        return analysis
    
    def _generate_file_type_analysis(self, audit_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate file type analysis"""
        file_type_stats = {}
        
        for event in audit_data:
            file_type = event['file_type']
            if file_type not in file_type_stats:
                file_type_stats[file_type] = {
                    'count': 0,
                    'total_size': 0,
                    'avg_processing_time': 0,
                    'pii_detected': 0,
                    'logos_detected': 0
                }
            
            stats = file_type_stats[file_type]
            stats['count'] += 1
            stats['total_size'] += event['file_size']
            stats['pii_detected'] += len(event['pii_detected'])
            stats['logos_detected'] += len(event['logos_detected'])
        
        # Calculate averages
        for file_type, stats in file_type_stats.items():
            if stats['count'] > 0:
                stats['avg_processing_time'] = stats['total_size'] / stats['count']  # Simplified
                stats['avg_size_mb'] = (stats['total_size'] / stats['count']) / (1024 * 1024)
                stats['avg_pii_per_file'] = stats['pii_detected'] / stats['count']
                stats['avg_logos_per_file'] = stats['logos_detected'] / stats['count']
        
        return file_type_stats
    
    def _generate_timeline_analysis(self, audit_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate timeline analysis"""
        timeline_data = []
        
        for event in audit_data:
            timeline_data.append({
                'timestamp': event['timestamp'],
                'filename': event['filename'],
                'processing_time': event['processing_time'],
                'file_size': event['file_size'],
                'pii_count': len(event['pii_detected']),
                'logo_count': len(event['logos_detected']),
                'status': event['processing_status']
            })
        
        # Sort by timestamp
        timeline_data.sort(key=lambda x: x['timestamp'])
        
        return {
            'timeline_data': timeline_data,
            'processing_trends': self._analyze_processing_trends(timeline_data),
            'peak_processing_times': self._identify_peak_times(timeline_data)
        }
    
    def _analyze_processing_trends(self, timeline_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze processing trends over time"""
        if not timeline_data:
            return {}
        
        # Group by hour of day
        hourly_stats = {}
        for event in timeline_data:
            hour = datetime.fromisoformat(event['timestamp'].replace('Z', '+00:00')).hour
            if hour not in hourly_stats:
                hourly_stats[hour] = {'count': 0, 'total_time': 0}
            hourly_stats[hour]['count'] += 1
            hourly_stats[hour]['total_time'] += event['processing_time']
        
        # Calculate averages
        for hour, stats in hourly_stats.items():
            stats['avg_processing_time'] = stats['total_time'] / stats['count']
        
        return {
            'hourly_distribution': hourly_stats,
            'busiest_hour': max(hourly_stats.items(), key=lambda x: x[1]['count']) if hourly_stats else (0, {'count': 0})
        }
    
    def _identify_peak_times(self, timeline_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Identify peak processing times"""
        if not timeline_data:
            return []
        
        # Find events with longest processing times
        sorted_by_time = sorted(timeline_data, key=lambda x: x['processing_time'], reverse=True)
        
        peak_times = []
        for event in sorted_by_time[:10]:  # Top 10 longest processing times
            peak_times.append({
                'timestamp': event['timestamp'],
                'filename': event['filename'],
                'processing_time': event['processing_time'],
                'file_size': event['file_size'],
                'reason': 'long_processing_time'
            })
        
        return peak_times
    
    def _generate_recommendations(self, 
                                summary: ProcessingSummary,
                                audit_data: List[Dict[str, Any]],
                                verification_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        # Processing success rate recommendations
        success_rate = (summary.successful_files / summary.total_files * 100) if summary.total_files > 0 else 0
        if success_rate < 95:
            recommendations.append({
                'category': 'processing_reliability',
                'priority': 'high',
                'title': 'Improve Processing Success Rate',
                'description': f"Current success rate is {success_rate:.1f}%. Investigate failed processing events.",
                'action_items': [
                    'Review error logs for failed processing events',
                    'Implement better error handling and retry mechanisms',
                    'Consider file format validation before processing'
                ]
            })
        
        # Verification accuracy recommendations
        if summary.verification_accuracy < 0.8:
            recommendations.append({
                'category': 'detection_accuracy',
                'priority': 'medium',
                'title': 'Improve Verification Accuracy',
                'description': f"Verification accuracy is {summary.verification_accuracy:.1%}. Consider improving detection algorithms.",
                'action_items': [
                    'Review and refine detection patterns',
                    'Increase training data for ML models',
                    'Implement additional verification methods'
                ]
            })
        
        # Performance recommendations
        if summary.avg_processing_time > 30:
            recommendations.append({
                'category': 'performance',
                'priority': 'medium',
                'title': 'Optimize Processing Performance',
                'description': f"Average processing time is {summary.avg_processing_time:.2f} seconds. Consider performance optimization.",
                'action_items': [
                    'Implement parallel processing for batch operations',
                    'Optimize image preprocessing algorithms',
                    'Consider caching for repeated operations'
                ]
            })
        
        return recommendations
    
    def _generate_charts(self, 
                        summary: ProcessingSummary,
                        audit_data: List[Dict[str, Any]],
                        verification_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate charts and return as base64 encoded strings"""
        charts = {}
        
        try:
            # Set style
            plt.style.use('seaborn-v0_8')
            
            # Chart 1: File Types Distribution
            if summary.file_types_processed:
                fig, ax = plt.subplots(figsize=(10, 6))
                file_types = list(summary.file_types_processed.keys())
                counts = list(summary.file_types_processed.values())
                
                ax.pie(counts, labels=file_types, autopct='%1.1f%%', startangle=90)
                ax.set_title('File Types Distribution')
                
                charts['file_types_distribution'] = self._fig_to_base64(fig)
                plt.close(fig)
            
            # Chart 2: Processing Timeline
            if audit_data:
                fig, ax = plt.subplots(figsize=(12, 6))
                
                timestamps = [datetime.fromisoformat(event['timestamp'].replace('Z', '+00:00')) for event in audit_data]
                processing_times = [event['processing_time'] for event in audit_data]
                
                ax.plot(timestamps, processing_times, marker='o', alpha=0.7)
                ax.set_title('Processing Time Over Time')
                ax.set_xlabel('Time')
                ax.set_ylabel('Processing Time (seconds)')
                ax.tick_params(axis='x', rotation=45)
                
                charts['processing_timeline'] = self._fig_to_base64(fig)
                plt.close(fig)
            
            # Chart 3: Verification Accuracy
            if verification_data:
                fig, ax = plt.subplots(figsize=(10, 6))
                
                detection_types = list(verification_data.keys())
                accuracy_rates = [metrics['accuracy_rate'] for metrics in verification_data.values()]
                
                bars = ax.bar(detection_types, accuracy_rates)
                ax.set_title('Verification Accuracy by Detection Type')
                ax.set_xlabel('Detection Type')
                ax.set_ylabel('Accuracy Rate')
                ax.set_ylim(0, 1)
                
                # Add value labels on bars
                for bar, rate in zip(bars, accuracy_rates):
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                           f'{rate:.1%}', ha='center', va='bottom')
                
                charts['verification_accuracy'] = self._fig_to_base64(fig)
                plt.close(fig)
            
        except Exception as e:
            logger.error(f"Chart generation failed: {e}")
            charts['error'] = str(e)
        
        return charts
    
    def _fig_to_base64(self, fig) -> str:
        """Convert matplotlib figure to base64 string"""
        buffer = BytesIO()
        fig.savefig(buffer, format=self.config.chart_format, dpi=300, bbox_inches='tight')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.getvalue()).decode()
        buffer.close()
        return image_base64
    
    def _get_data_period(self, audit_data: List[Dict[str, Any]]) -> Dict[str, str]:
        """Get data period from audit data"""
        if not audit_data:
            return {'start': None, 'end': None}
        
        timestamps = [event['timestamp'] for event in audit_data]
        return {
            'start': min(timestamps),
            'end': max(timestamps)
        }
    
    def save_report(self, report: Dict[str, Any], filename: str = None) -> str:
        """Save report to file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"report_{timestamp}.{self.config.report_format}"
        
        output_path = Path(self.config.output_directory) / filename
        
        if self.config.report_format == 'json':
            with open(output_path, 'w') as f:
                json.dump(report, f, indent=2)
        elif self.config.report_format == 'html':
            html_content = self._convert_to_html(report)
            with open(output_path, 'w') as f:
                f.write(html_content)
        else:
            logger.error(f"Unsupported report format: {self.config.report_format}")
            return None
        
        logger.info(f"Report saved to: {output_path}")
        return str(output_path)
    
    def _convert_to_html(self, report: Dict[str, Any]) -> str:
        """Convert report to HTML format"""
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Processing Report</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                h1, h2, h3 { color: #333; }
                .metric { background-color: #f5f5f5; padding: 10px; margin: 10px 0; border-radius: 5px; }
                .chart { text-align: center; margin: 20px 0; }
                .recommendation { background-color: #fff3cd; padding: 15px; margin: 10px 0; border-left: 4px solid #ffc107; }
            </style>
        </head>
        <body>
            <h1>Processing Report</h1>
            <p>Generated at: {generated_at}</p>
            
            <h2>Executive Summary</h2>
            <div class="metric">
                <h3>{overview}</h3>
                <ul>
                    {highlights}
                </ul>
            </div>
            
            <h2>Key Metrics</h2>
            <div class="metric">
                {metrics}
            </div>
            
            {charts_html}
            
            <h2>Recommendations</h2>
            {recommendations_html}
        </body>
        </html>
        """
        
        # Extract data for template
        metadata = report.get('report_metadata', {})
        executive_summary = report.get('executive_summary', {})
        processing_metrics = report.get('processing_metrics', {})
        recommendations = report.get('recommendations', [])
        charts = report.get('charts', {})
        
        # Format highlights
        highlights_html = ""
        for highlight in executive_summary.get('highlights', []):
            highlights_html += f"<li>{highlight}</li>"
        
        # Format metrics
        metrics_html = ""
        for category, metrics in processing_metrics.items():
            metrics_html += f"<h3>{category.replace('_', ' ').title()}</h3>"
            for key, value in metrics.items():
                metrics_html += f"<p><strong>{key.replace('_', ' ').title()}:</strong> {value}</p>"
        
        # Format recommendations
        recommendations_html = ""
        for rec in recommendations:
            recommendations_html += f"""
            <div class="recommendation">
                <h3>{rec.get('title', 'Recommendation')}</h3>
                <p>{rec.get('description', '')}</p>
                <ul>
                    {''.join(f'<li>{item}</li>' for item in rec.get('action_items', []))}
                </ul>
            </div>
            """
        
        # Format charts
        charts_html = ""
        for chart_name, chart_data in charts.items():
            if chart_data and not chart_data.startswith('Error'):
                charts_html += f"""
                <div class="chart">
                    <h3>{chart_name.replace('_', ' ').title()}</h3>
                    <img src="data:image/png;base64,{chart_data}" alt="{chart_name}" style="max-width: 100%;">
                </div>
                """
        
        return html_template.format(
            generated_at=metadata.get('generated_at', 'Unknown'),
            overview=executive_summary.get('overview', 'No overview available'),
            highlights=highlights_html,
            metrics=metrics_html,
            charts_html=charts_html,
            recommendations_html=recommendations_html
        )
