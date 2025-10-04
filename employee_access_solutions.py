"""
Employee Access Management Solutions for VIT File Cleansing System
Specific solutions for employee access verification and user registration processes
"""

import re
import json
from typing import Dict, List, Tuple
from datetime import datetime

class EmployeeAccessSolutions:
    def __init__(self):
        # Define patterns for employee access management content
        self.access_patterns = {
            # Employee Access Verification Table Patterns
            'employee_verification': [
                r'Employee\s+Full\s+Name',
                r'Employee\s+ID.*EMP\d+',
                r'Date\s+of\s+In-Person\s+Verification',
                r'Verified\s+By.*RA\s+Name',
                r'RA\s+Signature.*Initials',
                r'Authorized\s+By.*Supervisor',
                r'Supervisor\s+Email',
                r'Date\s+of\s+Authorization',
                r'Token\s+Serial\s+Number',
                r'Token\s+Issuance\s+Date'
            ],
            
            # User Registration Process Patterns
            'user_registration': [
                r'User\s+Registration\s+Process',
                r'Access\s+request\s+approved',
                r'Create\s+user\s+account',
                r'Create\s+secret\s+authentication\s+information',
                r'Assign\s+access\s+rights',
                r'Password\s+Policy',
                r'Access\s+request\s+approved\?',
                r'Inform\s+requester',
                r'Inform\s+user'
            ],
            
            # User Access Management Patterns
            'access_management': [
                r'User\s+Access\s+Management\s+Process',
                r'Access\s+adjustment\s+process',
                r'User\s+access\s+adjustment\s+request',
                r'Access\s+approval\s+or\s+rejection',
                r'Adjust\s+access\s+rights',
                r'Informing\s+the\s+user',
                r'Role\s+changes\s+or\s+promotions',
                r'Access\s+control\s+policy'
            ],
            
            # User Deregistration Patterns
            'user_deregistration': [
                r'User\s+deregistration',
                r'Deregistration\s+process',
                r'Deregistration\s+request',
                r'Assess\s+urgency',
                r'Disable\s+user\s+account',
                r'Retrieve\s+authentication\s+token',
                r'Unfriendly\s+terminations',
                r'Voluntary\s+resignations',
                r'Termination\s+process'
            ],
            
            # Privileged Access Rights Patterns
            'privileged_access': [
                r'Management\s+of\s+privileged\s+access\s+rights',
                r'Privileged\s+access\s+rights',
                r'Root\s+or\s+domain\s+administrator',
                r'Supervisory\s+access',
                r'Domain\s+admin',
                r'Admin\s+user\s+account',
                r'Privileged\s+permissions',
                r'Higher\s+level\s+permissions'
            ],
            
            # Access Reviews Patterns
            'access_reviews': [
                r'Access\s+reviews',
                r'Access\s+review\s+process',
                r'User\s+access\s+review',
                r'System\s+owners',
                r'User\s+access\s+report',
                r'Authorised\s+personnel',
                r'Access\s+control\s+policy',
                r'Review\s+process'
            ],
            
            # Authentication and Security Patterns
            'authentication_security': [
                r'Multi\s+factor\s+authentication',
                r'Passwordless\s+authentication',
                r'Authentication\s+token',
                r'Strong\s+password',
                r'Password\s+expiration',
                r'Identity\s+verification',
                r'Access\s+controls',
                r'Security\s+procedures'
            ],
            
            # IT Service Desk Patterns
            'it_service_desk': [
                r'IT\s+Service\s+Desk',
                r'Service\s+Desk',
                r'User\s+account\s+creation',
                r'Account\s+setup',
                r'Access\s+rights\s+assignment',
                r'User\s+notification',
                r'Account\s+management',
                r'System\s+administration'
            ],
            
            # Compliance and Policy Patterns
            'compliance_policy': [
                r'Access\s+control\s+policy',
                r'Password\s+policy',
                r'Security\s+procedures',
                r'Compliance\s+requirements',
                r'Organizational\s+policies',
                r'Security\s+standards',
                r'Regulatory\s+compliance',
                r'Policy\s+adherence'
            ]
        }
        
        # Risk levels for different access management content
        self.risk_levels = {
            'high': ['privileged access', 'domain admin', 'root access', 'admin account', 'termination'],
            'medium': ['access rights', 'authentication', 'verification', 'authorization'],
            'low': ['user account', 'registration', 'notification', 'review']
        }
        
        # Compliance requirements
        self.compliance_requirements = [
            'GDPR',
            'SOX',
            'HIPAA',
            'PCI DSS',
            'ISO 27001',
            'SOC 2',
            'NIST',
            'COBIT'
        ]
    
    def analyze_employee_access_content(self, text: str) -> Dict[str, List[str]]:
        """Analyze text for employee access management content"""
        if not text:
            return {}
        
        analysis_results = {}
        
        # Analyze for each access management content type
        for content_type, patterns in self.access_patterns.items():
            matches = []
            for pattern in patterns:
                found = re.findall(pattern, text, re.IGNORECASE)
                matches.extend(found)
            
            if matches:
                # Remove duplicates and limit results
                unique_matches = list(set(matches))[:10]
                analysis_results[content_type] = unique_matches
        
        # Add compliance analysis
        compliance_analysis = self._analyze_compliance_requirements(text)
        if compliance_analysis:
            analysis_results['compliance_analysis'] = compliance_analysis
        
        # Add risk assessment
        risk_assessment = self._assess_access_risk(analysis_results)
        if risk_assessment:
            analysis_results['risk_assessment'] = risk_assessment
        
        return analysis_results
    
    def _analyze_compliance_requirements(self, text: str) -> Dict[str, List[str]]:
        """Analyze compliance requirements in the text"""
        compliance_findings = {}
        
        for requirement in self.compliance_requirements:
            if re.search(r'\b' + requirement + r'\b', text, re.IGNORECASE):
                compliance_findings[requirement] = ['Compliance requirement identified']
        
        # Look for specific compliance patterns
        compliance_patterns = {
            'data_protection': [
                r'data\s+protection',
                r'personal\s+data',
                r'privacy\s+rights',
                r'data\s+subject\s+rights'
            ],
            'access_control': [
                r'access\s+control',
                r'user\s+authentication',
                r'authorization\s+procedures',
                r'identity\s+management'
            ],
            'audit_trail': [
                r'audit\s+trail',
                r'access\s+logging',
                r'user\s+activity\s+monitoring',
                r'security\s+event\s+logging'
            ],
            'data_retention': [
                r'data\s+retention',
                r'record\s+keeping',
                r'archival\s+procedures',
                r'data\s+disposal'
            ]
        }
        
        for category, patterns in compliance_patterns.items():
            matches = []
            for pattern in patterns:
                found = re.findall(pattern, text, re.IGNORECASE)
                matches.extend(found)
            if matches:
                compliance_findings[category] = list(set(matches))
        
        return compliance_findings
    
    def _assess_access_risk(self, analysis_results: Dict[str, List[str]]) -> Dict[str, any]:
        """Assess risk level based on access management content"""
        risk_assessment = {
            'overall_risk': 'low',
            'high_risk_items': 0,
            'medium_risk_items': 0,
            'low_risk_items': 0,
            'privileged_access_found': False,
            'termination_procedures_found': False,
            'compliance_issues_found': []
        }
        
        for content_type, findings in analysis_results.items():
            if not findings:
                continue
            
            for finding in findings:
                finding_lower = finding.lower()
                
                # Check for high-risk indicators
                if any(indicator in finding_lower for indicator in self.risk_levels['high']):
                    risk_assessment['high_risk_items'] += 1
                    if 'privileged' in finding_lower or 'admin' in finding_lower:
                        risk_assessment['privileged_access_found'] = True
                    if 'termination' in finding_lower or 'deregistration' in finding_lower:
                        risk_assessment['termination_procedures_found'] = True
                # Check for medium-risk indicators
                elif any(indicator in finding_lower for indicator in self.risk_levels['medium']):
                    risk_assessment['medium_risk_items'] += 1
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
    
    def generate_access_insights(self, analysis_results: Dict[str, List[str]]) -> Dict[str, str]:
        """Generate insights for access management content"""
        insights = {}
        
        # Employee Verification Insights
        if 'employee_verification' in analysis_results:
            verification_items = len(analysis_results['employee_verification'])
            insights['employee_verification'] = f"Found {verification_items} employee verification references"
        
        # User Registration Insights
        if 'user_registration' in analysis_results:
            registration_items = len(analysis_results['user_registration'])
            insights['user_registration'] = f"Identified {registration_items} user registration process references"
        
        # Access Management Insights
        if 'access_management' in analysis_results:
            access_items = len(analysis_results['access_management'])
            insights['access_management'] = f"Detected {access_items} access management process references"
        
        # Deregistration Insights
        if 'user_deregistration' in analysis_results:
            deregistration_items = len(analysis_results['user_deregistration'])
            insights['user_deregistration'] = f"Found {deregistration_items} user deregistration references"
        
        # Privileged Access Insights
        if 'privileged_access' in analysis_results:
            privileged_items = len(analysis_results['privileged_access'])
            insights['privileged_access'] = f"Identified {privileged_items} privileged access references - HIGH RISK"
        
        # Access Reviews Insights
        if 'access_reviews' in analysis_results:
            review_items = len(analysis_results['access_reviews'])
            insights['access_reviews'] = f"Found {review_items} access review process references"
        
        # Authentication Insights
        if 'authentication_security' in analysis_results:
            auth_items = len(analysis_results['authentication_security'])
            insights['authentication_security'] = f"Detected {auth_items} authentication and security references"
        
        # IT Service Desk Insights
        if 'it_service_desk' in analysis_results:
            service_items = len(analysis_results['it_service_desk'])
            insights['it_service_desk'] = f"Found {service_items} IT Service Desk process references"
        
        # Compliance Insights
        if 'compliance_analysis' in analysis_results:
            compliance_items = len(analysis_results['compliance_analysis'])
            insights['compliance_analysis'] = f"Identified {compliance_items} compliance requirement references"
        
        # Overall assessment
        total_access_items = sum(len(items) for items in analysis_results.values() if isinstance(items, list))
        if total_access_items > 0:
            insights['overall_assessment'] = f"Document contains {total_access_items} access management items requiring review"
        else:
            insights['overall_assessment'] = "No obvious access management content detected - may require manual review"
        
        return insights
    
    def get_access_security_score(self, analysis_results: Dict[str, List[str]]) -> int:
        """Calculate security score based on access management findings"""
        score = 100  # Start with perfect score
        
        # Deduct points for high-risk items
        if 'risk_assessment' in analysis_results:
            risk_assessment = analysis_results['risk_assessment']
            score -= risk_assessment['high_risk_items'] * 25
            score -= risk_assessment['medium_risk_items'] * 15
            score -= risk_assessment['low_risk_items'] * 5
        
        # Deduct points for privileged access
        if 'privileged_access' in analysis_results:
            score -= len(analysis_results['privileged_access']) * 20
        
        # Deduct points for termination procedures
        if 'user_deregistration' in analysis_results:
            score -= len(analysis_results['user_deregistration']) * 15
        
        # Ensure score doesn't go below 0
        return max(0, score)
    
    def create_access_report(self, analysis_results: Dict[str, List[str]]) -> str:
        """Create a comprehensive access management report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'analysis_results': analysis_results,
            'insights': self.generate_access_insights(analysis_results),
            'security_score': self.get_access_security_score(analysis_results),
            'recommendations': self._generate_access_recommendations(analysis_results)
        }
        
        return json.dumps(report, indent=2)
    
    def _generate_access_recommendations(self, analysis_results: Dict[str, List[str]]) -> List[str]:
        """Generate recommendations based on access management findings"""
        recommendations = []
        
        # Employee Verification Recommendations
        if 'employee_verification' in analysis_results:
            recommendations.append("Implement regular employee verification procedures")
            recommendations.append("Maintain audit trail of all verification activities")
        
        # User Registration Recommendations
        if 'user_registration' in analysis_results:
            recommendations.append("Ensure all user registrations follow approved procedures")
            recommendations.append("Implement strong password policies and MFA")
        
        # Access Management Recommendations
        if 'access_management' in analysis_results:
            recommendations.append("Regular review of user access rights")
            recommendations.append("Implement least privilege access principles")
        
        # Deregistration Recommendations
        if 'user_deregistration' in analysis_results:
            recommendations.append("Ensure immediate account deactivation for terminated users")
            recommendations.append("Implement secure token retrieval procedures")
        
        # Privileged Access Recommendations
        if 'privileged_access' in analysis_results:
            recommendations.append("STRICT CONTROL: Limit privileged access to essential personnel only")
            recommendations.append("Implement separate admin accounts for privileged users")
            recommendations.append("Regular audit of privileged access rights")
        
        # Access Reviews Recommendations
        if 'access_reviews' in analysis_results:
            recommendations.append("Conduct regular access reviews (quarterly recommended)")
            recommendations.append("Implement automated access review processes")
        
        # Authentication Recommendations
        if 'authentication_security' in analysis_results:
            recommendations.append("Implement multi-factor authentication for all users")
            recommendations.append("Regular security awareness training")
        
        # Compliance Recommendations
        if 'compliance_analysis' in analysis_results:
            recommendations.append("Ensure compliance with relevant regulations (GDPR, SOX, etc.)")
            recommendations.append("Implement data protection measures")
        
        return recommendations
    
    def validate_access_content(self, text: str, expected_content: List[str]) -> Dict[str, float]:
        """Validate access management content analysis accuracy"""
        analysis_results = self.analyze_employee_access_content(text)
        
        # Extract all found access content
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
