#!/usr/bin/env python3
"""
Advanced Report Generator
Generates comprehensive security insight reports in multiple formats

This module provides:
1. JSON report generation with structured data
2. Markdown report generation for human readability
3. PDF report generation for professional presentation
4. HTML report generation for web display
5. Custom report templates and formatting
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, asdict
import base64
from io import BytesIO

# Optional imports
try:
    import markdown
    MARKDOWN_AVAILABLE = True
except ImportError:
    MARKDOWN_AVAILABLE = False
    logging.warning("Markdown not available. Markdown processing will be limited.")

# Optional imports for advanced features
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    logging.warning("ReportLab not available. PDF generation will be disabled.")

try:
    from jinja2 import Template, Environment, FileSystemLoader
    JINJA2_AVAILABLE = True
except ImportError:
    JINJA2_AVAILABLE = False
    logging.warning("Jinja2 not available. Advanced templating will be disabled.")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ReportConfig:
    """Configuration for report generation"""
    output_dir: str = "reports"
    include_timestamp: bool = True
    include_metadata: bool = True
    include_charts: bool = False
    template_style: str = "professional"
    company_logo: Optional[str] = None
    company_name: str = "Security Analysis Report"
    analyst_name: str = "AI Security Analyst"
    confidentiality_level: str = "CONFIDENTIAL"

@dataclass
class ReportMetadata:
    """Metadata for generated reports"""
    generation_timestamp: str
    data_source: str
    analysis_type: str
    confidence_score: str
    total_findings: int
    high_severity_findings: int
    medium_severity_findings: int
    low_severity_findings: int
    compliance_issues: int
    behavioral_patterns: int
    recommendations_count: int

class AdvancedReportGenerator:
    """
    Advanced Report Generator for security insight reports
    
    Features:
    - Multiple output formats (JSON, Markdown, PDF, HTML)
    - Professional templates and styling
    - Customizable branding and metadata
    - Chart and visualization support
    - Batch report generation
    """
    
    def __init__(self, config: ReportConfig = None):
        """
        Initialize the Advanced Report Generator
        
        Args:
            config: Report generation configuration
        """
        self.config = config or ReportConfig()
        self.output_dir = Path(self.config.output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Setup template environment if Jinja2 is available
        if JINJA2_AVAILABLE:
            self.template_env = Environment(
                loader=FileSystemLoader(self._get_template_dir()),
                autoescape=True
            )
        else:
            self.template_env = None
        
        logger.info(f"Report Generator initialized. Output directory: {self.output_dir}")
    
    def _get_template_dir(self) -> Path:
        """Get template directory path"""
        template_dir = Path(__file__).parent / "report_templates"
        template_dir.mkdir(exist_ok=True)
        return template_dir
    
    def generate_json_report(self, 
                           analysis_result: Dict[str, Any],
                           filename: str = None,
                           include_metadata: bool = None) -> str:
        """
        Generate JSON format report
        
        Args:
            analysis_result: Analysis result from Gemini
            filename: Output filename (optional)
            include_metadata: Include metadata in report
            
        Returns:
            Path to generated JSON report
        """
        include_metadata = include_metadata if include_metadata is not None else self.config.include_metadata
        
        # Prepare report data
        report_data = self._prepare_report_data(analysis_result, include_metadata)
        
        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"security_insight_report_{timestamp}.json"
        
        output_path = self.output_dir / filename
        
        # Write JSON report
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"JSON report generated: {output_path}")
        return str(output_path)
    
    def generate_markdown_report(self, 
                               analysis_result: Dict[str, Any],
                               filename: str = None,
                               include_metadata: bool = None) -> str:
        """
        Generate Markdown format report
        
        Args:
            analysis_result: Analysis result from Gemini
            filename: Output filename (optional)
            include_metadata: Include metadata in report
            
        Returns:
            Path to generated Markdown report
        """
        include_metadata = include_metadata if include_metadata is not None else self.config.include_metadata
        
        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"security_insight_report_{timestamp}.md"
        
        output_path = self.output_dir / filename
        
        # Generate markdown content
        md_content = self._create_markdown_content(analysis_result, include_metadata)
        
        # Write markdown report
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        logger.info(f"Markdown report generated: {output_path}")
        return str(output_path)
    
    def generate_html_report(self, 
                           analysis_result: Dict[str, Any],
                           filename: str = None,
                           include_metadata: bool = None) -> str:
        """
        Generate HTML format report
        
        Args:
            analysis_result: Analysis result from Gemini
            filename: Output filename (optional)
            include_metadata: Include metadata in report
            
        Returns:
            Path to generated HTML report
        """
        include_metadata = include_metadata if include_metadata is not None else self.config.include_metadata
        
        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"security_insight_report_{timestamp}.html"
        
        output_path = self.output_dir / filename
        
        # Generate HTML content
        html_content = self._create_html_content(analysis_result, include_metadata)
        
        # Write HTML report
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML report generated: {output_path}")
        return str(output_path)
    
    def generate_pdf_report(self, 
                          analysis_result: Dict[str, Any],
                          filename: str = None,
                          include_metadata: bool = None) -> str:
        """
        Generate PDF format report
        
        Args:
            analysis_result: Analysis result from Gemini
            filename: Output filename (optional)
            include_metadata: Include metadata in report
            
        Returns:
            Path to generated PDF report
        """
        if not REPORTLAB_AVAILABLE:
            logger.error("ReportLab not available. Cannot generate PDF report.")
            return None
        
        include_metadata = include_metadata if include_metadata is not None else self.config.include_metadata
        
        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"security_insight_report_{timestamp}.pdf"
        
        output_path = self.output_dir / filename
        
        # Generate PDF content
        self._create_pdf_content(analysis_result, str(output_path), include_metadata)
        
        logger.info(f"PDF report generated: {output_path}")
        return str(output_path)
    
    def generate_all_formats(self, 
                           analysis_result: Dict[str, Any],
                           base_filename: str = None) -> Dict[str, str]:
        """
        Generate reports in all available formats
        
        Args:
            analysis_result: Analysis result from Gemini
            base_filename: Base filename for all reports
            
        Returns:
            Dictionary mapping format to file path
        """
        if not base_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_filename = f"security_insight_report_{timestamp}"
        
        reports = {}
        
        # Generate JSON report
        reports['json'] = self.generate_json_report(
            analysis_result, 
            f"{base_filename}.json"
        )
        
        # Generate Markdown report
        reports['markdown'] = self.generate_markdown_report(
            analysis_result, 
            f"{base_filename}.md"
        )
        
        # Generate HTML report
        reports['html'] = self.generate_html_report(
            analysis_result, 
            f"{base_filename}.html"
        )
        
        # Generate PDF report (if available)
        if REPORTLAB_AVAILABLE:
            pdf_path = self.generate_pdf_report(
                analysis_result, 
                f"{base_filename}.pdf"
            )
            if pdf_path:
                reports['pdf'] = pdf_path
        
        logger.info(f"Generated reports in {len(reports)} formats")
        return reports
    
    def _prepare_report_data(self, 
                           analysis_result: Dict[str, Any],
                           include_metadata: bool) -> Dict[str, Any]:
        """Prepare comprehensive report data"""
        report_data = analysis_result.copy()
        
        if include_metadata:
            metadata = self._generate_report_metadata(analysis_result)
            report_data['report_metadata'] = asdict(metadata)
            report_data['generation_info'] = {
                'generated_by': self.config.analyst_name,
                'company': self.config.company_name,
                'confidentiality_level': self.config.confidentiality_level,
                'generation_timestamp': datetime.now().isoformat(),
                'report_version': '1.0'
            }
        
        return report_data
    
    def _generate_report_metadata(self, analysis_result: Dict[str, Any]) -> ReportMetadata:
        """Generate report metadata"""
        threat_findings = analysis_result.get('threat_findings', [])
        compliance_insights = analysis_result.get('compliance_insights', [])
        behavioral_patterns = analysis_result.get('behavioral_patterns', [])
        recommendations = analysis_result.get('recommendations', [])
        
        # Count findings by severity
        high_severity = sum(1 for f in threat_findings if f.get('severity', '').lower() == 'high')
        medium_severity = sum(1 for f in threat_findings if f.get('severity', '').lower() == 'medium')
        low_severity = sum(1 for f in threat_findings if f.get('severity', '').lower() == 'low')
        
        return ReportMetadata(
            generation_timestamp=datetime.now().isoformat(),
            data_source=analysis_result.get('data_source', 'Unknown'),
            analysis_type='comprehensive',
            confidence_score=analysis_result.get('confidence_scores', {}).get('overall', 'N/A'),
            total_findings=len(threat_findings),
            high_severity_findings=high_severity,
            medium_severity_findings=medium_severity,
            low_severity_findings=low_severity,
            compliance_issues=len(compliance_insights),
            behavioral_patterns=len(behavioral_patterns),
            recommendations_count=len(recommendations)
        )
    
    def _create_markdown_content(self, 
                               analysis_result: Dict[str, Any],
                               include_metadata: bool) -> str:
        """Create Markdown content from analysis result"""
        md_lines = []
        
        # Header
        md_lines.extend([
            f"# {analysis_result.get('report_title', 'Security Insight Report')}",
            "",
            f"**Confidentiality Level:** {self.config.confidentiality_level}",
            f"**Generated By:** {self.config.analyst_name}",
            f"**Company:** {self.config.company_name}",
            ""
        ])
        
        if include_metadata:
            metadata = self._generate_report_metadata(analysis_result)
            md_lines.extend([
                "## Report Metadata",
                "",
                f"- **Generation Date:** {metadata.generation_timestamp}",
                f"- **Data Source:** {metadata.data_source}",
                f"- **Analysis Type:** {metadata.analysis_type}",
                f"- **Overall Confidence:** {metadata.confidence_score}",
                f"- **Total Findings:** {metadata.total_findings}",
                f"- **High Severity:** {metadata.high_severity_findings}",
                f"- **Medium Severity:** {metadata.medium_severity_findings}",
                f"- **Low Severity:** {metadata.low_severity_findings}",
                f"- **Compliance Issues:** {metadata.compliance_issues}",
                f"- **Behavioral Patterns:** {metadata.behavioral_patterns}",
                f"- **Recommendations:** {metadata.recommendations_count}",
                ""
            ])
        
        # Executive Summary
        md_lines.extend([
            "## Executive Summary",
            "",
            analysis_result.get('executive_summary', 'No executive summary available.'),
            ""
        ])
        
        # Data Overview
        md_lines.extend([
            "## Data Overview",
            "",
            analysis_result.get('data_overview', 'No data overview available.'),
            ""
        ])
        
        # Threat Findings
        threat_findings = analysis_result.get('threat_findings', [])
        if threat_findings:
            md_lines.extend([
                "## Threat Findings",
                ""
            ])
            
            # Group by severity
            high_findings = [f for f in threat_findings if f.get('severity', '').lower() == 'high']
            medium_findings = [f for f in threat_findings if f.get('severity', '').lower() == 'medium']
            low_findings = [f for f in threat_findings if f.get('severity', '').lower() == 'low']
            
            if high_findings:
                md_lines.extend(["### High Severity Findings", ""])
                for i, finding in enumerate(high_findings, 1):
                    md_lines.extend(self._format_threat_finding(finding, i))
            
            if medium_findings:
                md_lines.extend(["### Medium Severity Findings", ""])
                for i, finding in enumerate(medium_findings, 1):
                    md_lines.extend(self._format_threat_finding(finding, i))
            
            if low_findings:
                md_lines.extend(["### Low Severity Findings", ""])
                for i, finding in enumerate(low_findings, 1):
                    md_lines.extend(self._format_threat_finding(finding, i))
        
        # Compliance Insights
        compliance_insights = analysis_result.get('compliance_insights', [])
        if compliance_insights:
            md_lines.extend([
                "## Compliance Insights",
                ""
            ])
            for i, insight in enumerate(compliance_insights, 1):
                md_lines.extend(self._format_compliance_insight(insight, i))
        
        # Behavioral Patterns
        behavioral_patterns = analysis_result.get('behavioral_patterns', [])
        if behavioral_patterns:
            md_lines.extend([
                "## Behavioral Patterns",
                ""
            ])
            for i, pattern in enumerate(behavioral_patterns, 1):
                md_lines.extend(self._format_behavioral_pattern(pattern, i))
        
        # Recommendations
        recommendations = analysis_result.get('recommendations', [])
        if recommendations:
            md_lines.extend([
                "## Strategic Recommendations",
                ""
            ])
            for i, rec in enumerate(recommendations, 1):
                md_lines.extend([f"{i}. {rec}", ""])
        
        # Confidence Scores
        confidence_scores = analysis_result.get('confidence_scores', {})
        if confidence_scores:
            md_lines.extend([
                "## Analysis Confidence",
                ""
            ])
            for category, score in confidence_scores.items():
                md_lines.extend([f"- **{category.title()}:** {score}", ""])
        
        # Footer
        md_lines.extend([
            "",
            "---",
            f"*Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} by {self.config.analyst_name}*",
            f"*Confidentiality Level: {self.config.confidentiality_level}*"
        ])
        
        return "\n".join(md_lines)
    
    def _format_threat_finding(self, finding: Dict[str, Any], index: int) -> List[str]:
        """Format threat finding for markdown"""
        lines = [
            f"### {index}. {finding.get('description', 'Unknown threat')}",
            f"**Severity:** {finding.get('severity', 'Unknown')}",
            f"**Category:** {finding.get('category', 'Unknown')}",
            f"**Confidence:** {finding.get('confidence', 0):.1%}",
            f"**Evidence:** {finding.get('evidence', 'No evidence provided')}",
            f"**Recommendation:** {finding.get('recommendation', 'No recommendation provided')}",
            ""
        ]
        return lines
    
    def _format_compliance_insight(self, insight: Dict[str, Any], index: int) -> List[str]:
        """Format compliance insight for markdown"""
        lines = [
            f"### {index}. {insight.get('issue', 'Unknown compliance issue')}",
            f"**Regulation:** {insight.get('regulation', 'Unknown')}",
            f"**Severity:** {insight.get('severity', 'Unknown')}",
            f"**Evidence:** {insight.get('evidence', 'No evidence provided')}",
            f"**Recommendation:** {insight.get('recommendation', 'No recommendation provided')}",
            ""
        ]
        return lines
    
    def _format_behavioral_pattern(self, pattern: Dict[str, Any], index: int) -> List[str]:
        """Format behavioral pattern for markdown"""
        lines = [
            f"### {index}. {pattern.get('pattern', 'Unknown pattern')}",
            f"**Possible Cause:** {pattern.get('possible_cause', 'Unknown')}",
            f"**Impact:** {pattern.get('impact', 'Unknown')}",
            f"**Frequency:** {pattern.get('frequency', 'Unknown')}",
            f"**Timeframe:** {pattern.get('timeframe', 'Unknown')}",
            ""
        ]
        return lines
    
    def _create_html_content(self, 
                           analysis_result: Dict[str, Any],
                           include_metadata: bool) -> str:
        """Create HTML content from analysis result"""
        html_lines = [
            "<!DOCTYPE html>",
            "<html lang='en'>",
            "<head>",
            "    <meta charset='UTF-8'>",
            "    <meta name='viewport' content='width=device-width, initial-scale=1.0'>",
            f"    <title>{analysis_result.get('report_title', 'Security Insight Report')}</title>",
            "    <style>",
            self._get_css_styles(),
            "    </style>",
            "</head>",
            "<body>",
            "    <div class='container'>",
            f"        <header class='report-header'>",
            f"            <h1>{analysis_result.get('report_title', 'Security Insight Report')}</h1>",
            f"            <div class='header-info'>",
            f"                <p><strong>Confidentiality:</strong> {self.config.confidentiality_level}</p>",
            f"                <p><strong>Generated By:</strong> {self.config.analyst_name}</p>",
            f"                <p><strong>Company:</strong> {self.config.company_name}</p>",
            f"                <p><strong>Date:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>",
            f"            </div>",
            f"        </header>",
            ""
        ]
        
        # Add content sections
        html_lines.extend(self._create_html_sections(analysis_result, include_metadata))
        
        # Close HTML
        html_lines.extend([
            "    </div>",
            "</body>",
            "</html>"
        ])
        
        return "\n".join(html_lines)
    
    def _get_css_styles(self) -> str:
        """Get CSS styles for HTML report"""
        return """
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .report-header {
            border-bottom: 3px solid #2c3e50;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }
        .report-header h1 {
            color: #2c3e50;
            margin: 0;
            font-size: 2.5em;
        }
        .header-info {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 10px;
            margin-top: 15px;
        }
        .header-info p {
            margin: 5px 0;
            color: #666;
        }
        h2 {
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
            margin-top: 40px;
        }
        h3 {
            color: #34495e;
            margin-top: 30px;
        }
        .finding {
            background: #f8f9fa;
            border-left: 4px solid #3498db;
            padding: 15px;
            margin: 15px 0;
            border-radius: 0 4px 4px 0;
        }
        .finding.high {
            border-left-color: #e74c3c;
            background: #fdf2f2;
        }
        .finding.medium {
            border-left-color: #f39c12;
            background: #fef9e7;
        }
        .finding.low {
            border-left-color: #27ae60;
            background: #f0f9f0;
        }
        .severity-badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            font-weight: bold;
            text-transform: uppercase;
        }
        .severity-high {
            background: #e74c3c;
            color: white;
        }
        .severity-medium {
            background: #f39c12;
            color: white;
        }
        .severity-low {
            background: #27ae60;
            color: white;
        }
        .confidence-score {
            font-weight: bold;
            color: #3498db;
        }
        .recommendations {
            background: #e8f4fd;
            border: 1px solid #3498db;
            border-radius: 4px;
            padding: 20px;
            margin: 20px 0;
        }
        .recommendations ol {
            margin: 0;
        }
        .confidence-scores {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }
        .confidence-item {
            text-align: center;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 4px;
        }
        .confidence-item .score {
            font-size: 1.5em;
            font-weight: bold;
            color: #3498db;
        }
        """
    
    def _create_html_sections(self, 
                            analysis_result: Dict[str, Any],
                            include_metadata: bool) -> List[str]:
        """Create HTML sections for the report"""
        sections = []
        
        # Executive Summary
        sections.extend([
            "        <section class='executive-summary'>",
            "            <h2>Executive Summary</h2>",
            f"            <p>{analysis_result.get('executive_summary', 'No executive summary available.')}</p>",
            "        </section>",
            ""
        ])
        
        # Data Overview
        sections.extend([
            "        <section class='data-overview'>",
            "            <h2>Data Overview</h2>",
            f"            <p>{analysis_result.get('data_overview', 'No data overview available.')}</p>",
            "        </section>",
            ""
        ])
        
        # Threat Findings
        threat_findings = analysis_result.get('threat_findings', [])
        if threat_findings:
            sections.extend([
                "        <section class='threat-findings'>",
                "            <h2>Threat Findings</h2>",
                ""
            ])
            
            for i, finding in enumerate(threat_findings, 1):
                severity = finding.get('severity', '').lower()
                sections.extend([
                    f"            <div class='finding {severity}'>",
                    f"                <h3>{i}. {finding.get('description', 'Unknown threat')}</h3>",
                    f"                <p><span class='severity-badge severity-{severity}'>{finding.get('severity', 'Unknown')}</span></p>",
                    f"                <p><strong>Category:</strong> {finding.get('category', 'Unknown')}</p>",
                    f"                <p><strong>Confidence:</strong> <span class='confidence-score'>{finding.get('confidence', 0):.1%}</span></p>",
                    f"                <p><strong>Evidence:</strong> {finding.get('evidence', 'No evidence provided')}</p>",
                    f"                <p><strong>Recommendation:</strong> {finding.get('recommendation', 'No recommendation provided')}</p>",
                    "            </div>",
                    ""
                ])
            
            sections.append("        </section>")
        
        # Recommendations
        recommendations = analysis_result.get('recommendations', [])
        if recommendations:
            sections.extend([
                "        <section class='recommendations'>",
                "            <h2>Strategic Recommendations</h2>",
                "            <div class='recommendations'>",
                "                <ol>"
            ])
            
            for rec in recommendations:
                sections.append(f"                    <li>{rec}</li>")
            
            sections.extend([
                "                </ol>",
                "            </div>",
                "        </section>",
                ""
            ])
        
        # Confidence Scores
        confidence_scores = analysis_result.get('confidence_scores', {})
        if confidence_scores:
            sections.extend([
                "        <section class='confidence-scores'>",
                "            <h2>Analysis Confidence</h2>",
                "            <div class='confidence-scores'>"
            ])
            
            for category, score in confidence_scores.items():
                sections.extend([
                    "                <div class='confidence-item'>",
                    f"                    <div class='score'>{score}</div>",
                    f"                    <div>{category.title()}</div>",
                    "                </div>"
                ])
            
            sections.extend([
                "            </div>",
                "        </section>",
                ""
            ])
        
        return sections
    
    def _create_pdf_content(self, 
                          analysis_result: Dict[str, Any],
                          output_path: str,
                          include_metadata: bool):
        """Create PDF content using ReportLab"""
        if not REPORTLAB_AVAILABLE:
            return
        
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        story.append(Paragraph(analysis_result.get('report_title', 'Security Insight Report'), title_style))
        story.append(Spacer(1, 20))
        
        # Header info
        header_info = [
            f"Generated By: {self.config.analyst_name}",
            f"Company: {self.config.company_name}",
            f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Confidentiality: {self.config.confidentiality_level}"
        ]
        
        for info in header_info:
            story.append(Paragraph(info, styles['Normal']))
        
        story.append(Spacer(1, 30))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", styles['Heading2']))
        story.append(Paragraph(analysis_result.get('executive_summary', 'No executive summary available.'), styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Data Overview
        story.append(Paragraph("Data Overview", styles['Heading2']))
        story.append(Paragraph(analysis_result.get('data_overview', 'No data overview available.'), styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Threat Findings
        threat_findings = analysis_result.get('threat_findings', [])
        if threat_findings:
            story.append(Paragraph("Threat Findings", styles['Heading2']))
            
            for i, finding in enumerate(threat_findings, 1):
                finding_text = f"""
                <b>{i}. {finding.get('description', 'Unknown threat')}</b><br/>
                <b>Severity:</b> {finding.get('severity', 'Unknown')}<br/>
                <b>Category:</b> {finding.get('category', 'Unknown')}<br/>
                <b>Confidence:</b> {finding.get('confidence', 0):.1%}<br/>
                <b>Evidence:</b> {finding.get('evidence', 'No evidence provided')}<br/>
                <b>Recommendation:</b> {finding.get('recommendation', 'No recommendation provided')}<br/>
                """
                story.append(Paragraph(finding_text, styles['Normal']))
                story.append(Spacer(1, 15))
        
        # Recommendations
        recommendations = analysis_result.get('recommendations', [])
        if recommendations:
            story.append(Paragraph("Strategic Recommendations", styles['Heading2']))
            
            for i, rec in enumerate(recommendations, 1):
                story.append(Paragraph(f"{i}. {rec}", styles['Normal']))
                story.append(Spacer(1, 10))
        
        # Build PDF
        doc.build(story)

def main():
    """Example usage of the Advanced Report Generator"""
    # Sample analysis result
    sample_analysis = {
        "report_title": "Security Insight Report - Sample Analysis",
        "executive_summary": "This is a sample security analysis report demonstrating the capabilities of the Gemini Integration Layer.",
        "data_overview": "Analysis of processed security data containing various threat indicators and compliance issues.",
        "threat_findings": [
            {
                "description": "Multiple failed login attempts detected",
                "severity": "High",
                "evidence": "25 failed attempts from IP 192.168.1.100",
                "category": "Access",
                "confidence": 0.95,
                "recommendation": "Implement account lockout policy"
            },
            {
                "description": "Unusual data access pattern",
                "severity": "Medium",
                "evidence": "Access to sensitive files outside business hours",
                "category": "Data",
                "confidence": 0.78,
                "recommendation": "Review access logs and implement time-based restrictions"
            }
        ],
        "compliance_insights": [
            {
                "issue": "Personal data processing without explicit consent",
                "regulation": "GDPR",
                "recommendation": "Implement consent management system",
                "severity": "High",
                "evidence": "Email addresses processed without opt-in consent"
            }
        ],
        "behavioral_patterns": [
            {
                "pattern": "Increased access during off-hours",
                "possible_cause": "Potential insider threat or compromised account",
                "impact": "Data exposure risk",
                "frequency": "Daily",
                "timeframe": "Last 30 days"
            }
        ],
        "recommendations": [
            "Implement multi-factor authentication",
            "Review and update access control policies",
            "Conduct security awareness training",
            "Implement data loss prevention tools"
        ],
        "confidence_scores": {
            "overall": "85%",
            "threat_analysis": "90%",
            "compliance": "80%",
            "behavioral_analysis": "75%"
        }
    }
    
    # Initialize report generator
    config = ReportConfig(
        output_dir="sample_reports",
        company_name="Sample Security Company",
        analyst_name="AI Security Analyst",
        confidentiality_level="CONFIDENTIAL"
    )
    
    generator = AdvancedReportGenerator(config)
    
    # Generate reports in all formats
    reports = generator.generate_all_formats(sample_analysis, "sample_security_report")
    
    print("Reports generated successfully!")
    for format_type, file_path in reports.items():
        print(f"- {format_type.upper()}: {file_path}")

if __name__ == "__main__":
    main()
