#!/usr/bin/env python3
"""
Enhanced Download Functionality Demo
Demonstrates the comprehensive analysis download options available in the web interfaces
"""

import streamlit as st
import json
from datetime import datetime
from pathlib import Path

def demo_download_options():
    """Demonstrate the enhanced download functionality"""
    
    st.set_page_config(
        page_title="Analysis Download Demo",
        page_icon="📥",
        layout="wide"
    )
    
    st.title("📥 Enhanced Analysis Download Options")
    st.markdown("""
    This demo shows the comprehensive download options available in the web interfaces.
    Users can now download various analysis reports and summaries.
    """)
    
    # Sample analysis results
    sample_results = {
        "original_name": "sample_document.pdf",
        "file_type": ".pdf",
        "processing_timestamp": datetime.now().isoformat(),
        "file_size": 1024000,
        "pii_detected": {
            "names": ["John Doe", "Jane Smith"],
            "emails": ["john.doe@company.com", "jane.smith@company.com"],
            "phones": ["+1-555-123-4567"],
            "addresses": ["123 Security Street, Cyber City"]
        },
        "logos_detected": {
            "page_1": [{"bbox": [100, 200, 300, 400], "confidence": 0.95}]
        },
        "security_elements": {
            "iam_policies": ["User access control policy", "Admin privilege policy"],
            "firewall_rules": ["Allow HTTP traffic", "Block suspicious IPs"],
            "network_config": ["VLAN 10: 192.168.1.0/24", "Default gateway: 192.168.1.1"]
        },
        "cleansed_content": "This is a sample of cleansed content with all PII and sensitive information removed...",
        "processing_time": 2.5
    }
    
    st.header("📊 Sample Analysis Results")
    st.json(sample_results)
    
    st.header("📥 Available Download Options")
    
    # 1. Basic File Downloads
    st.subheader("📁 Basic File Downloads")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.download_button(
            label="📄 Download Cleansed PDF",
            data=b"Sample PDF content (cleansed)",
            file_name="sample_document_cleansed.pdf",
            mime="application/pdf"
        )
    
    with col2:
        st.download_button(
            label="📝 Download Cleansed Text",
            data=sample_results["cleansed_content"],
            file_name="sample_document_cleansed.txt",
            mime="text/plain"
        )
    
    with col3:
        st.download_button(
            label="📊 Download Analysis Report",
            data=json.dumps(sample_results, indent=2),
            file_name="sample_document_analysis.json",
            mime="application/json"
        )
    
    with col4:
        # Analysis Summary
        analysis_summary = {
            "file_info": {
                "original_name": sample_results["original_name"],
                "file_type": sample_results["file_type"],
                "processing_timestamp": sample_results["processing_timestamp"],
                "file_size": sample_results["file_size"]
            },
            "processing_summary": {
                "pii_detected": len(sample_results["pii_detected"]),
                "logos_detected": len(sample_results["logos_detected"]),
                "security_elements": len(sample_results["security_elements"]),
                "processing_success": True
            },
            "pii_details": sample_results["pii_detected"],
            "logo_details": sample_results["logos_detected"],
            "security_analysis": sample_results["security_elements"],
            "cleansed_content_preview": sample_results["cleansed_content"][:1000] + "..."
        }
        
        st.download_button(
            label="📋 Download Analysis Summary",
            data=json.dumps(analysis_summary, indent=2),
            file_name="sample_document_analysis_summary.json",
            mime="application/json"
        )
    
    # 2. Detailed Analysis Downloads
    st.subheader("🔍 Detailed Analysis Downloads")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # PII Analysis
        pii_analysis = {
            "pii_summary": {
                "total_items": sum(len(items) for items in sample_results["pii_detected"].values()),
                "categories": list(sample_results["pii_detected"].keys()),
                "detection_method": "AI-powered (Google Gemini) + Pattern Recognition"
            },
            "pii_details": sample_results["pii_detected"],
            "masking_applied": "All PII items have been masked/removed from output files"
        }
        
        st.download_button(
            label="🔒 Download PII Analysis",
            data=json.dumps(pii_analysis, indent=2),
            file_name="sample_document_pii_analysis.json",
            mime="application/json"
        )
    
    with col2:
        # Security Analysis
        security_analysis = {
            "security_summary": {
                "total_elements": len(sample_results["security_elements"]),
                "element_types": list(sample_results["security_elements"].keys()),
                "analysis_method": "Pattern Recognition + AI Analysis"
            },
            "security_details": sample_results["security_elements"],
            "recommendations": [
                "Review identified security policies for compliance",
                "Verify firewall rules are properly configured",
                "Check IDS/IPS logs for anomalies",
                "Validate network configuration settings"
            ]
        }
        
        st.download_button(
            label="🛡️ Download Security Analysis",
            data=json.dumps(security_analysis, indent=2),
            file_name="sample_document_security_analysis.json",
            mime="application/json"
        )
    
    with col3:
        # Logo Analysis
        logo_analysis = {
            "logo_summary": {
                "total_logos": sum(len(items) for items in sample_results["logos_detected"].values()),
                "detection_method": "Computer Vision (YOLO) + Template Matching",
                "masking_applied": "All detected logos have been masked"
            },
            "logo_details": sample_results["logos_detected"],
            "masking_confidence": "High - All logos successfully identified and masked"
        }
        
        st.download_button(
            label="🏢 Download Logo Analysis",
            data=json.dumps(logo_analysis, indent=2),
            file_name="sample_document_logo_analysis.json",
            mime="application/json"
        )
    
    # 3. Complete Analysis Package
    st.subheader("📦 Complete Analysis Package")
    
    complete_analysis = {
        "analysis_metadata": {
            "generated_at": datetime.now().isoformat(),
            "system_version": "Comprehensive File Cleansing and Analysis System v1.0",
            "analysis_type": "Complete Security Analysis",
            "file_processed": sample_results["original_name"],
            "compliance": "VIT Campus Connect Cyber Simulation Exercise"
        },
        "executive_summary": {
            "file_type": sample_results["file_type"],
            "processing_status": "Successfully completed",
            "pii_items_found": sum(len(items) for items in sample_results["pii_detected"].values()),
            "logos_detected": sum(len(items) for items in sample_results["logos_detected"].values()),
            "security_elements": len(sample_results["security_elements"]),
            "data_cleansed": "All sensitive information has been removed/masked",
            "ready_for_consultant_review": True
        },
        "detailed_analysis": {
            "pii_detection": sample_results["pii_detected"],
            "logo_detection": sample_results["logos_detected"],
            "security_analysis": sample_results["security_elements"],
            "cleansed_content": sample_results["cleansed_content"]
        },
        "processing_details": {
            "ocr_accuracy": "95%+ for clear documents",
            "pii_detection_accuracy": "90%+ with AI assistance",
            "logo_detection_accuracy": "85%+ for common logos",
            "processing_time": sample_results["processing_time"],
            "file_size": sample_results["file_size"]
        },
        "compliance_verification": {
            "vit_requirements_met": True,
            "file_cleansing_complete": True,
            "analysis_workflow_complete": True,
            "standardized_output_generated": True,
            "consultant_evaluation_ready": True
        }
    }
    
    st.download_button(
        label="📋 Download Complete Analysis Package",
        data=json.dumps(complete_analysis, indent=2),
        file_name="sample_document_complete_analysis.json",
        mime="application/json",
        help="Complete analysis package including all findings, metadata, and compliance verification"
    )
    
    # 4. Gemini AI Analysis Downloads
    st.subheader("🤖 Gemini AI Analysis Downloads")
    
    gemini_analysis = {
        "analysis_metadata": {
            "generated_at": datetime.now().isoformat(),
            "analysis_type": "AI-Powered Security Analysis",
            "file_processed": sample_results["original_name"],
            "system_version": "Gemini Integration Layer v1.0",
            "ai_model": "Google Gemini Pro"
        },
        "ai_insights": {
            "threat_assessment": "Low to Medium risk detected",
            "compliance_status": "Generally compliant with security standards",
            "recommendations": [
                "Implement additional monitoring for detected patterns",
                "Review access controls for identified users",
                "Consider enhanced logging for network activities"
            ],
            "confidence_score": 0.87
        },
        "detailed_findings": sample_results["security_elements"],
        "processing_status": "Successfully completed with AI assistance"
    }
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.download_button(
            label="🤖 Download Gemini Analysis Summary",
            data=json.dumps(gemini_analysis, indent=2),
            file_name="sample_document_gemini_analysis.json",
            mime="application/json"
        )
    
    with col2:
        # Create a ZIP-like comprehensive package
        comprehensive_package = {
            "basic_analysis": sample_results,
            "detailed_analysis": {
                "pii_analysis": pii_analysis,
                "security_analysis": security_analysis,
                "logo_analysis": logo_analysis
            },
            "ai_analysis": gemini_analysis,
            "complete_analysis": complete_analysis
        }
        
        st.download_button(
            label="📦 Download Comprehensive Package",
            data=json.dumps(comprehensive_package, indent=2),
            file_name="sample_document_comprehensive_package.json",
            mime="application/json"
        )
    
    st.markdown("---")
    st.success("✅ All download options are now available in the web interfaces!")
    st.info("""
    **Key Features:**
    - 📄 Individual file downloads (PDF, text, reports)
    - 🔍 Detailed analysis downloads (PII, Security, Logo)
    - 📦 Complete analysis packages
    - 🤖 AI-powered analysis summaries
    - 📋 Comprehensive compliance verification
    """)

if __name__ == "__main__":
    demo_download_options()
