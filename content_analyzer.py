"""
Security Content Analyzer for VIT File Cleansing System
Analyzes security-related content in processed documents
"""

import re
from typing import Dict, List
import json

class ContentAnalyzer:
    def __init__(self):
        # Define patterns for security-related content
        self.security_patterns = {
            'firewall_rules': [
                r'allow\s+\w+.*\d+\.\d+\.\d+\.\d+',
                r'deny\s+\w+.*\d+\.\d+\.\d+\.\d+',
                r'iptables.*-A.*-j',
                r'access-list.*permit',
                r'access-list.*deny',
                r'firewall\s+rule.*allow',
                r'firewall\s+rule.*deny',
                r'ufw\s+allow',
                r'ufw\s+deny'
            ],
            'iam_policies': [
                r'policy\s+\w+.*allow',
                r'policy\s+\w+.*deny',
                r'role\s+\w+.*permission',
                r'user\s+\w+.*group',
                r'principle\s+\w+.*action',
                r'iam\s+policy.*allow',
                r'iam\s+policy.*deny',
                r'access\s+control.*allow',
                r'access\s+control.*deny'
            ],
            'ids_ips_logs': [
                r'alert.*\d+\.\d+\.\d+\.\d+',
                r'warning.*\d+\.\d+\.\d+\.\d+',
                r'intrusion.*detected',
                r'attack.*attempt',
                r'suspicious.*activity',
                r'ids\s+alert',
                r'ips\s+block',
                r'security\s+event',
                r'threat\s+detected'
            ],
            'network_configs': [
                r'interface\s+\w+',
                r'ip\s+address\s+\d+\.\d+\.\d+\.\d+',
                r'router\s+\w+',
                r'switch\s+\w+',
                r'vlan\s+\d+',
                r'network\s+config',
                r'subnet\s+\d+\.\d+\.\d+\.\d+',
                r'gateway\s+\d+\.\d+\.\d+\.\d+'
            ],
            'security_incidents': [
                r'breach.*detected',
                r'compromise.*found',
                r'vulnerability.*identified',
                r'threat.*detected',
                r'malware.*found',
                r'security\s+incident',
                r'data\s+breach',
                r'cyber\s+attack',
                r'phishing\s+attempt'
            ],
            'authentication': [
                r'login\s+attempt',
                r'authentication\s+failed',
                r'password\s+reset',
                r'mfa\s+required',
                r'sso\s+login',
                r'ldap\s+auth',
                r'oauth\s+token',
                r'session\s+expired'
            ],
            'authorization': [
                r'permission\s+denied',
                r'access\s+denied',
                r'role\s+assignment',
                r'privilege\s+escalation',
                r'rbac\s+policy',
                r'acl\s+rule',
                r'authorization\s+failed',
                r'insufficient\s+privileges'
            ]
        }
        
        # Keywords for different security domains
        self.security_keywords = {
            'authentication': ['login', 'password', 'credential', 'auth', 'token', 'session', 'mfa', 'sso'],
            'authorization': ['permission', 'role', 'access', 'privilege', 'rights', 'rbac', 'acl'],
            'network_security': ['firewall', 'ids', 'ips', 'vpn', 'proxy', 'gateway', 'router', 'switch'],
            'data_protection': ['encryption', 'hash', 'cipher', 'ssl', 'tls', 'certificate', 'key'],
            'monitoring': ['log', 'audit', 'monitor', 'alert', 'event', 'incident', 'siem'],
            'compliance': ['gdpr', 'sox', 'hipaa', 'pci', 'compliance', 'regulation', 'policy']
        }
        
        # Risk levels for different security findings
        self.risk_levels = {
            'high': ['breach', 'compromise', 'attack', 'malware', 'vulnerability'],
            'medium': ['suspicious', 'failed', 'denied', 'alert', 'warning'],
            'low': ['config', 'policy', 'rule', 'setting', 'parameter']
        }
    
    def analyze_content(self, text: str) -> Dict[str, List[str]]:
        """Analyze text content for security-related information"""
        if not text:
            return {}
        
        analysis_results = {}
        
        # Analyze for specific security patterns
        for category, patterns in self.security_patterns.items():
            matches = []
            for pattern in patterns:
                found = re.findall(pattern, text, re.IGNORECASE)
                matches.extend(found)
            if matches:
                # Remove duplicates and limit results
                unique_matches = list(set(matches))[:10]
                analysis_results[category] = unique_matches
        
        # Analyze for security keywords
        for domain, keywords in self.security_keywords.items():
            found_keywords = []
            for keyword in keywords:
                if re.search(r'\b' + keyword + r'\b', text, re.IGNORECASE):
                    found_keywords.append(keyword)
            if found_keywords:
                analysis_results[f"{domain}_keywords"] = found_keywords
        
        # Extract potential security policies
        policy_statements = self._extract_policy_statements(text)
        if policy_statements:
            analysis_results['policy_statements'] = policy_statements
        
        # Extract potential vulnerabilities
        vulnerabilities = self._extract_vulnerabilities(text)
        if vulnerabilities:
            analysis_results['potential_vulnerabilities'] = vulnerabilities
        
        # Risk assessment
        risk_assessment = self._assess_risk_level(analysis_results)
        if risk_assessment:
            analysis_results['risk_assessment'] = risk_assessment
        
        return analysis_results
    
    def _extract_policy_statements(self, text: str) -> List[str]:
        """Extract potential security policy statements"""
        policy_patterns = [
            r'policy\s+[^.]*\.',
            r'rule\s+[^.]*\.',
            r'guideline\s+[^.]*\.',
            r'procedure\s+[^.]*\.',
            r'standard\s+[^.]*\.',
            r'requirement\s+[^.]*\.',
            r'mandate\s+[^.]*\.'
        ]
        
        policies = []
        for pattern in policy_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            policies.extend(matches)
        
        return policies[:10]  # Limit to first 10
    
    def _extract_vulnerabilities(self, text: str) -> List[str]:
        """Extract potential security vulnerabilities or issues"""
        vulnerability_indicators = [
            r'vulnerability.*[^.]*\.',
            r'weakness.*[^.]*\.',
            r'risk.*[^.]*\.',
            r'threat.*[^.]*\.',
            r'exploit.*[^.]*\.',
            r'cve-\d{4}-\d+',
            r'cwe-\d+',
            r'security\s+hole',
            r'backdoor',
            r'privilege\s+escalation'
        ]
        
        vulnerabilities = []
        for pattern in vulnerability_indicators:
            matches = re.findall(pattern, text, re.IGNORECASE)
            vulnerabilities.extend(matches)
        
        return vulnerabilities[:10]  # Limit to first 10
    
    def _assess_risk_level(self, analysis_results: Dict[str, List[str]]) -> Dict[str, str]:
        """Assess risk level based on security findings"""
        risk_assessment = {
            'overall_risk': 'low',
            'high_risk_items': 0,
            'medium_risk_items': 0,
            'low_risk_items': 0
        }
        
        for category, findings in analysis_results.items():
            if not findings:
                continue
                
            for finding in findings:
                finding_lower = finding.lower()
                
                # Check for high-risk indicators
                if any(indicator in finding_lower for indicator in self.risk_levels['high']):
                    risk_assessment['high_risk_items'] += 1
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
    
    def generate_insights(self, analysis_results: Dict[str, List[str]]) -> Dict[str, str]:
        """Generate insights based on analysis results"""
        insights = {}
        
        # Firewall analysis
        if 'firewall_rules' in analysis_results:
            firewall_count = len(analysis_results['firewall_rules'])
            insights['firewall_analysis'] = f"Found {firewall_count} firewall rules that may need review"
        
        # IAM analysis
        if 'iam_policies' in analysis_results:
            iam_count = len(analysis_results['iam_policies'])
            insights['iam_analysis'] = f"Identified {iam_count} IAM policies for security review"
        
        # IDS/IPS analysis
        if 'ids_ips_logs' in analysis_results:
            ids_count = len(analysis_results['ids_ips_logs'])
            insights['ids_analysis'] = f"Detected {ids_count} potential security events"
        
        # Vulnerability analysis
        if 'potential_vulnerabilities' in analysis_results:
            vuln_count = len(analysis_results['potential_vulnerabilities'])
            insights['vulnerability_analysis'] = f"Found {vuln_count} potential security issues"
        
        # Risk assessment
        if 'risk_assessment' in analysis_results:
            risk_level = analysis_results['risk_assessment']['overall_risk']
            insights['risk_summary'] = f"Overall risk level: {risk_level.upper()}"
        
        # Overall security posture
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
        
        # Deduct points for vulnerabilities
        if 'potential_vulnerabilities' in analysis_results:
            score -= len(analysis_results['potential_vulnerabilities']) * 15
        
        # Ensure score doesn't go below 0
        return max(0, score)
    
    def export_analysis_report(self, analysis_results: Dict[str, List[str]], filename: str = None) -> str:
        """Export analysis results to JSON format"""
        if not filename:
            filename = f"security_analysis_{int(time.time())}.json"
        
        report = {
            'timestamp': time.time(),
            'analysis_results': analysis_results,
            'insights': self.generate_insights(analysis_results),
            'security_score': self.get_security_score(analysis_results)
        }
        
        return json.dumps(report, indent=2)
    
    def validate_analysis_accuracy(self, text: str, expected_security_content: List[str]) -> Dict[str, float]:
        """Validate security analysis accuracy"""
        analysis_results = self.analyze_content(text)
        
        # Extract all found security content
        found_content = []
        for category, findings in analysis_results.items():
            if isinstance(findings, list):
                found_content.extend(findings)
        
        # Calculate precision and recall
        true_positives = len(set(found_content) & set(expected_security_content))
        false_positives = len(set(found_content) - set(expected_security_content))
        false_negatives = len(set(expected_security_content) - set(found_content))
        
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