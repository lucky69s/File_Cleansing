"""
Test Security Content for VIT File Cleansing System
Test files that match the security content types shown in the provided images
"""

import os
import json

def create_test_files():
    """Create test files that match the security content from the provided images"""
    
    # Create test directory
    test_dir = "test_security_content"
    os.makedirs(test_dir, exist_ok=True)
    
    # 1. Network Architecture Document (from network diagram image)
    network_architecture = """
    NETWORK SECURITY ARCHITECTURE
    
    This document outlines our network security architecture with the following zones:
    
    INTERNET Zone:
    - Remote Employee access via VPN Gateway
    - Remote Office connections
    - Mobile Devices access
    - Untrusted Client connections to Load Balancer
    
    DMZ Zone:
    - VPN Gateway for secure remote access
    - Firewall for traffic filtering
    - Load Balancer (LB) for traffic distribution
    - Security controls between INTERNET and TRUSTED zones
    
    TRUSTED Zone:
    - Internal Services servers
    - Application Services
    - Firewall controls
    - Internal network segmentation
    
    PRIVILEGED Zone:
    - Mainframe systems
    - Critical infrastructure
    - Restricted access controls
    - High-security requirements
    
    Security Controls:
    - Multiple firewalls between zones
    - VPN Gateway for secure access
    - Load balancing for availability
    - Network segmentation for isolation
    """
    
    with open(f"{test_dir}/network_architecture.txt", "w") as f:
        f.write(network_architecture)
    
    # 2. Access Control Document (from key card reader image)
    access_control = """
    ACCESS CONTROL SYSTEM DOCUMENTATION
    
    Physical Access Controls:
    - Key card reader system installed
    - Badge-only entry required
    - Biometric scanner integration
    - Access control system with time display (14:46)
    
    Security Features:
    - Card reader with screen display
    - Numeric keypad for manual entry
    - Biometric fingerprint scanner
    - Access denied/granted notifications
    
    Room Access:
    - Room 211 - IDF/ELECTRICAL
    - Restricted access areas
    - Emergency exit procedures
    - Visitor access controls
    
    Compliance:
    - Access logs maintained
    - Security camera monitoring
    - Regular access reviews
    - Incident response procedures
    """
    
    with open(f"{test_dir}/access_control.txt", "w") as f:
        f.write(access_control)
    
    # 3. Data Destruction Certificate (from certificate image)
    data_destruction = """
    CERTIFICATE OF DATA DESTRUCTION
    
    This certifies that the following data and associated digital files have been permanently destroyed in compliance with data protection regulations and security standards:
    
    Type of Data Destroyed: Confidential client data, backup files, and encrypted records
    Quantity Destroyed: 1,000 GB of data
    Destruction Method: Secure data wiping and physical destruction of storage devices
    
    The above data has been irreversibly destroyed to prevent unauthorized access and ensure compliance with privacy laws.
    
    Data Security Officer: Javier Jacobs
    Date: 2024-01-15
    Certificate ID: DD-2024-001
    """
    
    with open(f"{test_dir}/data_destruction_certificate.txt", "w") as f:
        f.write(data_destruction)
    
    # 4. Visitor Log (from visitor log image)
    visitor_log = """
    VISITORS LOG BOOK - PLEASE SIGN IN
    MONTH: March    YEAR: 2023
    
    # | DATE     | NAME              | REASON FOR VISIT    | TIME IN | TIME OUT | SIGN/INITIALS
    01 | 22/03/23 | Kate Hopkins      | Sales Demo         | 10.25am | 11.35am  | K. Hopkins
    02 | 22/03/23 | Kelly van Stom    | Meeting James Hodden|        |          | 
    03 | 23/03/23 | John Smith        | Security Review    | 09.15am | 10.30am  | J. Smith
    04 | 23/03/23 | Sarah Johnson     | IT Support         | 14.00pm | 15.30pm  | S. Johnson
    
    Visitor Management:
    - All visitors must sign in
    - Reason for visit required
    - Time in/out tracking
    - Security escort required for restricted areas
    """
    
    with open(f"{test_dir}/visitor_log.txt", "w") as f:
        f.write(visitor_log)
    
    # 5. IAM Policy Document (from IAM policy JSON image)
    iam_policy = """
    AWS IAM POLICY DOCUMENTATION
    
    GroupName: Test-Group
    PolicyName: S3-ReadOnly-Policy
    
    PolicyDocument:
    {
        "Statement": [
            {
                "Action": ["s3:Get*", "s3:List*"],
                "Resource": "*",
                "Effect": "Allow"
            }
        ]
    }
    
    Policy Details:
    - Group: Test-Group
    - Policy: S3-ReadOnly-Policy
    - Actions: s3:Get*, s3:List*
    - Resource: All S3 buckets
    - Effect: Allow
    
    Security Considerations:
    - Read-only access to S3
    - No write permissions
    - Regular policy reviews
    - Access logging enabled
    """
    
    with open(f"{test_dir}/iam_policy.txt", "w") as f:
        f.write(iam_policy)
    
    # 6. Firewall Rules (from firewall rules table image)
    firewall_rules = """
    FIREWALL RULES CONFIGURATION
    
    Rule Name: default-allow-internal
    Direction: ingress
    Priority: 65534
    Source Ranges: 10.128.0.0/9
    Action: allow
    Protocols and Ports: tcp:0-65535, udp:0-65535, icmp
    Description: Permits incoming connections to VM instances from other instances within the same VPC network.
    
    Rule Name: default-allow-ssh
    Direction: ingress
    Priority: 65534
    Source Ranges: 0.0.0.0/0
    Action: allow
    Protocols and Ports: tcp:22
    Description: Lets you connect to instances with tools such as ssh, scp, or sftp.
    
    Rule Name: default-allow-rdp
    Direction: ingress
    Priority: 65534
    Source Ranges: 0.0.0.0/0
    Action: allow
    Protocols and Ports: tcp:3389
    Description: Lets you connect to instances using the Microsoft Remote Desktop Protocol (RDP).
    
    Rule Name: default-allow-icmp
    Direction: ingress
    Priority: 65534
    Source Ranges: 0.0.0.0/0
    Action: allow
    Protocols and Ports: icmp
    Description: Lets you use tools such as ping.
    """
    
    with open(f"{test_dir}/firewall_rules.txt", "w") as f:
        f.write(firewall_rules)
    
    # 7. Two-Factor Authentication (from 2FA interface image)
    two_factor_auth = """
    TWO-FACTOR AUTHENTICATION SYSTEM
    
    ACME Duo Push Authentication
    
    Check for a Duo Push
    Verify it's you by approving the notification sent to your device.
    
    Sent to Android (••••••••-1311)
    
    Authentication Process:
    1. User initiates login
    2. Duo Push notification sent
    3. User approves on mobile device
    4. Access granted to system
    
    Security Features:
    - Duo Push integration
    - Mobile device verification
    - ACME branding
    - Alternative authentication methods
    - Help and support options
    
    Compliance:
    - MFA required for all users
    - Regular security reviews
    - Incident response procedures
    """
    
    with open(f"{test_dir}/two_factor_auth.txt", "w") as f:
        f.write(two_factor_auth)
    
    # 8. AWS CLI Commands (from AWS CLI command image)
    aws_cli_commands = """
    AWS CLI COMMANDS AND CONFIGURATION
    
    Command: aws iam create-role
    Parameters:
    --role-name Test-Role
    --assume-role-policy-document file://Test-Role-Trust-Policy.json
    --max-session-duration 7200
    
    Output:
    {
        "Role": {
            "Path": "/",
            "RoleName": "Test-Role",
            "RoleId": "AKIAIOSFODNN7EXAMPLE",
            "Arn": "arn:aws:iam::12345678012:role/Test-Role",
            "CreateDate": "2023-05-24T23:50:25+00:00",
            "AssumeRolePolicyDocument": {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Sid": "Statement1",
                        "Effect": "Allow",
                        "Principal": {
                            "AWS": "arn:aws:iam::12345678012:root"
                        },
                        "Action": "sts:AssumeRole"
                    }
                ]
            }
        }
    }
    
    Security Notes:
    - Role created with trust policy
    - Maximum session duration: 2 hours
    - Root user can assume role
    - Regular access reviews required
    """
    
    with open(f"{test_dir}/aws_cli_commands.txt", "w") as f:
        f.write(aws_cli_commands)
    
    # 9. Network Monitoring (from network monitor image)
    network_monitoring = """
    NETWORK MONITORING SYSTEM
    
    10-Strike Network Monitor Pro
    Mode: Database Administrator
    
    CCTV Cameras:
    - 192.168.0.1: RTSP - Outdoor parking lot
    - 192.168.1.2: RTSP - Building exterior
    - 192.168.1.3: RTSP - Indoor hallway
    - 192.168.1.4: RTSP - Indoor corridor
    - 192.168.1.5: RTSP - Stairwell
    - 192.168.1.6: RTSP - Parking area
    - 192.168.1.7: RTSP - Stairwell
    - 192.168.1.8: RTSP - Corridor
    
    Monitoring Features:
    - Real-time video streaming
    - Network device monitoring
    - Performance metrics
    - Alert management
    - Dashboard views
    
    Security Controls:
    - Video surveillance
    - Network monitoring
    - Access logging
    - Incident detection
    """
    
    with open(f"{test_dir}/network_monitoring.txt", "w") as f:
        f.write(network_monitoring)
    
    # 10. Azure Conditional Access (from Azure portal image)
    azure_conditional_access = """
    AZURE CONDITIONAL ACCESS POLICIES
    
    Azure Active Directory
    Conditional Access | Policies
    
    Policy Name: Require MFA for admins
    Policy Name: Block legacy authentication
    Policy Name: Require MFA for Azure management
    Policy Name: Require MFA for all users
    
    Security Features:
    - Multi-factor authentication required
    - Legacy authentication blocked
    - Azure management protection
    - User access controls
    
    Compliance:
    - Named locations configured
    - Custom controls enabled
    - Terms of use defined
    - VPN connectivity managed
    
    Monitoring:
    - Policy compliance tracking
    - Access attempt logging
    - Security incident reporting
    - Regular policy reviews
    """
    
    with open(f"{test_dir}/azure_conditional_access.txt", "w") as f:
        f.write(azure_conditional_access)
    
    # 11. Floor Plan Security (from floor plan image)
    floor_plan_security = """
    FLOOR PLAN SECURITY DOCUMENTATION
    
    Physical Security Layout:
    
    RESTRICTED Areas:
    - Server Room (red outline)
    - Confidential Archive
    - Path of access controls
    
    SECURITY ZONE:
    - Reception area (yellow highlight)
    - Badge-only Entry
    - Visitor Check-in
    
    Security Cameras:
    - Top-left office camera
    - Bottom-left office camera
    - Hallway surveillance camera
    
    Access Controls:
    - Badge-only entry required
    - Emergency exit procedures
    - Visitor management
    - Restricted area access
    
    Compliance:
    - Physical security controls
    - Access point monitoring
    - Incident response procedures
    - Regular security audits
    """
    
    with open(f"{test_dir}/floor_plan_security.txt", "w") as f:
        f.write(floor_plan_security)
    
    # Create a summary file
    summary = {
        "test_files_created": [
            "network_architecture.txt",
            "access_control.txt", 
            "data_destruction_certificate.txt",
            "visitor_log.txt",
            "iam_policy.txt",
            "firewall_rules.txt",
            "two_factor_auth.txt",
            "aws_cli_commands.txt",
            "network_monitoring.txt",
            "azure_conditional_access.txt",
            "floor_plan_security.txt"
        ],
        "security_content_types": [
            "Network Architecture",
            "Access Control",
            "Data Destruction",
            "Visitor Management",
            "IAM Policies",
            "Firewall Rules",
            "Two-Factor Authentication",
            "AWS CLI Commands",
            "Network Monitoring",
            "Azure Conditional Access",
            "Floor Plan Security"
        ],
        "description": "Test files created to match the security content types shown in the provided VIT images"
    }
    
    with open(f"{test_dir}/test_summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    
    print(f"✅ Created {len(summary['test_files_created'])} test files in '{test_dir}' directory")
    print("📁 Test files created:")
    for file in summary['test_files_created']:
        print(f"   - {file}")
    
    return test_dir

if __name__ == "__main__":
    create_test_files()
