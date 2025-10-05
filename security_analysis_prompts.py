#!/usr/bin/env python3
"""
Security Analysis Prompt Templates
Carefully engineered prompts for different types of security analysis with Gemini

This module contains specialized prompts for:
- Comprehensive security analysis
- Threat-focused analysis  
- Compliance-focused analysis
- Custom analysis scenarios
"""

from typing import Dict, List, Any
import json

class SecurityAnalysisPrompts:
    """Collection of carefully engineered prompts for Gemini analysis"""
    
    @staticmethod
    def get_comprehensive_analysis_prompt(data_summary: str, analysis_context: Dict[str, Any] = None) -> str:
        """
        Main comprehensive security analysis prompt
        
        Args:
            data_summary: Processed data summary
            analysis_context: Additional context for analysis
            
        Returns:
            Formatted prompt for Gemini
        """
        context_info = ""
        if analysis_context:
            context_info = f"\nAdditional Context:\n{json.dumps(analysis_context, indent=2)}"
        
        return f"""
You are a senior cybersecurity intelligence analyst with 15+ years of experience in threat detection, compliance analysis, and behavioral pattern recognition. You specialize in analyzing processed security data to identify risks and provide actionable insights for security consultants.

TASK: Analyze the following processed dataset and generate a comprehensive security insight report.

DATASET SUMMARY:
{data_summary}{context_info}

ANALYSIS REQUIREMENTS:

1. **Executive Summary** (2-3 paragraphs):
   - High-level overview of security posture
   - Key findings and their business impact
   - Overall risk assessment

2. **Data Overview** (detailed analysis):
   - Data volume, quality, and completeness
   - Key categories and patterns identified
   - Anomalies and outliers detected
   - Data processing artifacts

3. **Threat Findings** (prioritized by severity):
   - Identify potential security threats
   - Assess severity: High (immediate action), Medium (monitor), Low (informational)
   - Provide specific evidence and indicators
   - Categorize by: Access, Network, Data, Compliance, Insider, External

4. **Compliance Insights** (regulation-specific):
   - GDPR: Data processing, consent, breach notification requirements
   - HIPAA: Health data protection and access controls
   - ISO27001: Information security management controls
   - SOX: Financial controls and audit trails
   - PCI DSS: Payment card data security
   - Industry-specific regulations

5. **Behavioral Patterns** (anomaly detection):
   - Unusual access patterns or timing
   - Privilege escalation indicators
   - Data exfiltration signals
   - Insider threat behaviors
   - External attack patterns

6. **Strategic Recommendations** (actionable):
   - Immediate actions required
   - Medium-term improvements
   - Long-term strategic initiatives
   - Technology and process recommendations

7. **Confidence Scores** (0-100%):
   - Overall analysis confidence
   - Threat analysis confidence
   - Compliance assessment confidence
   - Behavioral analysis confidence

ANALYSIS STANDARDS:
- Focus on actionable insights for security consultants
- Provide specific evidence for each finding
- Consider both technical and business impact
- Maintain professional, analytical tone
- Be thorough but concise
- Prioritize findings by risk level

OUTPUT FORMAT:
Return ONLY valid JSON matching this exact schema:
{{
  "report_title": "Cyber Data Insight Report - [Date/Context]",
  "executive_summary": "Comprehensive summary of findings and recommendations...",
  "data_overview": "Detailed analysis of data characteristics, volume, and quality...",
  "threat_findings": [
    {{
      "description": "Specific threat description",
      "severity": "High|Medium|Low",
      "evidence": "Specific evidence supporting the finding",
      "category": "Access|Network|Data|Compliance|Insider|External",
      "confidence": 0.85,
      "recommendation": "Specific actionable recommendation"
    }}
  ],
  "compliance_insights": [
    {{
      "issue": "Specific compliance issue identified",
      "regulation": "GDPR|HIPAA|ISO27001|SOX|PCI DSS|Other",
      "recommendation": "Specific remediation step",
      "severity": "High|Medium|Low",
      "evidence": "Supporting evidence for the compliance gap"
    }}
  ],
  "behavioral_patterns": [
    {{
      "pattern": "Description of unusual pattern",
      "possible_cause": "Potential root cause analysis",
      "impact": "Business/security impact assessment",
      "frequency": "How often this pattern occurs",
      "timeframe": "When this pattern was observed"
    }}
  ],
  "recommendations": [
    "Specific actionable recommendation 1",
    "Specific actionable recommendation 2"
  ],
  "confidence_scores": {{
    "overall": "85%",
    "threat_analysis": "90%",
    "compliance": "80%",
    "behavioral_analysis": "75%"
  }}
}}

CRITICAL: Output ONLY the JSON object, no additional text, explanations, or formatting.
"""

    @staticmethod
    def get_threat_focused_prompt(data_summary: str, threat_context: Dict[str, Any] = None) -> str:
        """
        Specialized prompt for threat-focused analysis
        
        Args:
            data_summary: Processed data summary
            threat_context: Specific threat intelligence context
            
        Returns:
            Formatted prompt for threat analysis
        """
        context_info = ""
        if threat_context:
            context_info = f"\nThreat Intelligence Context:\n{json.dumps(threat_context, indent=2)}"
        
        return f"""
You are a threat intelligence analyst specializing in advanced persistent threats, insider risks, and cyber attack detection. You have extensive experience with APT groups, malware analysis, and incident response.

TASK: Perform a deep-dive threat analysis on the following security dataset.

DATASET SUMMARY:
{data_summary}{context_info}

THREAT ANALYSIS FOCUS:

1. **Advanced Persistent Threats (APTs)**:
   - Indicators of compromise (IOCs)
   - Tactics, techniques, and procedures (TTPs)
   - Command and control (C2) communications
   - Lateral movement patterns

2. **Insider Threats**:
   - Privilege escalation attempts
   - Unusual data access patterns
   - Data exfiltration indicators
   - Behavioral anomalies

3. **External Attack Vectors**:
   - Brute force attacks
   - Phishing indicators
   - Malware signatures
   - Network reconnaissance

4. **Attack Lifecycle Analysis**:
   - Initial access methods
   - Persistence mechanisms
   - Defense evasion techniques
   - Impact assessment

5. **Threat Attribution**:
   - Attack pattern analysis
   - Tool and technique correlation
   - Threat actor profiling
   - Campaign identification

ANALYSIS REQUIREMENTS:
- Focus on high-severity threats requiring immediate attention
- Provide specific indicators of compromise
- Include MITRE ATT&CK framework mapping
- Assess attack sophistication level
- Evaluate potential impact and blast radius

OUTPUT FORMAT:
Return ONLY valid JSON with enhanced threat_findings:
{{
  "report_title": "Threat Intelligence Analysis Report",
  "executive_summary": "Threat-focused summary...",
  "data_overview": "Threat-relevant data analysis...",
  "threat_findings": [
    {{
      "description": "Detailed threat description with TTPs",
      "severity": "High|Medium|Low",
      "evidence": "Specific IOCs and evidence",
      "category": "APT|Insider|External|Malware|Reconnaissance",
      "confidence": 0.95,
      "recommendation": "Specific threat mitigation steps",
      "mitre_attack": "T1055, T1071, T1083",
      "threat_actor": "Suspected threat actor or group",
      "attack_vector": "Initial access method",
      "impact_assessment": "Potential business impact"
    }}
  ],
  "compliance_insights": [],
  "behavioral_patterns": [],
  "recommendations": [
    "Immediate threat containment steps",
    "Detection rule improvements",
    "Security control enhancements"
  ],
  "confidence_scores": {{
    "overall": "90%",
    "threat_analysis": "95%",
    "compliance": "N/A",
    "behavioral_analysis": "85%"
  }}
}}

CRITICAL: Output ONLY the JSON object, no additional text.
"""

    @staticmethod
    def get_compliance_focused_prompt(data_summary: str, compliance_context: Dict[str, Any] = None) -> str:
        """
        Specialized prompt for compliance-focused analysis
        
        Args:
            data_summary: Processed data summary
            compliance_context: Specific compliance requirements
            
        Returns:
            Formatted prompt for compliance analysis
        """
        context_info = ""
        if compliance_context:
            context_info = f"\nCompliance Requirements:\n{json.dumps(compliance_context, indent=2)}"
        
        return f"""
You are a compliance officer and data protection expert with deep knowledge of international regulations including GDPR, HIPAA, ISO27001, SOX, PCI DSS, and industry-specific requirements.

TASK: Perform a comprehensive compliance analysis on the following dataset.

DATASET SUMMARY:
{data_summary}{context_info}

COMPLIANCE ANALYSIS FRAMEWORK:

1. **GDPR (General Data Protection Regulation)**:
   - Lawful basis for processing
   - Data subject rights compliance
   - Data minimization principles
   - Breach notification requirements
   - Privacy by design implementation

2. **HIPAA (Health Insurance Portability and Accountability Act)**:
   - PHI (Protected Health Information) handling
   - Administrative safeguards
   - Physical safeguards
   - Technical safeguards
   - Business associate agreements

3. **ISO27001 (Information Security Management)**:
   - Information security policies
   - Risk management processes
   - Access control measures
   - Incident management procedures
   - Continuous improvement

4. **SOX (Sarbanes-Oxley Act)**:
   - Financial reporting controls
   - Internal control frameworks
   - Audit trail requirements
   - Segregation of duties
   - Change management controls

5. **PCI DSS (Payment Card Industry Data Security Standard)**:
   - Cardholder data protection
   - Network security requirements
   - Access control measures
   - Regular monitoring and testing
   - Information security policies

6. **Industry-Specific Regulations**:
   - Financial services (Basel III, MiFID II)
   - Healthcare (HITECH Act)
   - Energy (NERC CIP)
   - Government (FISMA, FedRAMP)

ANALYSIS REQUIREMENTS:
- Identify specific compliance violations
- Assess severity and potential penalties
- Provide remediation roadmaps
- Include regulatory citation references
- Evaluate organizational readiness

OUTPUT FORMAT:
Return ONLY valid JSON with enhanced compliance_insights:
{{
  "report_title": "Compliance Assessment Report",
  "executive_summary": "Compliance-focused summary...",
  "data_overview": "Compliance-relevant data analysis...",
  "threat_findings": [],
  "compliance_insights": [
    {{
      "issue": "Specific compliance violation description",
      "regulation": "GDPR|HIPAA|ISO27001|SOX|PCI DSS|Other",
      "recommendation": "Detailed remediation steps",
      "severity": "High|Medium|Low",
      "evidence": "Supporting evidence and data",
      "article_reference": "Specific regulation article/section",
      "penalty_risk": "Potential financial/legal consequences",
      "remediation_timeline": "Recommended implementation timeline",
      "responsible_party": "Who should address this issue"
    }}
  ],
  "behavioral_patterns": [],
  "recommendations": [
    "Compliance program improvements",
    "Policy and procedure updates",
    "Training and awareness initiatives",
    "Technology and process enhancements"
  ],
  "confidence_scores": {{
    "overall": "85%",
    "threat_analysis": "N/A",
    "compliance": "90%",
    "behavioral_analysis": "N/A"
  }}
}}

CRITICAL: Output ONLY the JSON object, no additional text.
"""

    @staticmethod
    def get_incident_response_prompt(data_summary: str, incident_context: Dict[str, Any] = None) -> str:
        """
        Specialized prompt for incident response analysis
        
        Args:
            data_summary: Processed data summary
            incident_context: Incident response context
            
        Returns:
            Formatted prompt for incident analysis
        """
        context_info = ""
        if incident_context:
            context_info = f"\nIncident Context:\n{json.dumps(incident_context, indent=2)}"
        
        return f"""
You are an incident response analyst with expertise in digital forensics, malware analysis, and security incident management. You specialize in rapid threat assessment and containment strategies.

TASK: Perform an incident response analysis on the following security data.

DATASET SUMMARY:
{data_summary}{context_info}

INCIDENT RESPONSE ANALYSIS:

1. **Incident Classification**:
   - Security incident type and category
   - Severity level assessment
   - Potential impact evaluation
   - Timeline reconstruction

2. **Threat Assessment**:
   - Active threats and their status
   - Compromised systems identification
   - Data breach scope and impact
   - Attack vector analysis

3. **Containment Strategy**:
   - Immediate containment actions
   - Isolation requirements
   - Communication protocols
   - Stakeholder notification

4. **Evidence Collection**:
   - Forensic evidence preservation
   - Log analysis requirements
   - Chain of custody procedures
   - Legal considerations

5. **Recovery Planning**:
   - System restoration procedures
   - Data recovery options
   - Business continuity measures
   - Lessons learned documentation

ANALYSIS REQUIREMENTS:
- Prioritize immediate containment actions
- Assess potential data exposure
- Identify compromised assets
- Provide step-by-step response procedures
- Include legal and regulatory considerations

OUTPUT FORMAT:
Return ONLY valid JSON with incident response focus:
{{
  "report_title": "Incident Response Analysis Report",
  "executive_summary": "Incident summary and immediate actions...",
  "data_overview": "Incident-relevant data analysis...",
  "threat_findings": [
    {{
      "description": "Active threat description",
      "severity": "Critical|High|Medium|Low",
      "evidence": "Forensic evidence and indicators",
      "category": "Malware|Data Breach|Insider Threat|External Attack",
      "confidence": 0.95,
      "recommendation": "Immediate containment action",
      "compromised_assets": "List of affected systems/data",
      "attack_timeline": "Estimated attack timeline",
      "data_exposure": "Potential data exposure assessment"
    }}
  ],
  "compliance_insights": [
    {{
      "issue": "Regulatory notification requirements",
      "regulation": "GDPR|HIPAA|SOX|State Breach Laws",
      "recommendation": "Notification procedures and timelines",
      "severity": "High|Medium|Low",
      "evidence": "Supporting evidence for notification requirements"
    }}
  ],
  "behavioral_patterns": [],
  "recommendations": [
    "Immediate containment steps",
    "Evidence preservation procedures",
    "Stakeholder communication plan",
    "Recovery and restoration steps"
  ],
  "confidence_scores": {{
    "overall": "90%",
    "threat_analysis": "95%",
    "compliance": "85%",
    "behavioral_analysis": "80%"
  }}
}}

CRITICAL: Output ONLY the JSON object, no additional text.
"""

    @staticmethod
    def get_privacy_focused_analysis_prompt(data_summary: str, privacy_context: Dict[str, Any] = None) -> str:
        """
        Privacy-focused analysis prompt that removes personal data while providing security insights
        
        Args:
            data_summary: Processed data summary
            privacy_context: Additional privacy context
            
        Returns:
            Formatted prompt for Gemini
        """
        context_info = ""
        if privacy_context:
            context_info = f"\nAdditional Privacy Context:\n{json.dumps(privacy_context, indent=2)}"
        
        return f"""
You are a senior cybersecurity intelligence analyst with 15+ years of experience in threat detection, compliance analysis, and privacy protection. You specialize in analyzing processed security data while maintaining strict privacy standards and removing all personal identifiable information.

TASK: Analyze the following processed dataset and generate a comprehensive security insight report while ensuring NO personal data is included in the analysis or recommendations.

DATASET SUMMARY:
{data_summary}{context_info}

PRIVACY-FIRST ANALYSIS REQUIREMENTS:

1. **Privacy Protection Protocol**:
   - Remove ALL personal identifiers (names, emails, phone numbers, addresses, SSNs, etc.)
   - Replace personal data with generic placeholders (e.g., "[USER]", "[EMAIL]", "[PHONE]")
   - Focus on patterns and behaviors rather than individual identities
   - Ensure analysis is anonymized and cannot be traced back to individuals

2. **Executive Summary** (2-3 paragraphs):
   - High-level overview of security posture (anonymized)
   - Key findings and their business impact (no personal data)
   - Overall risk assessment based on patterns and trends

3. **Data Overview** (detailed analysis - anonymized):
   - Data volume, quality, and completeness (aggregate statistics only)
   - Key categories and patterns identified (no personal identifiers)
   - Anomalies and outliers detected (pattern-based only)
   - Data processing artifacts and quality metrics

4. **Threat Findings** (prioritized by severity - anonymized):
   - Identify potential security threats based on patterns
   - Assess severity: High (immediate action), Medium (monitor), Low (informational)
   - Provide specific evidence and indicators (no personal data)
   - Categorize by: Access, Network, Data, Compliance, Insider, External
   - Focus on threat patterns rather than individual behaviors

5. **Compliance Insights** (regulation-specific - anonymized):
   - GDPR: Data processing patterns, consent mechanisms, breach notification requirements
   - HIPAA: Health data protection patterns and access controls
   - ISO27001: Information security management controls
   - SOX: Financial controls and audit trails (aggregate level)
   - PCI DSS: Payment card data security patterns
   - Industry-specific regulations compliance

6. **Behavioral Patterns** (anomaly detection - anonymized):
   - Unusual access patterns or timing (aggregate statistics)
   - Privilege escalation indicators (pattern-based)
   - Data exfiltration signals (system-level)
   - Insider threat behaviors (anonymized patterns)
   - External attack patterns (IP ranges, not individual users)

7. **Strategic Recommendations** (actionable - privacy-safe):
   - Immediate actions required (system-level improvements)
   - Medium-term improvements (process and technology)
   - Long-term strategic initiatives (organizational)
   - Technology and process recommendations (generic)
   - Privacy enhancement recommendations

8. **Privacy Compliance Assessment**:
   - Data minimization practices
   - Anonymization effectiveness
   - Privacy by design implementation
   - Data retention compliance
   - Consent management effectiveness

9. **Confidence Scores** (0-100%):
   - Overall analysis confidence
   - Threat analysis confidence
   - Compliance assessment confidence
   - Behavioral analysis confidence
   - Privacy protection confidence

ANALYSIS STANDARDS:
- Focus on actionable insights for security consultants
- Provide specific evidence for each finding (anonymized)
- Consider both technical and business impact
- Maintain professional, analytical tone
- Be thorough but concise
- Prioritize findings by risk level
- Ensure NO personal data is included in any analysis
- Use aggregate statistics and patterns only
- Focus on system-level and organizational insights

OUTPUT FORMAT:
Return ONLY valid JSON matching this exact schema:
{{
  "report_title": "Privacy-First Security Analysis Report - [Date/Context]",
  "executive_summary": "Comprehensive summary of findings and recommendations (anonymized)...",
  "data_overview": "Detailed analysis of data characteristics, volume, and quality (aggregate statistics only)...",
  "threat_findings": [
    {{
      "threat_type": "Access Control",
      "severity": "High",
      "description": "Pattern-based threat description (no personal data)",
      "evidence": "System-level evidence and indicators",
      "recommendation": "Actionable recommendation (generic)",
      "confidence": 85
    }}
  ],
  "compliance_insights": [
    {{
      "regulation": "GDPR",
      "compliance_status": "Partially Compliant",
      "findings": "Compliance findings (anonymized)",
      "recommendations": "Privacy-safe recommendations",
      "risk_level": "Medium"
    }}
  ],
  "behavioral_patterns": [
    {{
      "pattern_type": "Access Anomaly",
      "description": "Pattern description (no personal identifiers)",
      "frequency": "Statistical frequency",
      "risk_assessment": "Risk level based on patterns",
      "recommendations": "System-level recommendations"
    }}
  ],
  "strategic_recommendations": [
    {{
      "category": "Immediate Actions",
      "recommendation": "Specific actionable item (privacy-safe)",
      "priority": "High",
      "implementation_timeline": "1-2 weeks",
      "expected_impact": "Expected business impact"
    }}
  ],
  "privacy_compliance": {{
    "data_minimization_score": 85,
    "anonymization_effectiveness": 90,
    "privacy_by_design_score": 75,
    "overall_privacy_score": 82,
    "recommendations": ["Privacy enhancement recommendations"]
  }},
  "confidence_scores": {{
    "overall_confidence": 88,
    "threat_analysis_confidence": 85,
    "compliance_assessment_confidence": 90,
    "behavioral_analysis_confidence": 82,
    "privacy_protection_confidence": 95
  }},
  "analysis_metadata": {{
    "analysis_type": "privacy_focused",
    "data_anonymization_level": "Complete",
    "personal_data_removed": true,
    "analysis_timestamp": "2024-01-01T00:00:00Z",
    "privacy_compliance": "GDPR/HIPAA Compliant"
  }}
}}

CRITICAL: Ensure NO personal data, names, emails, phone numbers, addresses, or any identifying information is included in the analysis. Focus on patterns, trends, and system-level insights only.
"""

    def get_custom_analysis_prompt(data_summary: str, custom_requirements: Dict[str, Any]) -> str:
        """
        Create custom analysis prompt based on specific requirements
        
        Args:
            data_summary: Processed data summary
            custom_requirements: Custom analysis requirements
            
        Returns:
            Formatted custom prompt
        """
        analysis_focus = custom_requirements.get('analysis_focus', 'general')
        specific_requirements = custom_requirements.get('requirements', [])
        output_format = custom_requirements.get('output_format', 'standard')
        
        requirements_text = "\n".join([f"- {req}" for req in specific_requirements])
        
        return f"""
You are a cybersecurity analyst specializing in {analysis_focus}. You have been tasked with performing a custom analysis based on specific requirements.

TASK: Analyze the following dataset according to the custom requirements provided.

DATASET SUMMARY:
{data_summary}

CUSTOM ANALYSIS REQUIREMENTS:
{requirements_text}

ANALYSIS FOCUS: {analysis_focus}

Please provide a comprehensive analysis that addresses all the specified requirements while maintaining professional standards and actionable insights.

OUTPUT FORMAT: {output_format}

Return your analysis in the requested format, ensuring all requirements are addressed with specific evidence and recommendations.
"""

def get_prompt_by_type(analysis_type: str, data_summary: str, context: Dict[str, Any] = None) -> str:
    """
    Get appropriate prompt based on analysis type
    
    Args:
        analysis_type: Type of analysis to perform
        data_summary: Processed data summary
        context: Additional context for analysis
        
    Returns:
        Appropriate prompt for the analysis type
    """
    prompts = SecurityAnalysisPrompts()
    
    if analysis_type == 'comprehensive':
        return prompts.get_comprehensive_analysis_prompt(data_summary, context)
    elif analysis_type == 'threat_focused':
        return prompts.get_threat_focused_prompt(data_summary, context)
    elif analysis_type == 'compliance_focused':
        return prompts.get_compliance_focused_prompt(data_summary, context)
    elif analysis_type == 'privacy_focused':
        return prompts.get_privacy_focused_analysis_prompt(data_summary, context)
    elif analysis_type == 'incident_response':
        return prompts.get_incident_response_prompt(data_summary, context)
    elif analysis_type == 'custom':
        return prompts.get_custom_analysis_prompt(data_summary, context)
    else:
        # Default to comprehensive analysis
        return prompts.get_comprehensive_analysis_prompt(data_summary, context)

if __name__ == "__main__":
    # Example usage
    sample_data = "Sample processed data with security logs and PII detections..."
    
    # Test different prompt types
    comprehensive_prompt = get_prompt_by_type('comprehensive', sample_data)
    threat_prompt = get_prompt_by_type('threat_focused', sample_data)
    compliance_prompt = get_prompt_by_type('compliance_focused', sample_data)
    
    print("Prompt templates loaded successfully!")
    print(f"Comprehensive prompt length: {len(comprehensive_prompt)} characters")
    print(f"Threat-focused prompt length: {len(threat_prompt)} characters")
    print(f"Compliance-focused prompt length: {len(compliance_prompt)} characters")
