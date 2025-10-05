#!/usr/bin/env python3
"""
Gemini Integration Layer for Security Insight Analysis
Analyzes processed data and generates detailed insight reports for security consultants

This module integrates with the existing file processing backend to:
1. Receive processed data (sanitized fields, timestamps, user actions, access logs, etc.)
2. Send structured data to Gemini 1.5 Pro API for analysis
3. Generate comprehensive security insight reports in JSON/Markdown format
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from pathlib import Path
import google.generativeai as genai
from dataclasses import dataclass, asdict
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ThreatFinding:
    """Data class for threat findings"""
    description: str
    severity: str  # High, Medium, Low
    evidence: str
    category: str  # Access, Network, Data, Compliance
    confidence: float
    recommendation: str

@dataclass
class ComplianceInsight:
    """Data class for compliance insights"""
    issue: str
    regulation: str  # GDPR, HIPAA, ISO27001, SOX, etc.
    recommendation: str
    severity: str
    evidence: str

@dataclass
class BehavioralPattern:
    """Data class for behavioral patterns"""
    pattern: str
    possible_cause: str
    impact: str
    frequency: str
    timeframe: str

@dataclass
class InsightReport:
    """Data class for the complete insight report"""
    report_title: str
    executive_summary: str
    data_overview: str
    threat_findings: List[ThreatFinding]
    compliance_insights: List[ComplianceInsight]
    behavioral_patterns: List[BehavioralPattern]
    recommendations: List[str]
    confidence_scores: Dict[str, str]
    analysis_timestamp: str
    data_source: str
    analyst_notes: Optional[str] = None

class SecurityAnalysisPrompts:
    """Collection of carefully engineered prompts for Gemini analysis"""
    
    @staticmethod
    def get_security_analysis_prompt(data_summary: str) -> str:
        """Main security analysis prompt for Gemini"""
        return f"""
You are a senior cybersecurity intelligence analyst with expertise in threat detection, compliance analysis, and behavioral pattern recognition.

Analyze the following processed dataset and generate a comprehensive security insight report. The data has been cleansed and contains sanitized fields like timestamps, user actions, access logs, IPs, event categories, and severity levels.

Dataset Summary:
{data_summary}

INSTRUCTIONS:
1. **Executive Summary**: Provide a high-level overview of key findings and overall security posture
2. **Data Overview**: Analyze volume, key categories, anomalies, and data quality
3. **Threat Findings**: Identify potential security threats with severity levels (High/Medium/Low)
4. **Compliance Insights**: Check against GDPR, HIPAA, ISO27001, SOX, and other relevant regulations
5. **Behavioral Patterns**: Detect unusual access patterns, timing anomalies, or suspicious activities
6. **Strategic Recommendations**: Provide actionable security recommendations
7. **Confidence Scores**: Rate your confidence in each analysis section (0-100%)

ANALYSIS REQUIREMENTS:
- Focus on actionable insights for security consultants
- Provide specific evidence for each finding
- Consider both technical and business impact
- Maintain professional, analytical tone
- Be thorough but concise

OUTPUT FORMAT:
Return ONLY valid JSON matching this exact schema:
{{
  "report_title": "Cyber Data Insight Report",
  "executive_summary": "string",
  "data_overview": "string", 
  "threat_findings": [
    {{
      "description": "string",
      "severity": "High|Medium|Low",
      "evidence": "string",
      "category": "Access|Network|Data|Compliance",
      "confidence": 0.0-1.0,
      "recommendation": "string"
    }}
  ],
  "compliance_insights": [
    {{
      "issue": "string",
      "regulation": "string",
      "recommendation": "string", 
      "severity": "High|Medium|Low",
      "evidence": "string"
    }}
  ],
  "behavioral_patterns": [
    {{
      "pattern": "string",
      "possible_cause": "string",
      "impact": "string",
      "frequency": "string",
      "timeframe": "string"
    }}
  ],
  "recommendations": ["string"],
  "confidence_scores": {{
    "overall": "string",
    "threat_analysis": "string", 
    "compliance": "string",
    "behavioral_analysis": "string"
  }}
}}

CRITICAL: Output ONLY the JSON object, no additional text or formatting.
"""

    @staticmethod
    def get_threat_focus_prompt(data_summary: str) -> str:
        """Specialized prompt for threat-focused analysis"""
        return f"""
You are a threat intelligence analyst specializing in advanced persistent threats and insider risks.

Analyze this security dataset for:
- Unusual access patterns
- Privilege escalation indicators  
- Data exfiltration signals
- Insider threat behaviors
- External attack vectors

Data: {data_summary}

Focus on high-severity threats and provide specific indicators of compromise.
Return JSON format with threat_findings as primary focus.
"""

    @staticmethod
    def get_compliance_focus_prompt(data_summary: str) -> str:
        """Specialized prompt for compliance-focused analysis"""
        return f"""
You are a compliance officer specializing in data protection regulations.

Analyze this dataset for compliance violations in:
- GDPR (data processing, consent, breach notification)
- HIPAA (health data protection)
- ISO27001 (information security management)
- SOX (financial controls)
- PCI DSS (payment card data)

Data: {data_summary}

Focus on regulatory compliance gaps and remediation steps.
Return JSON format with compliance_insights as primary focus.
"""

class GeminiInsightAnalyzer:
    """Main class for analyzing processed data with Gemini AI"""
    
    def __init__(self, api_key: str = None, model_name: str = 'gemini-1.5-pro'):
        """
        Initialize the Gemini Insight Analyzer
        
        Args:
            api_key: Google Gemini API key
            model_name: Gemini model to use for analysis
        """
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        self.model_name = model_name
        self.model = None
        self.prompts = SecurityAnalysisPrompts()
        
        if self.api_key:
            self._initialize_model()
        else:
            logger.warning("No Gemini API key provided. Analysis will be limited.")
    
    def _initialize_model(self):
        """Initialize Gemini model with fallback options"""
        try:
            genai.configure(api_key=self.api_key)
            
            # Try different model names in order of preference
            model_names = [
                'gemini-1.5-pro',
                'gemini-1.5-flash', 
                'models/gemini-1.5-pro',
                'models/gemini-1.5-flash',
                'gemini-2.0-flash'
            ]
            
            for model_name in model_names:
                try:
                    self.model = genai.GenerativeModel(model_name)
                    logger.info(f"Gemini model initialized: {model_name}")
                    break
                except Exception as e:
                    logger.debug(f"Failed to load {model_name}: {e}")
                    continue
            
            if self.model is None:
                logger.error("Failed to initialize any Gemini model")
                
        except Exception as e:
            logger.error(f"Failed to configure Gemini: {e}")
            self.model = None
    
    def analyze_processed_data(self, 
                             processed_data: Dict[str, Any],
                             analysis_type: str = 'comprehensive',
                             custom_prompt: Optional[str] = None) -> InsightReport:
        """
        Analyze processed data and generate insight report
        
        Args:
            processed_data: Processed data from existing backend
            analysis_type: Type of analysis ('comprehensive', 'threat_focused', 'compliance_focused')
            custom_prompt: Optional custom prompt override
            
        Returns:
            InsightReport object with analysis results
        """
        if not self.model:
            logger.error("Gemini model not available. Cannot perform analysis.")
            return self._create_fallback_report(processed_data)
        
        try:
            # Prepare data summary for analysis
            data_summary = self._prepare_data_summary(processed_data)
            
            # Select appropriate prompt
            if custom_prompt:
                prompt = custom_prompt
            elif analysis_type == 'threat_focused':
                prompt = self.prompts.get_threat_focus_prompt(data_summary)
            elif analysis_type == 'compliance_focused':
                prompt = self.prompts.get_compliance_focus_prompt(data_summary)
            else:
                prompt = self.prompts.get_security_analysis_prompt(data_summary)
            
            # Generate analysis with Gemini
            logger.info(f"Generating {analysis_type} analysis with Gemini...")
            response = self.model.generate_content(prompt)
            
            if not response.text:
                logger.error("Empty response from Gemini")
                return self._create_fallback_report(processed_data)
            
            # Parse JSON response
            analysis_result = self._parse_gemini_response(response.text)
            
            # Convert to InsightReport object
            insight_report = self._create_insight_report(analysis_result, processed_data)
            
            logger.info("Analysis completed successfully")
            return insight_report
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            return self._create_fallback_report(processed_data)
    
    def _prepare_data_summary(self, processed_data: Dict[str, Any]) -> str:
        """Prepare a comprehensive data summary for Gemini analysis"""
        summary_parts = []
        
        # Extract key information from processed data
        if 'file_info' in processed_data:
            file_info = processed_data['file_info']
            summary_parts.append(f"File Information: {file_info.get('filename', 'Unknown')} ({file_info.get('file_type', 'Unknown type')})")
        
        if 'processing_summary' in processed_data:
            proc_summary = processed_data['processing_summary']
            summary_parts.append(f"Processing Summary: {proc_summary.get('total_pii_detected', 0)} PII items, {proc_summary.get('total_logos_detected', 0)} logos detected")
        
        if 'content_extraction' in processed_data:
            content = processed_data['content_extraction']
            if isinstance(content, dict) and 'page_texts' in content:
                # Extract key text content (first 1000 chars)
                page_texts = content['page_texts']
                combined_text = " ".join(page_texts.values())
                summary_parts.append(f"Content Preview: {combined_text[:1000]}...")
        
        if 'pii_detections' in processed_data:
            pii_detections = processed_data['pii_detections']
            if pii_detections:
                pii_types = {}
                for detection in pii_detections:
                    pii_type = detection.get('type', 'unknown')
                    pii_types[pii_type] = pii_types.get(pii_type, 0) + 1
                summary_parts.append(f"PII Detected: {dict(pii_types)}")
        
        if 'security_findings' in processed_data:
            security_findings = processed_data['security_findings']
            if security_findings:
                summary_parts.append(f"Security Findings: {len(security_findings)} items identified")
        
        # Add metadata
        summary_parts.append(f"Analysis Timestamp: {datetime.now().isoformat()}")
        
        return "\n".join(summary_parts)
    
    def _parse_gemini_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Gemini response and extract JSON"""
        try:
            # Clean the response text
            cleaned_text = response_text.strip()
            
            # Remove any markdown formatting
            if cleaned_text.startswith('```json'):
                cleaned_text = cleaned_text[7:]
            if cleaned_text.endswith('```'):
                cleaned_text = cleaned_text[:-3]
            
            # Parse JSON
            analysis_result = json.loads(cleaned_text)
            return analysis_result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response as JSON: {e}")
            logger.error(f"Response text: {response_text[:500]}...")
            
            # Try to extract JSON from the response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass
            
            # Return fallback structure
            return self._create_fallback_analysis()
    
    def _create_insight_report(self, analysis_result: Dict[str, Any], processed_data: Dict[str, Any]) -> InsightReport:
        """Convert analysis result to InsightReport object"""
        try:
            # Extract data source information
            data_source = "Unknown"
            if 'file_info' in processed_data:
                data_source = processed_data['file_info'].get('filename', 'Unknown')
            
            # Convert threat findings
            threat_findings = []
            for finding in analysis_result.get('threat_findings', []):
                threat_findings.append(ThreatFinding(
                    description=finding.get('description', ''),
                    severity=finding.get('severity', 'Low'),
                    evidence=finding.get('evidence', ''),
                    category=finding.get('category', 'General'),
                    confidence=finding.get('confidence', 0.5),
                    recommendation=finding.get('recommendation', '')
                ))
            
            # Convert compliance insights
            compliance_insights = []
            for insight in analysis_result.get('compliance_insights', []):
                compliance_insights.append(ComplianceInsight(
                    issue=insight.get('issue', ''),
                    regulation=insight.get('regulation', ''),
                    recommendation=insight.get('recommendation', ''),
                    severity=insight.get('severity', 'Low'),
                    evidence=insight.get('evidence', '')
                ))
            
            # Convert behavioral patterns
            behavioral_patterns = []
            for pattern in analysis_result.get('behavioral_patterns', []):
                behavioral_patterns.append(BehavioralPattern(
                    pattern=pattern.get('pattern', ''),
                    possible_cause=pattern.get('possible_cause', ''),
                    impact=pattern.get('impact', ''),
                    frequency=pattern.get('frequency', ''),
                    timeframe=pattern.get('timeframe', '')
                ))
            
            return InsightReport(
                report_title=analysis_result.get('report_title', 'Cyber Data Insight Report'),
                executive_summary=analysis_result.get('executive_summary', ''),
                data_overview=analysis_result.get('data_overview', ''),
                threat_findings=threat_findings,
                compliance_insights=compliance_insights,
                behavioral_patterns=behavioral_patterns,
                recommendations=analysis_result.get('recommendations', []),
                confidence_scores=analysis_result.get('confidence_scores', {}),
                analysis_timestamp=datetime.now().isoformat(),
                data_source=data_source
            )
            
        except Exception as e:
            logger.error(f"Failed to create insight report: {e}")
            return self._create_fallback_report(processed_data)
    
    def _create_fallback_report(self, processed_data: Dict[str, Any]) -> InsightReport:
        """Create a fallback report when Gemini analysis fails"""
        logger.warning("Creating fallback report due to analysis failure")
        
        return InsightReport(
            report_title="Fallback Security Analysis Report",
            executive_summary="Analysis completed using fallback methods due to Gemini API unavailability.",
            data_overview=f"Processed data contains {processed_data.get('processing_summary', {}).get('total_pii_detected', 0)} PII items.",
            threat_findings=[],
            compliance_insights=[],
            behavioral_patterns=[],
            recommendations=["Enable Gemini API for enhanced analysis", "Review processed data manually"],
            confidence_scores={"overall": "30%", "threat_analysis": "20%", "compliance": "25%", "behavioral_analysis": "15%"},
            analysis_timestamp=datetime.now().isoformat(),
            data_source=processed_data.get('file_info', {}).get('filename', 'Unknown')
        )
    
    def _create_fallback_analysis(self) -> Dict[str, Any]:
        """Create fallback analysis structure"""
        return {
            "report_title": "Fallback Analysis Report",
            "executive_summary": "Analysis completed with limited capabilities",
            "data_overview": "Basic data processing completed",
            "threat_findings": [],
            "compliance_insights": [],
            "behavioral_patterns": [],
            "recommendations": ["Enable Gemini API for full analysis"],
            "confidence_scores": {
                "overall": "30%",
                "threat_analysis": "20%", 
                "compliance": "25%",
                "behavioral_analysis": "15%"
            }
        }

class InsightReportGenerator:
    """Generate reports in various formats (JSON, Markdown, PDF)"""
    
    def __init__(self):
        self.template_dir = Path(__file__).parent / "report_templates"
        self.template_dir.mkdir(exist_ok=True)
    
    def generate_json_report(self, insight_report: InsightReport, output_path: str = None) -> str:
        """Generate JSON format report"""
        if not output_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"insight_report_{timestamp}.json"
        
        report_dict = asdict(insight_report)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_dict, f, indent=2, ensure_ascii=False)
        
        logger.info(f"JSON report generated: {output_path}")
        return output_path
    
    def generate_markdown_report(self, insight_report: InsightReport, output_path: str = None) -> str:
        """Generate Markdown format report"""
        if not output_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"insight_report_{timestamp}.md"
        
        md_content = self._create_markdown_content(insight_report)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        logger.info(f"Markdown report generated: {output_path}")
        return output_path
    
    def _create_markdown_content(self, insight_report: InsightReport) -> str:
        """Create Markdown content from insight report"""
        md_lines = [
            f"# {insight_report.report_title}",
            "",
            f"**Analysis Date:** {insight_report.analysis_timestamp}",
            f"**Data Source:** {insight_report.data_source}",
            "",
            "## Executive Summary",
            "",
            insight_report.executive_summary,
            "",
            "## Data Overview", 
            "",
            insight_report.data_overview,
            ""
        ]
        
        # Threat Findings
        if insight_report.threat_findings:
            md_lines.extend([
                "## Threat Findings",
                ""
            ])
            for i, finding in enumerate(insight_report.threat_findings, 1):
                md_lines.extend([
                    f"### {i}. {finding.description}",
                    f"**Severity:** {finding.severity}",
                    f"**Category:** {finding.category}",
                    f"**Confidence:** {finding.confidence:.1%}",
                    f"**Evidence:** {finding.evidence}",
                    f"**Recommendation:** {finding.recommendation}",
                    ""
                ])
        
        # Compliance Insights
        if insight_report.compliance_insights:
            md_lines.extend([
                "## Compliance Insights",
                ""
            ])
            for i, insight in enumerate(insight_report.compliance_insights, 1):
                md_lines.extend([
                    f"### {i}. {insight.issue}",
                    f"**Regulation:** {insight.regulation}",
                    f"**Severity:** {insight.severity}",
                    f"**Evidence:** {insight.evidence}",
                    f"**Recommendation:** {insight.recommendation}",
                    ""
                ])
        
        # Behavioral Patterns
        if insight_report.behavioral_patterns:
            md_lines.extend([
                "## Behavioral Patterns",
                ""
            ])
            for i, pattern in enumerate(insight_report.behavioral_patterns, 1):
                md_lines.extend([
                    f"### {i}. {pattern.pattern}",
                    f"**Possible Cause:** {pattern.possible_cause}",
                    f"**Impact:** {pattern.impact}",
                    f"**Frequency:** {pattern.frequency}",
                    f"**Timeframe:** {pattern.timeframe}",
                    ""
                ])
        
        # Recommendations
        if insight_report.recommendations:
            md_lines.extend([
                "## Strategic Recommendations",
                ""
            ])
            for i, rec in enumerate(insight_report.recommendations, 1):
                md_lines.extend([f"{i}. {rec}", ""])
        
        # Confidence Scores
        if insight_report.confidence_scores:
            md_lines.extend([
                "## Analysis Confidence",
                ""
            ])
            for category, score in insight_report.confidence_scores.items():
                md_lines.extend([f"- **{category.title()}:** {score}", ""])
        
        return "\n".join(md_lines)

def main():
    """Example usage of the Gemini Insight Layer"""
    # Initialize analyzer
    analyzer = GeminiInsightAnalyzer()
    
    # Example processed data (replace with actual data from your backend)
    sample_processed_data = {
        "file_info": {
            "filename": "security_logs.pdf",
            "file_type": ".pdf",
            "file_size": 1024000
        },
        "processing_summary": {
            "total_pii_detected": 15,
            "total_logos_detected": 2,
            "total_security_findings": 8
        },
        "content_extraction": {
            "page_texts": {
                "0": "Access logs show multiple failed login attempts from IP 192.168.1.100..."
            }
        },
        "pii_detections": [
            {"type": "email", "text": "admin@company.com", "confidence": 0.9},
            {"type": "phone", "text": "555-123-4567", "confidence": 0.8}
        ],
        "security_findings": [
            {"type": "failed_login", "severity": "high", "count": 25},
            {"type": "privilege_escalation", "severity": "medium", "count": 3}
        ]
    }
    
    # Analyze data
    insight_report = analyzer.analyze_processed_data(sample_processed_data)
    
    # Generate reports
    report_generator = InsightReportGenerator()
    json_report = report_generator.generate_json_report(insight_report)
    md_report = report_generator.generate_markdown_report(insight_report)
    
    print(f"Analysis completed. Reports generated:")
    print(f"- JSON: {json_report}")
    print(f"- Markdown: {md_report}")

if __name__ == "__main__":
    main()
