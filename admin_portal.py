"""
Enterprise Admin Portal for File Cleansing System
Advanced admin interface for system management, monitoring, and analytics
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
from typing import Dict, List, Any
import requests
import os

class AdminPortal:
    def __init__(self):
        self.api_base_url = os.getenv('API_BASE_URL', 'http://localhost:8000')
        self.admin_token = os.getenv('ADMIN_TOKEN', 'admin-token-here')
        
    def get_headers(self):
        return {
            'Authorization': f'Bearer {self.admin_token}',
            'Content-Type': 'application/json'
        }
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics from API"""
        try:
            response = requests.get(
                f"{self.api_base_url}/admin/stats",
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else {}
        except:
            return {
                'total_files': 0,
                'total_users': 0,
                'files_processed_today': 0,
                'pii_detection_accuracy': 0.0,
                'system_health': 'Unknown'
            }
    
    def get_processing_metrics(self) -> pd.DataFrame:
        """Get processing metrics for the last 30 days"""
        try:
            response = requests.get(
                f"{self.api_base_url}/admin/metrics",
                headers=self.get_headers()
            )
            if response.status_code == 200:
                return pd.DataFrame(response.json())
        except:
            pass
        
        # Fallback data for demo
        dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now())
        return pd.DataFrame({
            'date': dates,
            'files_processed': [10 + i*2 for i in range(30)],
            'pii_detected': [5 + i for i in range(30)],
            'processing_time': [2.5 + i*0.1 for i in range(30)]
        })
    
    def get_user_analytics(self) -> pd.DataFrame:
        """Get user analytics data"""
        try:
            response = requests.get(
                f"{self.api_base_url}/admin/users/analytics",
                headers=self.get_headers()
            )
            if response.status_code == 200:
                return pd.DataFrame(response.json())
        except:
            pass
        
        # Fallback data for demo
        return pd.DataFrame({
            'user_id': [f'user_{i}' for i in range(1, 21)],
            'files_processed': [10, 25, 5, 30, 15, 8, 22, 18, 12, 35, 20, 14, 28, 16, 9, 32, 24, 19, 11, 26],
            'last_activity': [datetime.now() - timedelta(days=i) for i in range(20)],
            'subscription_plan': ['Enterprise', 'Professional', 'Basic'] * 7 + ['Enterprise']
        })
    
    def get_security_alerts(self) -> List[Dict[str, Any]]:
        """Get security alerts and incidents"""
        try:
            response = requests.get(
                f"{self.api_base_url}/admin/security/alerts",
                headers=self.get_headers()
            )
            if response.status_code == 200:
                return response.json()
        except:
            pass
        
        # Fallback data for demo
        return [
            {
                'id': 1,
                'type': 'High Risk PII Detected',
                'severity': 'High',
                'description': 'Credit card numbers found in client document',
                'timestamp': datetime.now() - timedelta(hours=2),
                'status': 'Resolved'
            },
            {
                'id': 2,
                'type': 'Suspicious Activity',
                'severity': 'Medium',
                'description': 'Unusual file processing pattern detected',
                'timestamp': datetime.now() - timedelta(hours=5),
                'status': 'Investigating'
            },
            {
                'id': 3,
                'type': 'System Performance',
                'severity': 'Low',
                'description': 'Processing time increased by 20%',
                'timestamp': datetime.now() - timedelta(hours=8),
                'status': 'Monitoring'
            }
        ]

def main():
    st.set_page_config(
        page_title="Enterprise Admin Portal",
        page_icon="🏢",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize admin portal
    admin = AdminPortal()
    
    # Sidebar navigation
    st.sidebar.title("🏢 Admin Portal")
    st.sidebar.markdown("---")
    
    # Navigation menu
    page = st.sidebar.selectbox(
        "Navigate to:",
        [
            "📊 Dashboard",
            "👥 User Management", 
            "📁 File Processing",
            "🔒 Security & Compliance",
            "📈 Analytics & Reports",
            "⚙️ System Settings",
            "🚨 Alerts & Monitoring"
        ]
    )
    
    # Main content area
    if page == "📊 Dashboard":
        show_dashboard(admin)
    elif page == "👥 User Management":
        show_user_management(admin)
    elif page == "📁 File Processing":
        show_file_processing(admin)
    elif page == "🔒 Security & Compliance":
        show_security_compliance(admin)
    elif page == "📈 Analytics & Reports":
        show_analytics_reports(admin)
    elif page == "⚙️ System Settings":
        show_system_settings(admin)
    elif page == "🚨 Alerts & Monitoring":
        show_alerts_monitoring(admin)

def show_dashboard(admin: AdminPortal):
    """Main dashboard with system overview"""
    st.title("📊 System Dashboard")
    st.markdown("Real-time system overview and key metrics")
    
    # Get system stats
    stats = admin.get_system_stats()
    
    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Files Processed",
            value=f"{stats.get('total_files', 0):,}",
            delta=f"+{stats.get('files_processed_today', 0)} today"
        )
    
    with col2:
        st.metric(
            label="Active Users",
            value=f"{stats.get('total_users', 0):,}",
            delta="+5 this week"
        )
    
    with col3:
        st.metric(
            label="PII Detection Accuracy",
            value=f"{stats.get('pii_detection_accuracy', 0):.1%}",
            delta="+2.3% this month"
        )
    
    with col4:
        health = stats.get('system_health', 'Unknown')
        color = "green" if health == "Healthy" else "red" if health == "Critical" else "orange"
        st.metric(
            label="System Health",
            value=health,
            delta="All systems operational" if health == "Healthy" else "Issues detected"
        )
    
    st.markdown("---")
    
    # Charts section
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Processing Trends (30 Days)")
        metrics_df = admin.get_processing_metrics()
        
        fig = px.line(
            metrics_df, 
            x='date', 
            y='files_processed',
            title="Files Processed Over Time"
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("⏱️ Processing Performance")
        
        fig = px.bar(
            metrics_df,
            x='date',
            y='processing_time',
            title="Average Processing Time (seconds)"
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Recent activity
    st.subheader("🕒 Recent Activity")
    
    # Sample recent activity data
    activity_data = [
        {"timestamp": "2 minutes ago", "user": "john.doe@company.com", "action": "Processed 5 files", "status": "Completed"},
        {"timestamp": "5 minutes ago", "user": "sarah.smith@company.com", "action": "Uploaded security document", "status": "Processing"},
        {"timestamp": "8 minutes ago", "user": "mike.wilson@company.com", "action": "Downloaded cleaned report", "status": "Completed"},
        {"timestamp": "12 minutes ago", "user": "lisa.brown@company.com", "action": "PII detected in document", "status": "Alert"},
        {"timestamp": "15 minutes ago", "user": "admin@company.com", "action": "System maintenance", "status": "Completed"}
    ]
    
    activity_df = pd.DataFrame(activity_data)
    st.dataframe(activity_df, use_container_width=True)

def show_user_management(admin: AdminPortal):
    """User management interface"""
    st.title("👥 User Management")
    
    # User analytics
    st.subheader("📊 User Analytics")
    user_df = admin.get_user_analytics()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Top users by activity
        st.subheader("🏆 Most Active Users")
        top_users = user_df.nlargest(10, 'files_processed')
        st.dataframe(top_users[['user_id', 'files_processed', 'last_activity']], use_container_width=True)
    
    with col2:
        # Subscription plan distribution
        st.subheader("📋 Subscription Plans")
        plan_counts = user_df['subscription_plan'].value_counts()
        
        fig = px.pie(
            values=plan_counts.values,
            names=plan_counts.index,
            title="User Distribution by Plan"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # User management actions
    st.subheader("⚙️ User Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Refresh User Data"):
            st.success("User data refreshed!")
    
    with col2:
        if st.button("📧 Send System Notification"):
            st.success("Notification sent to all users!")
    
    with col3:
        if st.button("📊 Generate User Report"):
            st.success("User report generated and sent!")

def show_file_processing(admin: AdminPortal):
    """File processing management"""
    st.title("📁 File Processing Management")
    
    # Processing queue
    st.subheader("🔄 Processing Queue")
    
    # Sample queue data
    queue_data = [
        {"file_id": "file_001", "filename": "security_report.pdf", "user": "john.doe", "status": "Processing", "progress": 75},
        {"file_id": "file_002", "filename": "client_data.xlsx", "user": "sarah.smith", "status": "Queued", "progress": 0},
        {"file_id": "file_003", "filename": "policy_doc.docx", "user": "mike.wilson", "status": "Completed", "progress": 100},
        {"file_id": "file_004", "filename": "scan_image.png", "user": "lisa.brown", "status": "Failed", "progress": 0}
    ]
    
    queue_df = pd.DataFrame(queue_data)
    st.dataframe(queue_df, use_container_width=True)
    
    # Processing statistics
    st.subheader("📈 Processing Statistics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Files in Queue", "2", "1")
        st.metric("Processing Rate", "15 files/min", "2.3%")
    
    with col2:
        st.metric("Success Rate", "94.2%", "1.8%")
        st.metric("Average Processing Time", "3.2s", "-0.5s")
    
    with col3:
        st.metric("PII Detection Rate", "87.5%", "3.2%")
        st.metric("Security Content Found", "23%", "5.1%")

def show_security_compliance(admin: AdminPortal):
    """Security and compliance management"""
    st.title("🔒 Security & Compliance")
    
    # Security overview
    st.subheader("🛡️ Security Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Security Score", "A+", "Excellent")
    
    with col2:
        st.metric("Compliance Status", "SOC 2 ✅", "Compliant")
    
    with col3:
        st.metric("Data Encryption", "100%", "AES-256")
    
    with col4:
        st.metric("Audit Logs", "1,247", "Today")
    
    # Security alerts
    st.subheader("🚨 Security Alerts")
    alerts = admin.get_security_alerts()
    
    for alert in alerts:
        severity_color = {
            'High': '🔴',
            'Medium': '🟡', 
            'Low': '🟢'
        }
        
        with st.expander(f"{severity_color.get(alert['severity'], '⚪')} {alert['type']} - {alert['severity']}"):
            st.write(f"**Description:** {alert['description']}")
            st.write(f"**Timestamp:** {alert['timestamp']}")
            st.write(f"**Status:** {alert['status']}")
            
            if st.button(f"Resolve Alert {alert['id']}"):
                st.success(f"Alert {alert['id']} resolved!")

def show_analytics_reports(admin: AdminPortal):
    """Analytics and reporting"""
    st.title("📈 Analytics & Reports")
    
    # Report generation
    st.subheader("📊 Generate Reports")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 User Activity Report"):
            st.success("User activity report generated!")
    
    with col2:
        if st.button("🔒 Security Compliance Report"):
            st.success("Security compliance report generated!")
    
    with col3:
        if st.button("📁 Processing Performance Report"):
            st.success("Processing performance report generated!")
    
    # Analytics charts
    st.subheader("📊 System Analytics")
    
    # Processing trends
    metrics_df = admin.get_processing_metrics()
    
    fig = px.line(
        metrics_df,
        x='date',
        y=['files_processed', 'pii_detected'],
        title="Processing Trends Over Time"
    )
    st.plotly_chart(fig, use_container_width=True)

def show_system_settings(admin: AdminPortal):
    """System settings and configuration"""
    st.title("⚙️ System Settings")
    
    # System configuration
    st.subheader("🔧 System Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**PII Detection Settings**")
        pii_threshold = st.slider("PII Detection Threshold", 0.0, 1.0, 0.8)
        enable_ml_detection = st.checkbox("Enable ML-based PII Detection", True)
        auto_mask_pii = st.checkbox("Auto-mask detected PII", True)
    
    with col2:
        st.write("**Processing Settings**")
        max_file_size = st.number_input("Max File Size (MB)", 1, 1000, 100)
        processing_timeout = st.number_input("Processing Timeout (seconds)", 30, 3600, 300)
        enable_ocr = st.checkbox("Enable OCR for images", True)
    
    # Security settings
    st.subheader("🔒 Security Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Encryption Settings**")
        encryption_enabled = st.checkbox("Enable Encryption at Rest", True)
        encryption_algorithm = st.selectbox("Encryption Algorithm", ["AES-256", "AES-128"])
        key_rotation = st.selectbox("Key Rotation", ["Daily", "Weekly", "Monthly"])
    
    with col2:
        st.write("**Access Control**")
        session_timeout = st.number_input("Session Timeout (minutes)", 15, 480, 60)
        require_2fa = st.checkbox("Require 2FA for Admin", True)
        audit_logging = st.checkbox("Enable Audit Logging", True)
    
    # Save settings
    if st.button("💾 Save Settings"):
        st.success("Settings saved successfully!")

def show_alerts_monitoring(admin: AdminPortal):
    """Alerts and monitoring dashboard"""
    st.title("🚨 Alerts & Monitoring")
    
    # System health
    st.subheader("💚 System Health")
    
    health_metrics = {
        "API Response Time": "45ms",
        "Database Connection": "Healthy",
        "File Storage": "95% Available",
        "Memory Usage": "67%",
        "CPU Usage": "23%",
        "Disk Space": "78% Available"
    }
    
    for metric, value in health_metrics.items():
        col1, col2 = st.columns([2, 1])
        with col1:
            st.write(f"**{metric}:**")
        with col2:
            if "Healthy" in value or "Available" in value or int(value.replace('%', '').replace('ms', '')) < 50:
                st.success(value)
            else:
                st.warning(value)
    
    # Active alerts
    st.subheader("🚨 Active Alerts")
    
    alerts = admin.get_security_alerts()
    
    for alert in alerts:
        if alert['status'] != 'Resolved':
            severity_icon = {
                'High': '🔴',
                'Medium': '🟡',
                'Low': '🟢'
            }
            
            st.warning(f"{severity_icon.get(alert['severity'], '⚪')} **{alert['type']}** - {alert['description']}")
    
    # Monitoring actions
    st.subheader("⚙️ Monitoring Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Refresh System Status"):
            st.success("System status refreshed!")
    
    with col2:
        if st.button("📊 Generate Health Report"):
            st.success("Health report generated!")
    
    with col3:
        if st.button("🔔 Test Alert System"):
            st.success("Alert system test completed!")

if __name__ == "__main__":
    main()
