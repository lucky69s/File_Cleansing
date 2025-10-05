"""
Audit and Logging System
Comprehensive logging for compliance and traceability
"""

import sqlite3
import json
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import os
import logging

logger = logging.getLogger(__name__)

@dataclass
class AuditEvent:
    """Audit event container"""
    event_type: str
    severity: str
    description: str
    file_hash: Optional[str] = None
    user_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    metadata: Optional[Dict] = None
    timestamp: Optional[str] = None

@dataclass
class ProcessingLog:
    """Processing log container"""
    file_hash: str
    filename: str
    file_size: int
    file_type: str
    processing_time: float
    pii_detected: List[Dict]
    security_findings: List[Dict]
    redaction_count: int
    success: bool
    error_message: Optional[str] = None
    user_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    timestamp: Optional[str] = None

class AuditLogger:
    """Comprehensive audit logging system"""
    
    def __init__(self, db_path: str = 'audit.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize audit database with all required tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create audit_logs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_hash TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    file_size INTEGER,
                    file_type TEXT,
                    processing_time REAL,
                    pii_detected TEXT,
                    security_findings TEXT,
                    redaction_count INTEGER DEFAULT 0,
                    success BOOLEAN DEFAULT TRUE,
                    error_message TEXT,
                    user_id TEXT,
                    ip_address TEXT,
                    user_agent TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create processing_stats table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS processing_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    files_processed INTEGER DEFAULT 0,
                    total_pii_detected INTEGER DEFAULT 0,
                    total_security_findings INTEGER DEFAULT 0,
                    total_redactions INTEGER DEFAULT 0,
                    avg_processing_time REAL DEFAULT 0,
                    success_rate REAL DEFAULT 0,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create security_events table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS security_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    description TEXT,
                    file_hash TEXT,
                    user_id TEXT,
                    ip_address TEXT,
                    user_agent TEXT,
                    metadata TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    resolved BOOLEAN DEFAULT FALSE
                )
            ''')
            
            # Create user_activity table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_activity (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT,
                    activity_type TEXT NOT NULL,
                    description TEXT,
                    ip_address TEXT,
                    user_agent TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create compliance_reports table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS compliance_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    report_type TEXT NOT NULL,
                    start_date TEXT,
                    end_date TEXT,
                    report_data TEXT,
                    generated_by TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("✅ Audit database initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Database initialization failed: {e}")
    
    def log_processing(self, processing_log: ProcessingLog):
        """Log file processing details"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO audit_logs 
                (file_hash, filename, file_size, file_type, processing_time, 
                 pii_detected, security_findings, redaction_count, success, 
                 error_message, user_id, ip_address, user_agent)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                processing_log.file_hash,
                processing_log.filename,
                processing_log.file_size,
                processing_log.file_type,
                processing_log.processing_time,
                json.dumps(processing_log.pii_detected),
                json.dumps(processing_log.security_findings),
                processing_log.redaction_count,
                processing_log.success,
                processing_log.error_message,
                processing_log.user_id,
                processing_log.ip_address,
                processing_log.user_agent
            ))
            
            # Update daily stats
            self._update_daily_stats(cursor, processing_log)
            
            conn.commit()
            conn.close()
            logger.info(f"✅ Processing logged for {processing_log.filename}")
            
        except Exception as e:
            logger.error(f"❌ Processing log failed: {e}")
    
    def log_security_event(self, event: AuditEvent):
        """Log security events"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO security_events 
                (event_type, severity, description, file_hash, user_id, 
                 ip_address, user_agent, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                event.event_type,
                event.severity,
                event.description,
                event.file_hash,
                event.user_id,
                event.ip_address,
                event.user_agent,
                json.dumps(event.metadata) if event.metadata else None
            ))
            
            conn.commit()
            conn.close()
            logger.info(f"✅ Security event logged: {event.event_type}")
            
        except Exception as e:
            logger.error(f"❌ Security event logging failed: {e}")
    
    def log_user_activity(self, user_id: str, activity_type: str, description: str,
                          ip_address: str = None, user_agent: str = None):
        """Log user activity"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO user_activity 
                (user_id, activity_type, description, ip_address, user_agent)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, activity_type, description, ip_address, user_agent))
            
            conn.commit()
            conn.close()
            logger.info(f"✅ User activity logged: {activity_type}")
            
        except Exception as e:
            logger.error(f"❌ User activity logging failed: {e}")
    
    def _update_daily_stats(self, cursor, processing_log: ProcessingLog):
        """Update daily processing statistics"""
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            
            # Check if record exists for today
            cursor.execute('SELECT id FROM processing_stats WHERE date = ?', (today,))
            existing = cursor.fetchone()
            
            if existing:
                # Update existing record
                cursor.execute('''
                    UPDATE processing_stats 
                    SET files_processed = files_processed + 1,
                        total_pii_detected = total_pii_detected + ?,
                        total_security_findings = total_security_findings + ?,
                        total_redactions = total_redactions + ?,
                        avg_processing_time = (avg_processing_time + ?) / 2,
                        success_rate = CASE 
                            WHEN ? THEN (success_rate * files_processed + 1) / (files_processed + 1)
                            ELSE (success_rate * files_processed) / (files_processed + 1)
                        END
                    WHERE date = ?
                ''', (
                    len(processing_log.pii_detected),
                    len(processing_log.security_findings),
                    processing_log.redaction_count,
                    processing_log.processing_time,
                    processing_log.success,
                    today
                ))
            else:
                # Create new record
                cursor.execute('''
                    INSERT INTO processing_stats 
                    (date, files_processed, total_pii_detected, total_security_findings, 
                     total_redactions, avg_processing_time, success_rate)
                    VALUES (?, 1, ?, ?, ?, ?, ?)
                ''', (
                    today,
                    len(processing_log.pii_detected),
                    len(processing_log.security_findings),
                    processing_log.redaction_count,
                    processing_log.processing_time,
                    1.0 if processing_log.success else 0.0
                ))
                
        except Exception as e:
            logger.error(f"❌ Daily stats update failed: {e}")
    
    def get_audit_report(self, file_hash: str = None, days: int = 30) -> List[Dict]:
        """Generate audit report"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if file_hash:
                cursor.execute('SELECT * FROM audit_logs WHERE file_hash = ?', (file_hash,))
            else:
                cursor.execute('''
                    SELECT * FROM audit_logs 
                    WHERE timestamp >= datetime('now', '-{} days')
                    ORDER BY timestamp DESC
                '''.format(days))
            
            results = cursor.fetchall()
            conn.close()
            
            # Convert to list of dictionaries
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in results]
            
        except Exception as e:
            logger.error(f"❌ Audit report generation failed: {e}")
            return []
    
    def get_processing_stats(self, days: int = 30) -> List[Dict]:
        """Get processing statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM processing_stats 
                WHERE timestamp >= datetime('now', '-{} days')
                ORDER BY date DESC
            '''.format(days))
            
            results = cursor.fetchall()
            conn.close()
            
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in results]
            
        except Exception as e:
            logger.error(f"❌ Processing stats retrieval failed: {e}")
            return []
    
    def get_security_events(self, severity: str = None, resolved: bool = None) -> List[Dict]:
        """Get security events"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query = 'SELECT * FROM security_events WHERE 1=1'
            params = []
            
            if severity:
                query += ' AND severity = ?'
                params.append(severity)
            
            if resolved is not None:
                query += ' AND resolved = ?'
                params.append(resolved)
            
            query += ' ORDER BY timestamp DESC'
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            conn.close()
            
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in results]
            
        except Exception as e:
            logger.error(f"❌ Security events retrieval failed: {e}")
            return []
    
    def resolve_security_event(self, event_id: int):
        """Mark security event as resolved"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE security_events 
                SET resolved = TRUE 
                WHERE id = ?
            ''', (event_id,))
            
            conn.commit()
            conn.close()
            logger.info(f"✅ Security event {event_id} resolved")
            
        except Exception as e:
            logger.error(f"❌ Security event resolution failed: {e}")
    
    def get_compliance_report(self, start_date: str = None, end_date: str = None) -> Dict:
        """Generate compliance report"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get processing summary
            if start_date and end_date:
                cursor.execute('''
                    SELECT 
                        COUNT(*) as total_files,
                        SUM(file_size) as total_size,
                        AVG(processing_time) as avg_time,
                        SUM(json_array_length(pii_detected)) as total_pii,
                        SUM(json_array_length(security_findings)) as total_security,
                        SUM(redaction_count) as total_redactions,
                        AVG(CASE WHEN success THEN 1 ELSE 0 END) as success_rate
                    FROM audit_logs 
                    WHERE timestamp BETWEEN ? AND ?
                ''', (start_date, end_date))
            else:
                cursor.execute('''
                    SELECT 
                        COUNT(*) as total_files,
                        SUM(file_size) as total_size,
                        AVG(processing_time) as avg_time,
                        SUM(json_array_length(pii_detected)) as total_pii,
                        SUM(json_array_length(security_findings)) as total_security,
                        SUM(redaction_count) as total_redactions,
                        AVG(CASE WHEN success THEN 1 ELSE 0 END) as success_rate
                    FROM audit_logs
                ''')
            
            summary = cursor.fetchone()
            
            # Get security events
            cursor.execute('''
                SELECT severity, COUNT(*) as count
                FROM security_events
                GROUP BY severity
            ''')
            
            security_events = cursor.fetchall()
            
            # Get file type distribution
            cursor.execute('''
                SELECT file_type, COUNT(*) as count
                FROM audit_logs
                GROUP BY file_type
            ''')
            
            file_types = cursor.fetchall()
            
            conn.close()
            
            return {
                'summary': {
                    'total_files': summary[0] or 0,
                    'total_size': summary[1] or 0,
                    'avg_processing_time': summary[2] or 0,
                    'total_pii': summary[3] or 0,
                    'total_security': summary[4] or 0,
                    'total_redactions': summary[5] or 0,
                    'success_rate': summary[6] or 0
                },
                'security_events': dict(security_events),
                'file_types': dict(file_types),
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Compliance report generation failed: {e}")
            return {}
    
    def cleanup_old_logs(self, days: int = 90):
        """Clean up old audit logs"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM audit_logs 
                WHERE timestamp < datetime('now', '-{} days')
            '''.format(days))
            
            deleted_count = cursor.rowcount
            conn.commit()
            conn.close()
            
            logger.info(f"✅ Cleaned up {deleted_count} old audit logs")
            return deleted_count
            
        except Exception as e:
            logger.error(f"❌ Log cleanup failed: {e}")
            return 0
    
    def export_audit_logs(self, file_path: str = None) -> Optional[str]:
        """Export audit logs to JSON"""
        try:
            if not file_path:
                file_path = f"audit_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM audit_logs ORDER BY timestamp DESC')
            logs = cursor.fetchall()
            
            # Convert to JSON format
            export_data = {
                'export_timestamp': datetime.now().isoformat(),
                'total_logs': len(logs),
                'logs': []
            }
            
            columns = [description[0] for description in cursor.description]
            
            for log in logs:
                log_dict = dict(zip(columns, log))
                # Parse JSON fields
                if log_dict.get('pii_detected'):
                    log_dict['pii_detected'] = json.loads(log_dict['pii_detected'])
                if log_dict.get('security_findings'):
                    log_dict['security_findings'] = json.loads(log_dict['security_findings'])
                
                export_data['logs'].append(log_dict)
            
            with open(file_path, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            conn.close()
            logger.info(f"✅ Audit logs exported to {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"❌ Audit log export failed: {e}")
            return None
    
    def get_file_hash(self, file_path: str) -> str:
        """Generate SHA256 hash of file"""
        try:
            with open(file_path, 'rb') as f:
                return hashlib.sha256(f.read()).hexdigest()
        except Exception as e:
            logger.error(f"❌ File hash generation failed: {e}")
            return ""

class ComplianceReporter:
    """Generate compliance reports"""
    
    def __init__(self, audit_logger: AuditLogger):
        self.audit_logger = audit_logger
    
    def generate_gdpr_report(self, start_date: str = None, end_date: str = None) -> Dict:
        """Generate GDPR compliance report"""
        compliance_data = self.audit_logger.get_compliance_report(start_date, end_date)
        
        return {
            'report_type': 'GDPR Compliance',
            'period': f"{start_date} to {end_date}" if start_date and end_date else "All time",
            'data_processing_summary': compliance_data.get('summary', {}),
            'privacy_protection_metrics': {
                'total_pii_detected': compliance_data.get('summary', {}).get('total_pii', 0),
                'total_redactions': compliance_data.get('summary', {}).get('total_redactions', 0),
                'success_rate': compliance_data.get('summary', {}).get('success_rate', 0)
            },
            'security_incidents': compliance_data.get('security_events', {}),
            'generated_at': datetime.now().isoformat()
        }
    
    def generate_sox_report(self, start_date: str = None, end_date: str = None) -> Dict:
        """Generate SOX compliance report"""
        compliance_data = self.audit_logger.get_compliance_report(start_date, end_date)
        
        return {
            'report_type': 'SOX Compliance',
            'period': f"{start_date} to {end_date}" if start_date and end_date else "All time",
            'data_integrity_summary': compliance_data.get('summary', {}),
            'audit_trail_completeness': {
                'total_files_processed': compliance_data.get('summary', {}).get('total_files', 0),
                'processing_success_rate': compliance_data.get('summary', {}).get('success_rate', 0),
                'average_processing_time': compliance_data.get('summary', {}).get('avg_processing_time', 0)
            },
            'security_controls': compliance_data.get('security_events', {}),
            'generated_at': datetime.now().isoformat()
        }

# Convenience functions
def create_audit_logger(db_path: str = 'audit.db') -> AuditLogger:
    """Create audit logger instance"""
    return AuditLogger(db_path)

def log_file_processing(file_path: str, processing_result: Dict, 
                       user_id: str = None, ip_address: str = None, 
                       user_agent: str = None) -> ProcessingLog:
    """Log file processing result"""
    audit_logger = create_audit_logger()
    
    processing_log = ProcessingLog(
        file_hash=audit_logger.get_file_hash(file_path),
        filename=os.path.basename(file_path),
        file_size=os.path.getsize(file_path),
        file_type=os.path.splitext(file_path)[1].lower(),
        processing_time=processing_result.get('processing_time', 0),
        pii_detected=processing_result.get('pii_detections', []),
        security_findings=processing_result.get('security_findings', []),
        redaction_count=processing_result.get('redaction_count', 0),
        success=processing_result.get('success', True),
        error_message=processing_result.get('error_message'),
        user_id=user_id,
        ip_address=ip_address,
        user_agent=user_agent,
        timestamp=datetime.now().isoformat()
    )
    
    audit_logger.log_processing(processing_log)
    return processing_log
