"""
Security Content Solutions for VIT File Cleansing System
Specific solutions for the security content types shown in the provided images
"""

import re
import json
from typing import Dict, List, Tuple
from datetime import datetime

class SecurityContentSolutions:
    def __init__(self):
        # Define specific patterns for the security content types shown in images
        self.security_patterns = {
            # Network Architecture Patterns (from network diagram image)
            'network_zones': [
                r'INTERNET\s+zone',
                r'DMZ\s+zone',
                r'TRUSTED\s+zone',
                r'PRIVILEGED\s+zone',
                r'firewall\s+between\s+zones',
                r'VPN\s+Gateway',
                r'Load\s+Balancer',
                r'Internal\s+Services'
            ],
            
            # Access Control Patterns (from key card reader image)
            'access_control': [
                r'key\s+card\s+reader',
                r'access\s+control\s+system',
                r'badge\s+only\s+entry',
                r'card\s+reader',
                r'biometric\s+scanner',
                r'access\s+denied',
                r'access\s+granted'
            ],
            
            # Data Destruction Patterns (from certificate image)
            'data_destruction': [
                r'CERTIFICATE\s+OF\s+DATA\s+DESTRUCTION',
                r'data\s+destruction\s+certificate',
                r'permanently\s+destroyed',
                r'secure\s+data\s+wiping',
                r'physical\s+destruction',
                r'storage\s+devices',
                r'data\s+protection\s+regulations'
            ],
            
            # Visitor Log Patterns (from visitor log image)
            'visitor_logs': [
                r'VISITORS\s+LOG\s+BOOK',
                r'visitor\s+sign\s+in',
                r'visitor\s+check\s+in',
                r'reason\s+for\s+visit',
                r'time\s+in',
                r'time\s+out',
                r'visitor\s+management'
            ],
            
            # IAM Policy Patterns (from IAM policy JSON image)
            'iam_policies': [
                r'GroupName.*Test-Group',
                r'PolicyDocument',
                r'Statement.*Action',
                r's3:Get\*',
                r's3:List\*',
                r'Resource.*\*',
                r'Effect.*Allow',
                r'PolicyName.*S3-ReadOnly-Policy'
            ],
            
            # Firewall Rules Patterns (from firewall rules table image)
            'firewall_rules': [
                r'default-allow-internal',
                r'default-allow-ssh',
                r'default-allow-rdp',
                r'default-allow-icmp',
                r'ingress.*allow',
                r'ingress.*deny',
                r'tcp:22',
                r'tcp:3389',
                r'0\.0\.0\.0/0',
                r'10\.128\.0\.0/9'
            ],
            
            # Two-Factor Authentication Patterns (from 2FA interface image)
            'two_factor_auth': [
                r'Duo\s+Push',
                r'Check\s+for\s+a\s+Duo\s+Push',
                r'approve\s+the\s+notification',
                r'Android.*device',
                r'verify\s+it\s+is\s+you',
                r'ACME.*branding',
                r'Other\s+options',
                r'Need\s+help'
            ],
            
            # AWS CLI Patterns (from AWS CLI command image)
            'aws_cli_commands': [
                r'aws\s+iam\s+create-role',
                r'--role-name\s+Test-Role',
                r'--assume-role-policy-document',
                r'--max-session-duration\s+7200',
                r'Test-Role-Trust-Policy\.json',
                r'arn:aws:iam::\d+:role/',
                r'sts:AssumeRole'
            ],
            
            # Network Monitoring Patterns (from network monitor image)
            'network_monitoring': [
                r'10-Strike\s+Network\s+Monitor',
                r'CCTV\s+Cameras',
                r'RTSP.*streaming',
                r'192\.168\.\d+\.\d+',
                r'Video\s+bitrate',
                r'Network\s+Map',
                r'Dashboard',
                r'Monitoring\s+server'
            ],
            
            # Azure Conditional Access Patterns (from Azure portal image)
            'azure_conditional_access': [
                r'Conditional\s+Access.*Policies',
                r'Require\s+MFA\s+for\s+admins',
                r'Block\s+legacy\s+authentication',
                r'Require\s+MFA\s+for\s+Azure\s+management',
                r'Require\s+MFA\s+for\s+all\s+users',
                r'Azure\s+Active\s+Directory',
                r'Named\s+locations',
                r'Custom\s+controls'
            ],
            
            # Floor Plan Security Patterns (from floor plan image)
            'floor_plan_security': [
                r'RESTRICTED.*Server\s+Room',
                r'SECURITY\s+ZONE.*Reception',
                r'Badge-only\s+Entry',
                r'SECURITY\s+CAMERA',
                r'Emergency\s+Exit',
                r'Confidential\s+Archive',
                r'Visitor\s+Check-in',
                r'Path\s+of\s+access'
            ]
        }
        
        # Risk levels for different security content types
        self.risk_levels = {
            'high': ['RESTRICTED', 'PRIVILEGED', 'Server Room', 'Confidential Archive'],
            'medium': ['DMZ', 'TRUSTED', 'firewall', 'access control', 'MFA'],
            'low': ['INTERNET', 'visitor', 'monitoring', 'dashboard']
        }
    
    def analyze_security_content(self, text: str) -> Dict[str, List[str]]:
        """Analyze text for specific security content types from the images"""
        if not text:
            return {}
        
        analysis_results = {}
        
        # Analyze for each security content type
        for content_type, patterns in self.security_patterns.items():
            matches = []
            for pattern in patterns:
                found = re.findall(pattern, text, re.IGNORECASE)
                matches.extend(found)
            
            if matches:
                # Remove duplicates and limit results
                unique_matches = list(set(matches))[:10]
                analysis_results[content_type] = unique_matches
        
        # Add risk assessment
        risk_assessment = self._assess_security_risk(analysis_results)
        if risk_assessment:
            analysis_results['risk_assessment'] = risk_assessment
        
        return analysis_results
    
    def _assess_security_risk(self, analysis_results: Dict[str, List[str]]) -> Dict[str, any]:
        """Assess security risk based on content analysis"""
        risk_assessment = {
            'overall_risk': 'low',
            'high_risk_items': 0,
            'medium_risk_items': 0,
            'low_risk_items': 0,
            'security_zones_found': [],
            'critical_assets_found': []
        }
        
        for content_type, findings in analysis_results.items():
            if not findings:
                continue
            
            for finding in findings:
                finding_lower = finding.lower()
                
                # Check for high-risk indicators
                if any(indicator in finding_lower for indicator in self.risk_levels['high']):
                    risk_assessment['high_risk_items'] += 1
                    risk_assessment['critical_assets_found'].append(finding)
                # Check for medium-risk indicators
                elif any(indicator in finding_lower for indicator in self.risk_levels['medium']):
                    risk_assessment['medium_risk_items'] += 1
                    risk_assessment['security_zones_found'].append(finding)
                # Default to low risk
                else:
                    risk_assessment['low_risk_items'] += 1
        
        # Determine overall risk level
        if risk_assessment['high_risk_items'] > 0:
            risk_assessment['overall_risk'] = 'high'
        elif risk_assessment['medium_risk_items'] > 2:
            risk_assessment['overall_risk'] = 'medium'
        else:
            risk_assessment['overall_risk'] = 'low'
        
        return risk_assessment
    
    def generate_security_insights(self, analysis_results: Dict[str, List[str]]) -> Dict[str, str]:
        """Generate specific insights for security content types"""
        insights = {}
        
        # Network Architecture Insights
        if 'network_zones' in analysis_results:
            zones_found = len(analysis_results['network_zones'])
            insights['network_architecture'] = f"Found {zones_found} network zones requiring security review"
        
        # Access Control Insights
        if 'access_control' in analysis_results:
            access_items = len(analysis_results['access_control'])
            insights['access_control'] = f"Identified {access_items} access control mechanisms"
        
        # Data Destruction Insights
        if 'data_destruction' in analysis_results:
            destruction_items = len(analysis_results['data_destruction'])
            insights['data_destruction'] = f"Found {destruction_items} data destruction references"
        
        # Visitor Management Insights
        if 'visitor_logs' in analysis_results:
            visitor_items = len(analysis_results['visitor_logs'])
            insights['visitor_management'] = f"Detected {visitor_items} visitor management references"
        
        # IAM Policy Insights
        if 'iam_policies' in analysis_results:
            iam_items = len(analysis_results['iam_policies'])
            insights['iam_policies'] = f"Found {iam_items} IAM policy references"
        
        # Firewall Rules Insights
        if 'firewall_rules' in analysis_results:
            firewall_items = len(analysis_results['firewall_rules'])
            insights['firewall_rules'] = f"Identified {firewall_items} firewall rule references"
        
        # 2FA Insights
        if 'two_factor_auth' in analysis_results:
            auth_items = len(analysis_results['two_factor_auth'])
            insights['two_factor_auth'] = f"Found {auth_items} 2FA authentication references"
        
        # AWS CLI Insights
        if 'aws_cli_commands' in analysis_results:
            aws_items = len(analysis_results['aws_cli_commands'])
            insights['aws_cli'] = f"Detected {aws_items} AWS CLI command references"
        
        # Network Monitoring Insights
        if 'network_monitoring' in analysis_results:
            monitoring_items = len(analysis_results['network_monitoring'])
            insights['network_monitoring'] = f"Found {monitoring_items} network monitoring references"
        
        # Azure Conditional Access Insights
        if 'azure_conditional_access' in analysis_results:
            azure_items = len(analysis_results['azure_conditional_access'])
            insights['azure_conditional_access'] = f"Identified {azure_items} Azure conditional access references"
        
        # Floor Plan Security Insights
        if 'floor_plan_security' in analysis_results:
            floor_plan_items = len(analysis_results['floor_plan_security'])
            insights['floor_plan_security'] = f"Found {floor_plan_items} physical security references"
        
        # Overall security assessment
        total_security_items = sum(len(items) for items in analysis_results.values() if isinstance(items, list))
        if total_security_items > 0:
            insights['overall_assessment'] = f"Document contains {total_security_items} security-related items requiring review"
        else:
            insights['overall_assessment'] = "No obvious security content detected - may require manual review"
        
        return insights
    
    def get_security_score(self, analysis_results: Dict[str, List[str]]) -> int:
        """Calculate security score based on findings"""
        score = 100  # Start with perfect score
        
        # Deduct points for high-risk items
        if 'risk_assessment' in analysis_results:
            risk_assessment = analysis_results['risk_assessment']
            score -= risk_assessment['high_risk_items'] * 20
            score -= risk_assessment['medium_risk_items'] * 10
            score -= risk_assessment['low_risk_items'] * 5
        
        # Deduct points for specific security content types
        high_risk_types = ['network_zones', 'access_control', 'data_destruction', 'floor_plan_security']
        for content_type in high_risk_types:
            if content_type in analysis_results:
                score -= len(analysis_results[content_type]) * 15
        
        # Ensure score doesn't go below 0
        return max(0, score)
    
    def create_security_report(self, analysis_results: Dict[str, List[str]]) -> str:
        """Create a comprehensive security report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'analysis_results': analysis_results,
            'insights': self.generate_security_insights(analysis_results),
            'security_score': self.get_security_score(analysis_results),
            'recommendations': self._generate_recommendations(analysis_results)
        }
        
        return json.dumps(report, indent=2)
    
    def _generate_recommendations(self, analysis_results: Dict[str, List[str]]) -> List[str]:
        """Generate security recommendations based on findings"""
        recommendations = []
        
        # Network Architecture Recommendations
        if 'network_zones' in analysis_results:
            recommendations.append("Review network zone segmentation and firewall rules")
            recommendations.append("Ensure proper isolation between INTERNET, DMZ, TRUSTED, and PRIVILEGED zones")
        
        # Access Control Recommendations
        if 'access_control' in analysis_results:
            recommendations.append("Implement multi-factor authentication for all access points")
            recommendations.append("Regular audit of access control systems and user permissions")
        
        # Data Destruction Recommendations
        if 'data_destruction' in analysis_results:
            recommendations.append("Verify data destruction certificates are current and valid")
            recommendations.append("Ensure compliance with data protection regulations")
        
        # Visitor Management Recommendations
        if 'visitor_logs' in analysis_results:
            recommendations.append("Implement digital visitor management system")
            recommendations.append("Regular audit of visitor logs and access records")
        
        # IAM Policy Recommendations
        if 'iam_policies' in analysis_results:
            recommendations.append("Review IAM policies for least privilege access")
            recommendations.append("Regular audit of user permissions and role assignments")
        
        # Firewall Rules Recommendations
        if 'firewall_rules' in analysis_results:
            recommendations.append("Review firewall rules for unnecessary open ports")
            recommendations.append("Implement default deny policies")
        
        # 2FA Recommendations
        if 'two_factor_auth' in analysis_results:
            recommendations.append("Ensure 2FA is enabled for all administrative accounts")
            recommendations.append("Regular testing of 2FA systems")
        
        # AWS CLI Recommendations
        if 'aws_cli_commands' in analysis_results:
            recommendations.append("Review AWS IAM roles and policies")
            recommendations.append("Implement AWS CloudTrail for audit logging")
        
        # Network Monitoring Recommendations
        if 'network_monitoring' in analysis_results:
            recommendations.append("Ensure network monitoring systems are properly configured")
            recommendations.append("Regular review of monitoring logs and alerts")
        
        # Azure Conditional Access Recommendations
        if 'azure_conditional_access' in analysis_results:
            recommendations.append("Review Azure conditional access policies")
            recommendations.append("Ensure MFA is required for all users")
        
        # Floor Plan Security Recommendations
        if 'floor_plan_security' in analysis_results:
            recommendations.append("Review physical security controls and access points")
            recommendations.append("Ensure restricted areas are properly secured")
        
        return recommendations
    
    def validate_security_content(self, text: str, expected_content: List[str]) -> Dict[str, float]:
        """Validate security content analysis accuracy"""
        analysis_results = self.analyze_security_content(text)
        
        # Extract all found security content
        found_content = []
        for content_type, findings in analysis_results.items():
            if isinstance(findings, list):
                found_content.extend(findings)
        
        # Calculate precision and recall
        true_positives = len(set(found_content) & set(expected_content))
        false_positives = len(set(found_content) - set(expected_content))
        false_negatives = len(set(expected_content) - set(found_content))
        
        precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
        recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            'precision': precision,
            'recall': recall,
            'f1_score': f1_score,
            'true_positives': true_positives,
            'false_positives': false_positives,
            'false_negatives': false_negatives
        }
