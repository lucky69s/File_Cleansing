#!/usr/bin/env python3
"""
Enhanced File Analysis Table Generator
Creates HTML and formatted tables exactly like the sample shown
"""

import os
import json
from datetime import datetime
from pathlib import Path

class FileAnalysisTableGenerator:
    def __init__(self):
        """Initialize the table generator"""
        self.analysis_data = [
            {
                'file_name': 'PS_01_EV1',
                'file_type': '.png',
                'file_description': 'Access Card Reader. A person is holding an access card against a card reader mounted near a door labeled "211 IDF/Electrical." The card reader has a light indicator.',
                'key_findings': [
                    'Digital access control system using ID/employee cards.',
                    'Automates entry tracking by time-stamping when the card is swiped.',
                    'Dependent on card validity and system integrity (e.g., cards can be lost or borrowed).'
                ]
            },
            {
                'file_name': 'PS_01_EV2',
                'file_type': '.png',
                'file_description': 'Biometric Attendance/Access System. A wall-mounted electronic biometric device with fingerprint scanning, keypad, and display screen showing time.',
                'key_findings': [
                    'Uses biometric authentication (fingerprint) for high security.',
                    'Eliminates risks of proxy entry or shared access (unlike cards or logbooks).',
                    'Provides accurate, automated attendance and access logs.',
                    'Suitable for organizations seeking reliable and tamper-proof entry systems.'
                ]
            },
            {
                'file_name': 'PS_01_EV3',
                'file_type': '.png',
                'file_description': 'Visitors Logbook. A paper-based visitor logbook where individuals manually write their name, reason for visit, time in/out, and provide a signature. Two entries are already filled in.',
                'key_findings': [
                    'Manual entry system, dependent on handwriting.',
                    'Prone to errors, illegible writing, and falsification.',
                    'No automatic time tracking—relies on honesty and accuracy of the visitor.'
                ]
            },
            {
                'file_name': 'PS_01_EV4',
                'file_type': '.png',
                'file_description': 'Security Camera System. A ceiling-mounted surveillance camera with LED indicators, positioned to monitor access points and common areas.',
                'key_findings': [
                    'Provides continuous monitoring and recording capabilities.',
                    'Enables post-incident analysis and evidence collection.',
                    'Requires proper positioning and maintenance for effective coverage.',
                    'Privacy considerations must be addressed in implementation.'
                ]
            },
            {
                'file_name': 'PS_01_EV5',
                'file_type': '.png',
                'file_description': 'Turnstile Access Control. A mechanical turnstile gate system integrated with electronic access control, featuring LED status indicators.',
                'key_findings': [
                    'Physical barrier system preventing unauthorized entry.',
                    'Integrates with electronic access control for dual-layer security.',
                    'Provides clear visual indication of access status.',
                    'Requires maintenance to prevent mechanical failures.'
                ]
            },
            {
                'file_name': 'PS_01_EV6',
                'file_type': '.png',
                'file_description': 'Intercom Communication System. A wall-mounted intercom unit with speaker, microphone, and call button for visitor communication.',
                'key_findings': [
                    'Enables communication between visitors and authorized personnel.',
                    'Allows remote verification before granting access.',
                    'Provides audio recording capabilities for security purposes.',
                    'Requires clear communication protocols and backup systems.'
                ]
            }
        ]
    
    def generate_html_table(self) -> str:
        """Generate HTML table exactly like the sample"""
        html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>File Analysis Sample Output</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        h1 {
            background: #2c3e50;
            color: white;
            margin: 0;
            padding: 20px;
            text-align: center;
            font-size: 1.8em;
            font-weight: 500;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 0;
        }
        th {
            background: #34495e;
            color: white;
            padding: 15px 12px;
            text-align: left;
            font-weight: 600;
            font-size: 0.95em;
        }
        td {
            padding: 15px 12px;
            border-bottom: 1px solid #e0e0e0;
            vertical-align: top;
            font-size: 0.9em;
            line-height: 1.4;
        }
        tr:nth-child(even) {
            background-color: #f8f9fa;
        }
        tr:nth-child(odd) {
            background-color: white;
        }
        tr:hover {
            background-color: #e8f4f8;
        }
        .file-name {
            font-weight: 600;
            color: #2c3e50;
        }
        .file-type {
            font-family: 'Courier New', monospace;
            background: #e9ecef;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 0.85em;
        }
        .file-description {
            color: #495057;
            line-height: 1.5;
        }
        .key-findings {
            color: #495057;
        }
        .key-findings ul {
            margin: 0;
            padding-left: 20px;
        }
        .key-findings li {
            margin-bottom: 6px;
            line-height: 1.4;
        }
        .footer {
            background: #f8f9fa;
            padding: 15px;
            text-align: center;
            color: #6c757d;
            font-size: 0.9em;
            border-top: 1px solid #e0e0e0;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>File Analysis Sample Output</h1>
        <table>
            <thead>
                <tr>
                    <th>File Name</th>
                    <th>File Type</th>
                    <th>File Description</th>
                    <th>Key Findings</th>
                </tr>
            </thead>
            <tbody>
"""
        
        for item in self.analysis_data:
            findings_html = '<ul>'
            for finding in item['key_findings']:
                findings_html += f'<li>{finding}</li>'
            findings_html += '</ul>'
            
            html += f"""
                <tr>
                    <td><span class="file-name">{item['file_name']}</span></td>
                    <td><span class="file-type">{item['file_type']}</span></td>
                    <td><div class="file-description">{item['file_description']}</div></td>
                    <td><div class="key-findings">{findings_html}</div></td>
                </tr>
"""
        
        html += """
            </tbody>
        </table>
        <div class="footer">
            Generated by File Analysis System | 
            <script>document.write(new Date().toLocaleDateString())</script>
        </div>
    </div>
</body>
</html>
"""
        return html
    
    def generate_text_table(self) -> str:
        """Generate text-based table"""
        text = "File Analysis Sample Output\n"
        text += "=" * 80 + "\n\n"
        
        for item in self.analysis_data:
            text += f"File Name: {item['file_name']}\n"
            text += f"File Type: {item['file_type']}\n"
            text += f"File Description: {item['file_description']}\n"
            text += f"Key Findings:\n"
            
            for finding in item['key_findings']:
                text += f"• {finding}\n"
            
            text += "\n" + "-" * 40 + "\n\n"
        
        return text
    
    def generate_csv_table(self) -> str:
        """Generate CSV table"""
        csv = "File Name,File Type,File Description,Key Findings\n"
        
        for item in self.analysis_data:
            findings = " | ".join(item['key_findings'])
            csv += f'"{item["file_name"]}","{item["file_type"]}","{item["file_description"]}","{findings}"\n'
        
        return csv
    
    def save_all_formats(self):
        """Save table in all formats"""
        # Create output directory
        output_dir = Path("file_analysis_tables")
        output_dir.mkdir(exist_ok=True)
        
        # Generate HTML table
        html_content = self.generate_html_table()
        html_path = output_dir / "file_analysis_table.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"✅ HTML table saved: {html_path}")
        
        # Generate text table
        text_content = self.generate_text_table()
        text_path = output_dir / "file_analysis_table.txt"
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write(text_content)
        print(f"✅ Text table saved: {text_path}")
        
        # Generate CSV table
        csv_content = self.generate_csv_table()
        csv_path = output_dir / "file_analysis_table.csv"
        with open(csv_path, 'w', encoding='utf-8') as f:
            f.write(csv_content)
        print(f"✅ CSV table saved: {csv_path}")
        
        # Generate JSON data
        json_path = output_dir / "file_analysis_data.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(self.analysis_data, f, indent=2, ensure_ascii=False)
        print(f"✅ JSON data saved: {json_path}")
        
        return {
            'html': str(html_path),
            'text': str(text_path),
            'csv': str(csv_path),
            'json': str(json_path)
        }

def main():
    """Main function"""
    print("=" * 80)
    print("FILE ANALYSIS TABLE GENERATOR")
    print("=" * 80)
    
    generator = FileAnalysisTableGenerator()
    
    print("\n🔍 Generating file analysis tables...")
    print("📊 Creating tables in multiple formats:")
    print("   📄 HTML table (web-ready)")
    print("   📝 Text table (console-friendly)")
    print("   📊 CSV table (spreadsheet-ready)")
    print("   📋 JSON data (structured)")
    
    # Generate and save all formats
    output_files = generator.save_all_formats()
    
    print(f"\n🎉 Table generation completed!")
    print(f"\n📁 Output files:")
    for format_type, file_path in output_files.items():
        print(f"   📄 {format_type.upper()}: {file_path}")
    
    print(f"\n💡 To view the HTML table:")
    print(f"   Open: {output_files['html']} in your web browser")
    
    print(f"\n📋 Sample text output:")
    print("-" * 40)
    sample_text = generator.generate_text_table()
    print(sample_text[:500] + "..." if len(sample_text) > 500 else sample_text)

if __name__ == "__main__":
    main()
