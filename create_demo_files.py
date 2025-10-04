"""
Create demonstration files with known PII, logos, and security content
for testing the VIT Campus Connect system
"""

import os
from PIL import Image, ImageDraw, ImageFont
import random

def create_test_document_with_pii():
    """Create a test document with known PII content"""
    content = """
VIT Campus Connect - Client Security Assessment Report

Client Information:
==================
Company Name: TechCorp Solutions Pvt Ltd
Contact Person: Dr. Rajesh Kumar Sharma
Email: rajesh.sharma@techcorp.com
Phone: +91-9876543210
Alternate Phone: +91-11-23456789
Aadhaar Number: 1234-5678-9012
Address: 456 Business Park, Sector 5, Gurgaon, Haryana 122001
Employee ID: TC001
Department: Information Security

Security Assessment Details:
===========================
Assessment Date: September 5, 2025
Assessor: Security Team Lead
Client Contact: priya.singh@techcorp.com
Phone: +91-9876543211

Findings:
---------
1. Firewall Configuration Issues
   - Rule violation detected at IP 192.168.1.100
   - Unauthorized access attempt from 10.0.0.5
   - IDS alert: Suspicious activity pattern detected

2. IAM Policy Violations
   - User john.doe@techcorp.com attempted unauthorized access
   - Role assignment issues found
   - MFA not enabled for critical accounts

3. Network Security Issues
   - VLAN 100 configuration problems
   - Unencrypted data transmission detected
   - SSL certificate expired

Vulnerabilities Found:
---------------------
- CVE-2023-1234: SQL injection vulnerability in web application
- CVE-2023-5678: Cross-site scripting (XSS) vulnerability
- Weak password policy implementation
- Unpatched systems identified

Recommendations:
---------------
1. Implement multi-factor authentication (MFA) for all users
2. Update firewall rules and access control lists
3. Conduct quarterly security audits
4. Implement data encryption for sensitive information
5. Regular security training for employees

Compliance Status:
-----------------
- GDPR Compliance: Partially Compliant
- ISO 27001: Needs Improvement
- SOC 2: Not Compliant

Next Steps:
-----------
1. Immediate: Fix critical vulnerabilities
2. Short-term: Implement MFA and update policies
3. Long-term: Achieve full compliance certification

Report prepared by: VIT Security Consultants
Date: September 5, 2025
Contact: security@vit.edu
Phone: +91-9876543212
    """
    
    with open("demo_document_with_pii.txt", "w", encoding="utf-8") as f:
        f.write(content)
    
    print("✅ Created demo_document_with_pii.txt")

def create_test_document_with_security_content():
    """Create a test document with security-related content"""
    content = """
Security Incident Response Report
================================

Incident ID: INC-2025-001
Date: September 5, 2025
Severity: High
Status: Under Investigation

Incident Summary:
----------------
A security breach was detected in the client's network infrastructure.
Multiple security systems triggered alerts indicating unauthorized access.

Technical Details:
-----------------
1. Firewall Rules Violation
   - Source IP: 192.168.1.100
   - Destination: 10.0.0.5
   - Protocol: TCP/22 (SSH)
   - Action: BLOCKED

2. Intrusion Detection System (IDS) Alerts
   - Alert ID: IDS-001
   - Timestamp: 2025-09-05 14:30:25
   - Severity: HIGH
   - Description: Multiple failed login attempts detected

3. Network Configuration Issues
   - VLAN 100: Misconfigured access control
   - Switch Port: 24
   - Status: Isolated

4. Authentication Failures
   - User: admin@client.com
   - Attempts: 15 failed logins
   - Time Window: 2 minutes
   - Source: 192.168.1.100

Security Policies Violated:
--------------------------
1. IAM Policy: "No unauthorized access to production systems"
2. Network Policy: "All external connections must use VPN"
3. Authentication Policy: "MFA required for admin accounts"

Vulnerabilities Exploited:
-------------------------
- CVE-2023-1234: SQL injection in web application
- CVE-2023-5678: Cross-site scripting vulnerability
- CVE-2023-9012: Buffer overflow in authentication service

Response Actions Taken:
-----------------------
1. Immediate isolation of affected systems
2. Blocked suspicious IP addresses
3. Reset all admin passwords
4. Enabled additional monitoring

Recommendations:
---------------
1. Implement network segmentation
2. Deploy advanced threat detection
3. Conduct security awareness training
4. Regular penetration testing
5. Update incident response procedures

Compliance Impact:
-----------------
- GDPR: Potential data breach notification required
- ISO 27001: Security incident management process activated
- SOC 2: Control deficiencies identified

Next Steps:
-----------
1. Complete forensic analysis
2. Implement additional security controls
3. Update security policies
4. Conduct post-incident review

Prepared by: VIT Security Team
Reviewed by: Chief Information Security Officer
Approved by: Security Director
    """
    
    with open("demo_security_incident_report.txt", "w", encoding="utf-8") as f:
        f.write(content)
    
    print("✅ Created demo_security_incident_report.txt")

def create_test_image_with_logos():
    """Create a test image with simple logos for testing"""
    # Create a simple image with text and basic shapes that could represent logos
    img = Image.new('RGB', (800, 600), color='white')
    draw = ImageDraw.Draw(img)
    
    # Add some text that looks like a document
    try:
        # Try to use a default font
        font = ImageFont.load_default()
    except:
        font = None
    
    # Add title
    draw.text((50, 50), "VIT Campus Connect - Security Report", fill='black', font=font)
    draw.text((50, 100), "Client: TechCorp Solutions", fill='black', font=font)
    draw.text((50, 150), "Contact: rajesh.sharma@techcorp.com", fill='black', font=font)
    draw.text((50, 200), "Phone: +91-9876543210", fill='black', font=font)
    
    # Add some shapes that could represent logos
    # Logo 1 - Circle
    draw.ellipse([600, 50, 700, 150], fill='blue', outline='black', width=2)
    draw.text((620, 90), "LOGO", fill='white', font=font)
    
    # Logo 2 - Rectangle
    draw.rectangle([600, 200, 750, 300], fill='red', outline='black', width=2)
    draw.text((620, 240), "BRAND", fill='white', font=font)
    
    # Logo 3 - Triangle
    draw.polygon([(650, 350), (600, 450), (700, 450)], fill='green', outline='black', width=2)
    draw.text((620, 390), "CORP", fill='white', font=font)
    
    # Add some security-related content
    draw.text((50, 300), "Security Findings:", fill='black', font=font)
    draw.text((50, 330), "1. Firewall rules need updating", fill='black', font=font)
    draw.text((50, 360), "2. IAM policies require review", fill='black', font=font)
    draw.text((50, 390), "3. Network configuration issues", fill='black', font=font)
    
    # Save the image
    img.save("demo_document_with_logos.jpg", "JPEG", quality=95)
    print("✅ Created demo_document_with_logos.jpg")

def create_test_excel_with_pii():
    """Create a test Excel file with PII data"""
    import pandas as pd
    
    data = {
        'Employee Name': ['Rajesh Kumar', 'Priya Singh', 'Amit Sharma', 'Sneha Patel'],
        'Email': ['rajesh.kumar@company.com', 'priya.singh@company.com', 'amit.sharma@company.com', 'sneha.patel@company.com'],
        'Phone': ['+91-9876543210', '+91-9876543211', '+91-9876543212', '+91-9876543213'],
        'Aadhaar': ['1234-5678-9012', '2345-6789-0123', '3456-7890-1234', '4567-8901-2345'],
        'Address': ['123 Main St, Mumbai', '456 Park Ave, Delhi', '789 Business Rd, Bangalore', '321 Tech St, Pune'],
        'Department': ['IT', 'HR', 'Finance', 'Marketing'],
        'Salary': [50000, 45000, 55000, 48000]
    }
    
    df = pd.DataFrame(data)
    df.to_excel("demo_employee_data_with_pii.xlsx", index=False)
    print("✅ Created demo_employee_data_with_pii.xlsx")

def create_test_pdf_with_content():
    """Create a simple PDF with content (requires reportlab)"""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        c = canvas.Canvas("demo_security_report.pdf", pagesize=letter)
        
        # Add content
        c.drawString(100, 750, "VIT Campus Connect - Security Assessment Report")
        c.drawString(100, 720, "Client: TechCorp Solutions Pvt Ltd")
        c.drawString(100, 690, "Contact: rajesh.sharma@techcorp.com")
        c.drawString(100, 660, "Phone: +91-9876543210")
        c.drawString(100, 630, "Aadhaar: 1234-5678-9012")
        
        c.drawString(100, 580, "Security Findings:")
        c.drawString(100, 550, "1. Firewall rules need updating")
        c.drawString(100, 520, "2. IAM policies require review")
        c.drawString(100, 490, "3. Network configuration issues")
        
        c.drawString(100, 440, "Vulnerabilities:")
        c.drawString(100, 410, "- CVE-2023-1234: SQL injection")
        c.drawString(100, 380, "- CVE-2023-5678: XSS vulnerability")
        c.drawString(100, 350, "- Weak password policy")
        
        c.drawString(100, 300, "Recommendations:")
        c.drawString(100, 270, "1. Implement MFA")
        c.drawString(100, 240, "2. Update security policies")
        c.drawString(100, 210, "3. Conduct security training")
        
        c.save()
        print("✅ Created demo_security_report.pdf")
        
    except ImportError:
        print("❌ reportlab not available, skipping PDF creation")

def main():
    """Create all demonstration files"""
    print("🎯 Creating VIT Campus Connect Demonstration Files")
    print("=" * 50)
    
    create_test_document_with_pii()
    create_test_document_with_security_content()
    create_test_image_with_logos()
    create_test_excel_with_pii()
    create_test_pdf_with_content()
    
    print("\n✅ All demonstration files created successfully!")
    print("\n📁 Files created:")
    print("- demo_document_with_pii.txt (contains PII)")
    print("- demo_security_incident_report.txt (contains security content)")
    print("- demo_document_with_logos.jpg (contains logos)")
    print("- demo_employee_data_with_pii.xlsx (contains PII in Excel)")
    print("- demo_security_report.pdf (contains PII in PDF)")
    
    print("\n🧪 You can now test these files in the VIT Campus Connect system!")

if __name__ == "__main__":
    main()
