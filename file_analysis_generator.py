#!/usr/bin/env python3
"""
File Analysis Sample Output Generator
Creates structured analysis reports for security-related files following the specified pattern
"""

import os
import json
from datetime import datetime
from pathlib import Path

class FileAnalysisGenerator:
    def __init__(self):
        """Initialize the file analysis generator"""
        self.analysis_templates = {
            'access_control': {
                'description': 'Access Control System',
                'findings_template': [
                    'Digital access control system using ID/employee cards.',
                    'Automates entry tracking by time-stamping when the card is swiped.',
                    'Dependent on card validity and system integrity (e.g., cards can be lost or borrowed).'
                ]
            },
            'biometric': {
                'description': 'Biometric Attendance/Access System',
                'findings_template': [
                    'Uses biometric authentication (fingerprint) for high security.',
                    'Eliminates risks of proxy entry or shared access (unlike cards or logbooks).',
                    'Provides accurate, automated attendance and access logs.',
                    'Suitable for organizations seeking reliable and tamper-proof entry systems.'
                ]
            },
            'visitor_log': {
                'description': 'Visitors Logbook',
                'findings_template': [
                    'Manual entry system, dependent on handwriting.',
                    'Prone to errors, illegible writing, and falsification.',
                    'No automatic time tracking—relies on honesty and accuracy of the visitor.'
                ]
            },
            'security_camera': {
                'description': 'Security Camera System',
                'findings_template': [
                    'Provides continuous monitoring and recording capabilities.',
                    'Enables post-incident analysis and evidence collection.',
                    'Requires proper positioning and maintenance for effective coverage.',
                    'Privacy considerations must be addressed in implementation.'
                ]
            },
            'keycard_system': {
                'description': 'Keycard Access System',
                'findings_template': [
                    'Electronic keycard system for controlled access.',
                    'Allows for easy access revocation and audit trails.',
                    'Vulnerable to card duplication and unauthorized sharing.',
                    'Requires regular access review and card management protocols.'
                ]
            },
            'turnstile': {
                'description': 'Turnstile Access Control',
                'findings_template': [
                    'Physical barrier system preventing unauthorized entry.',
                    'Integrates with electronic access control for dual-layer security.',
                    'Provides clear visual indication of access status.',
                    'Requires maintenance to prevent mechanical failures.'
                ]
            },
            'intercom_system': {
                'description': 'Intercom Communication System',
                'findings_template': [
                    'Enables communication between visitors and authorized personnel.',
                    'Allows remote verification before granting access.',
                    'Provides audio recording capabilities for security purposes.',
                    'Requires clear communication protocols and backup systems.'
                ]
            },
            'magnetic_lock': {
                'description': 'Magnetic Lock System',
                'findings_template': [
                    'Electromagnetic locking mechanism for secure door control.',
                    'Fail-safe design ensures doors unlock during power outages.',
                    'Requires continuous power supply for operation.',
                    'Integration with access control systems for automated operation.'
                ]
            }
        }
    
    def analyze_file(self, file_path: str, file_type: str = None, custom_description: str = None, 
                    custom_findings: list = None, security_category: str = None) -> dict:
        """
        Analyze a file and generate structured output following the specified pattern
        
        Args:
            file_path: Path to the file to analyze
            file_type: File extension/type (e.g., '.png', '.jpg', '.pdf')
            custom_description: Custom description for the file
            custom_findings: Custom list of findings
            security_category: Security category for template selection
            
        Returns:
            Dictionary with structured analysis
        """
        file_name = Path(file_path).stem
        file_ext = Path(file_path).suffix.lower() if not file_type else file_type
        
        # Determine security category if not provided
        if not security_category:
            security_category = self._detect_security_category(file_name, custom_description)
        
        # Get template or use custom values
        if security_category in self.analysis_templates and not custom_description:
            template = self.analysis_templates[security_category]
            description = template['description']
            findings = template['findings_template'].copy()
        else:
            description = custom_description or "Security System Component"
            findings = custom_findings or ["Security system component requiring analysis."]
        
        # Generate analysis
        analysis = {
            'file_name': file_name,
            'file_type': file_ext,
            'file_description': description,
            'key_findings': findings,
            'analysis_timestamp': datetime.now().isoformat(),
            'security_category': security_category
        }
        
        return analysis
    
    def _detect_security_category(self, file_name: str, description: str = None) -> str:
        """Detect security category based on file name or description"""
        name_lower = file_name.lower()
        desc_lower = (description or "").lower()
        
        # Keywords for category detection
        if any(keyword in name_lower or keyword in desc_lower for keyword in ['card', 'reader', 'swipe']):
            return 'access_control'
        elif any(keyword in name_lower or keyword in desc_lower for keyword in ['biometric', 'fingerprint', 'scan']):
            return 'biometric'
        elif any(keyword in name_lower or keyword in desc_lower for keyword in ['visitor', 'logbook', 'log']):
            return 'visitor_log'
        elif any(keyword in name_lower or keyword in desc_lower for keyword in ['camera', 'cctv', 'surveillance']):
            return 'security_camera'
        elif any(keyword in name_lower or keyword in desc_lower for keyword in ['keycard', 'proximity']):
            return 'keycard_system'
        elif any(keyword in name_lower or keyword in desc_lower for keyword in ['turnstile', 'gate', 'barrier']):
            return 'turnstile'
        elif any(keyword in name_lower or keyword in desc_lower for keyword in ['intercom', 'communication']):
            return 'intercom_system'
        elif any(keyword in name_lower or keyword in desc_lower for keyword in ['magnetic', 'lock', 'door']):
            return 'magnetic_lock'
        else:
            return 'access_control'  # Default category
    
    def generate_sample_output(self) -> list:
        """Generate sample output following the specified pattern"""
        samples = [
            self.analyze_file(
                "PS_01_EV1.png",
                ".png",
                "Access Card Reader",
                [
                    "Digital access control system using ID/employee cards.",
                    "Automates entry tracking by time-stamping when the card is swiped.",
                    "Dependent on card validity and system integrity (e.g., cards can be lost or borrowed)."
                ],
                "access_control"
            ),
            self.analyze_file(
                "PS_01_EV2.png", 
                ".png",
                "Biometric Attendance/Access System",
                [
                    "Uses biometric authentication (fingerprint) for high security.",
                    "Eliminates risks of proxy entry or shared access (unlike cards or logbooks).",
                    "Provides accurate, automated attendance and access logs.",
                    "Suitable for organizations seeking reliable and tamper-proof entry systems."
                ],
                "biometric"
            ),
            self.analyze_file(
                "PS_01_EV3.png",
                ".png", 
                "Visitors Logbook",
                [
                    "Manual entry system, dependent on handwriting.",
                    "Prone to errors, illegible writing, and falsification.",
                    "No automatic time tracking—relies on honesty and accuracy of the visitor."
                ],
                "visitor_log"
            ),
            self.analyze_file(
                "PS_01_EV4.png",
                ".png",
                "Security Camera System",
                [
                    "Provides continuous monitoring and recording capabilities.",
                    "Enables post-incident analysis and evidence collection.",
                    "Requires proper positioning and maintenance for effective coverage.",
                    "Privacy considerations must be addressed in implementation."
                ],
                "security_camera"
            ),
            self.analyze_file(
                "PS_01_EV5.png",
                ".png",
                "Turnstile Access Control",
                [
                    "Physical barrier system preventing unauthorized entry.",
                    "Integrates with electronic access control for dual-layer security.",
                    "Provides clear visual indication of access status.",
                    "Requires maintenance to prevent mechanical failures."
                ],
                "turnstile"
            ),
            self.analyze_file(
                "PS_01_EV6.png",
                ".png",
                "Intercom Communication System",
                [
                    "Enables communication between visitors and authorized personnel.",
                    "Allows remote verification before granting access.",
                    "Provides audio recording capabilities for security purposes.",
                    "Requires clear communication protocols and backup systems."
                ],
                "intercom_system"
            ),
            self.analyze_file(
                "PS_01_EV7.png",
                ".png",
                "Magnetic Lock System",
                [
                    "Electromagnetic locking mechanism for secure door control.",
                    "Fail-safe design ensures doors unlock during power outages.",
                    "Requires continuous power supply for operation.",
                    "Integration with access control systems for automated operation."
                ],
                "magnetic_lock"
            ),
            self.analyze_file(
                "PS_01_EV8.png",
                ".png",
                "Keycard Proximity System",
                [
                    "Electronic keycard system for controlled access.",
                    "Allows for easy access revocation and audit trails.",
                    "Vulnerable to card duplication and unauthorized sharing.",
                    "Requires regular access review and card management protocols."
                ],
                "keycard_system"
            )
        ]
        
        return samples
    
    def format_analysis_table(self, analyses: list) -> str:
        """Format analysis results as a table"""
        table = "File Analysis Sample Output\n"
        table += "=" * 80 + "\n\n"
        
        for analysis in analyses:
            table += f"File Name: {analysis['file_name']}\n"
            table += f"File Type: {analysis['file_type']}\n"
            table += f"File Description: {analysis['file_description']}\n"
            table += f"Key Findings:\n"
            
            for finding in analysis['key_findings']:
                table += f"• {finding}\n"
            
            table += "\n" + "-" * 40 + "\n\n"
        
        return table
    
    def save_analysis_report(self, analyses: list, output_path: str = "file_analysis_report.txt"):
        """Save analysis report to file"""
        report = self.format_analysis_table(analyses)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ Analysis report saved to: {output_path}")
        return output_path
    
    def save_json_report(self, analyses: list, output_path: str = "file_analysis_report.json"):
        """Save analysis report as JSON"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(analyses, f, indent=2, ensure_ascii=False)
        
        print(f"✅ JSON analysis report saved to: {output_path}")
        return output_path

def main():
    """Main function to demonstrate the file analysis generator"""
    print("=" * 80)
    print("FILE ANALYSIS SAMPLE OUTPUT GENERATOR")
    print("=" * 80)
    
    # Initialize generator
    generator = FileAnalysisGenerator()
    
    # Generate sample analyses
    print("\n🔍 Generating sample file analyses...")
    samples = generator.generate_sample_output()
    
    # Display results
    print(f"\n📊 Generated {len(samples)} sample analyses")
    
    # Format and display table
    table_output = generator.format_analysis_table(samples)
    print("\n" + table_output)
    
    # Save reports
    print("💾 Saving analysis reports...")
    generator.save_analysis_report(samples, "file_analysis_sample_output.txt")
    generator.save_json_report(samples, "file_analysis_sample_output.json")
    
    print("\n🎉 File analysis sample output generation completed!")
    print("\n📁 Output files:")
    print("   📄 file_analysis_sample_output.txt - Formatted table report")
    print("   📄 file_analysis_sample_output.json - Structured JSON data")

if __name__ == "__main__":
    main()
