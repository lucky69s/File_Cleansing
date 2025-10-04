"""
Create Test Files for Complete VIT Solution
Test files that match all security content types including employee access management
"""

import os
import json

def create_complete_test_files():
    """Create test files that match all security content types"""
    
    # Create test directory
    test_dir = "complete_test_files"
    os.makedirs(test_dir, exist_ok=True)
    
    # 1. Employee Access Verification Table (from employee table image)
    employee_access_table = """
    EMPLOYEE ACCESS VERIFICATION TABLE
    
    Employee Full Name | Employee ID | Date of In-Person Verification | Verified By (RA Name) | RA Signature / Initials | Authorized By (Supervisor) | Supervisor Email | Date of Authorization | Token Serial Number | Token Issuance Date
    Margaret Salazar | EMP3203 | 2025-06-13 | Adriana Lee | AL | Emily Santos | smithvirginia@gma | 2025-06-10 | HT-90386-AL | 2025-06-13
    Christopher Francis | EMP32537 | 2025-06-29 | Steven Gilbert | SG | Jessica Sanders | nathanielhill@yaho | 2025-06-28 | HT-91521-AL | 2025-06-01
    Tammy Hardy | EMP99952 | 2025-06-01 | Alicia Coleman | AC | Jennifer Nelson | jonathanalyarez@h | 2025-05-29 | HT-91367-AL | 2025-06-01
    
    Access Management Procedures:
    - Employee verification required for all access requests
    - In-person verification by designated RA (Responsible Authority)
    - Supervisor authorization required for all access grants
    - Token issuance for secure authentication
    - Regular access reviews and audits
    """
    
    with open(f"{test_dir}/employee_access_table.txt", "w") as f:
        f.write(employee_access_table)
    
    # 2. User Registration Process (from user registration document)
    user_registration_process = """
    USER REGISTRATION AND DE-REGISTRATION PROCESS
    
    User Registration Process:
    1. Start - Access request initiated
    2. Access request approved? - Yes/No decision point
    3. If No - Inform requester of rejection
    4. If Yes - Create user account
    5. Create secret authentication information
    6. Assign access rights
    7. Inform user of account creation
    
    Registration Requirements:
    - Role specification required
    - Department information mandatory
    - Start date and duration if applicable
    - Existing user access duplication if applicable
    - Employee number for payroll systems
    
    Access Approval Process:
    - All requests must be approved by system owner
    - Manager with security responsibility
    - Delegation authority must be recorded
    - Regular verification of delegation authority
    
    User Account Creation:
    - IT Service Desk manages account creation
    - System-specific standards followed
    - Account name format standardization
    - Initial program calls configuration
    - Printer assignments as required
    
    Secret Authentication Information:
    - Strong password according to guidelines
    - Random password generation tool
    - Password expiration on first logon
    - User-defined password after initial setup
    - Multi-factor authentication setup if required
    """
    
    with open(f"{test_dir}/user_registration_process.txt", "w") as f:
        f.write(user_registration_process)
    
    # 3. User Access Management Process
    user_access_management = """
    USER ACCESS MANAGEMENT PROCESS
    
    Access Adjustment Process:
    1. Access adjustment request received
    2. Access approval or rejection decision
    3. If approved - Assign access rights
    4. Inform user of changes
    5. If rejected - Inform user of rejection
    6. Finish process
    
    Access Adjustment Requirements:
    - Name of user
    - Department information
    - Date adjustment required from
    - Role changes or department moves
    - Old and new details if applicable
    - Existing user access duplication
    - Modules required
    - Payroll or employee number
    
    Access Approval Process:
    - System owner approval required
    - Manager with security responsibility
    - Delegation authority verification
    - Regular delegation reviews
    
    Access Rights Assignment:
    - IT Service Desk team allocation
    - Group or role placement
    - Approved request specifications
    - Access level determination
    
    User Notification:
    - Successful completion notification
    - Access rights changes communication
    - Security procedure updates
    - Training requirements if applicable
    """
    
    with open(f"{test_dir}/user_access_management.txt", "w") as f:
        f.write(user_access_management)
    
    # 4. User Deregistration Process
    user_deregistration_process = """
    USER DEREGISTRATION PROCESS
    
    Deregistration Process:
    1. Assess current access
    2. Deregistration request received
    3. Assess urgency of request
    4. Disable user account
    5. Retrieve authentication token
    6. Finish process
    
    Deregistration Requirements:
    - Timely notification to IT Service Desk
    - Manager notification responsibility
    - Immediate notification for involuntary termination
    - Telephone notification for urgent cases
    
    Urgency Assessment:
    - Unfriendly terminations - immediate deregistration
    - Voluntary resignations - day of departure
    - Security risk evaluation
    - Access level consideration
    
    Account Disabling:
    - Initial step: disable rather than delete
    - Information retention for audit
    - Outstanding issues resolution
    - System owner permission for deletion
    - All associated accounts disabled
    - Single Sign On (SSO) consideration
    - Order of importance: Finance system before email
    
    Authentication Token Retrieval:
    - Hardware token collection
    - Return to IT Service Desk
    - Termination process completion
    - Security token deactivation
    """
    
    with open(f"{test_dir}/user_deregistration_process.txt", "w") as f:
        f.write(user_deregistration_process)
    
    # 5. Privileged Access Rights Management
    privileged_access_management = """
    MANAGEMENT OF PRIVILEGED ACCESS RIGHTS
    
    Privileged Access Rights:
    - Root or domain administrator access
    - Supervisory access within applications
    - Database administrative access
    - Higher level system access than typical users
    
    Approval Criteria:
    - Alternative methods evaluation
    - User training and expertise assessment
    - Duration of access requirements
    - Security risk evaluation
    - Business justification required
    
    Account Creation Requirements:
    - Separate user account creation
    - Example: "John Smith Admin"
    - Default admin account password protection
    - Expiry date setting for temporary access
    - Usage restrictions emphasis
    - Normal account usage requirement
    
    Review Process:
    - Standard review process application
    - More frequent reviews for sensitive systems
    - Regular access right removal
    - Continuous monitoring
    - Security compliance verification
    """
    
    with open(f"{test_dir}/privileged_access_management.txt", "w") as f:
        f.write(privileged_access_management)
    
    # 6. Access Reviews Process
    access_reviews_process = """
    ACCESS REVIEWS PROCESS
    
    Access Review Process:
    1. Start of review
    2. Inform system owners
    3. Create user access report
    4. Conduct review with system owner(s)
    5. System owner(s) identify changes
    6. Implement changes
    7. Finish process
    
    Review Frequency:
    - Every six months
    - Authorized personnel verification
    - System and network coverage
    - Adequate time allocation
    - Complete review within timeframe
    
    User Access Report Contents:
    - Name of system
    - Username
    - User role title
    - User department
    - User account name
    - Date of user account creation
    - User role(s) assigned
    - Additional access rights assigned
    - Privileged access rights assignment
    - Supporting information provision
    
    System Owner Review:
    - Accounts that should not be maintained
    - People who should not have access (leavers)
    - User accounts with excessive access
    - Incorrect role allocations
    - Generic or shared accounts
    - Policy compliance issues
    
    Issue Identification:
    - List compilation by system owner
    - Information Security Manager notification
    - Urgent issue flagging
    - Action prioritization
    - Implementation according to urgency
    """
    
    with open(f"{test_dir}/access_reviews_process.txt", "w") as f:
        f.write(access_reviews_process)
    
    # 7. Authentication and Security Procedures
    authentication_security = """
    AUTHENTICATION AND SECURITY PROCEDURES
    
    Authentication Methods:
    - Multi-factor authentication (MFA)
    - Passwordless authentication
    - Strong password requirements
    - Password expiration policies
    - Identity verification procedures
    - Access control implementation
    
    Password Policy:
    - Strong password guidelines
    - Random password generation
    - Initial password expiration
    - User-defined password creation
    - Password complexity requirements
    - Regular password changes
    
    Multi-Factor Authentication:
    - Physical token distribution
    - Internal or external post delivery
    - Recorded delivery for external mail
    - Receipt confirmation required
    - Token activation procedures
    - Security training provision
    
    Access Controls:
    - Role-based access control (RBAC)
    - Least privilege principle
    - Regular access reviews
    - Privileged access management
    - Security event monitoring
    - Incident response procedures
    
    Compliance Requirements:
    - GDPR compliance
    - SOX compliance
    - HIPAA compliance
    - PCI DSS requirements
    - ISO 27001 standards
    - SOC 2 compliance
    - NIST guidelines
    - COBIT framework
    """
    
    with open(f"{test_dir}/authentication_security.txt", "w") as f:
        f.write(authentication_security)
    
    # 8. IT Service Desk Procedures
    it_service_desk = """
    IT SERVICE DESK PROCEDURES
    
    Service Desk Functions:
    - User account creation management
    - Account setup procedures
    - Access rights assignment
    - User notification processes
    - Account management
    - System administration
    
    Account Creation Process:
    - Approved request processing
    - System-specific standards application
    - Account name format standardization
    - Initial program calls configuration
    - Printer assignments
    - Security parameter implementation
    
    User Notification:
    - Email notification of account name
    - Password setup instructions
    - Strong password requirements
    - Telephone communication for initial password
    - Identity verification before password communication
    - Secure communication methods
    
    Physical Token Management:
    - Internal post delivery
    - External post with recorded delivery
    - Receipt confirmation
    - Token activation procedures
    - Security training provision
    - Return procedures for terminated users
    """
    
    with open(f"{test_dir}/it_service_desk.txt", "w") as f:
        f.write(it_service_desk)
    
    # 9. Compliance and Policy Documentation
    compliance_policy = """
    COMPLIANCE AND POLICY DOCUMENTATION
    
    Access Control Policy:
    - User access management procedures
    - Role-based access control
    - Least privilege principle
    - Regular access reviews
    - Privileged access management
    - Security incident response
    
    Password Policy:
    - Strong password requirements
    - Password complexity standards
    - Regular password changes
    - Password expiration policies
    - Multi-factor authentication
    - Passwordless authentication options
    
    Security Procedures:
    - User registration procedures
    - Access request processes
    - Approval workflows
    - Account creation standards
    - Deregistration procedures
    - Audit trail maintenance
    
    Compliance Requirements:
    - GDPR data protection
    - SOX financial controls
    - HIPAA healthcare privacy
    - PCI DSS payment security
    - ISO 27001 information security
    - SOC 2 service controls
    - NIST cybersecurity framework
    - COBIT governance framework
    
    Organizational Policies:
    - Access control policy adherence
    - Security standards compliance
    - Regulatory requirement fulfillment
    - Policy review procedures
    - Training requirements
    - Incident reporting procedures
    """
    
    with open(f"{test_dir}/compliance_policy.txt", "w") as f:
        f.write(compliance_policy)
    
    # Create a comprehensive summary file
    summary = {
        "test_files_created": [
            "employee_access_table.txt",
            "user_registration_process.txt",
            "user_access_management.txt",
            "user_deregistration_process.txt",
            "privileged_access_management.txt",
            "access_reviews_process.txt",
            "authentication_security.txt",
            "it_service_desk.txt",
            "compliance_policy.txt"
        ],
        "security_content_types": [
            "Employee Access Verification",
            "User Registration Process",
            "User Access Management",
            "User Deregistration Process",
            "Privileged Access Rights",
            "Access Reviews Process",
            "Authentication Security",
            "IT Service Desk Procedures",
            "Compliance and Policy"
        ],
        "description": "Complete test files created to match all security content types including employee access management and user registration processes"
    }
    
    with open(f"{test_dir}/complete_test_summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    
    print(f"✅ Created {len(summary['test_files_created'])} complete test files in '{test_dir}' directory")
    print("📁 Complete test files created:")
    for file in summary['test_files_created']:
        print(f"   - {file}")
    
    return test_dir

if __name__ == "__main__":
    create_complete_test_files()
