#!/usr/bin/env python3
"""
Enhanced Audit Logger - Comprehensive logging and audit trail system
"""

import sqlite3
import json
import hashlib
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union
import os
from dataclasses import dataclass, asdict
from pathlib import Path
import threading
from contextlib import contextmanager

logger = logging.getLogger(__name__)


@dataclass
class ProcessingEvent:
    """Data class for processing events"""
    file_hash: str
    filename: str
    file_size: int
    file_type: str
    processing_time: float
    pii_detected: List[Dict[str, Any]]
    logos_detected: List[Dict[str, Any]]
    security_findings: List[Dict[str, Any]]
    redaction_regions: List[Dict[str, Any]]
    verification_results: Dict[str, Any]
    timestamp: datetime
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    session_id: Optional[str] = None
    processing_status: str = "completed"
    error_message: Optional[str] = None


@dataclass
class SecurityEvent:
    """Data class for security events"""
    event_type: str
    severity: str
    description: str
    file_hash: Optional[str] = None
    timestamp: datetime = None
    resolved: bool = False
    resolution_notes: Optional[str] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


@dataclass
class ProcessingStats:
    """Data class for processing statistics"""
    date: str
    files_processed: int = 0
    total_pii_detected: int = 0
    total_logos_detected: int = 0
    total_security_findings: int = 0
    avg_processing_time: float = 0.0
    total_file_size: int = 0
    verification_accuracy: float = 0.0
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class AuditLogger:
    """Enhanced audit logger with comprehensive tracking"""
    
    def __init__(self, 
                 db_path: str = 'audit.db',
                 enable_encryption: bool = False,
                 retention_days: int = 365):
        """
        Initialize audit logger
        
        Args:
            db_path: Path to SQLite database
            enable_encryption: Enable database encryption
            retention_days: Days to retain audit logs
        """
        self.db_path = db_path
        self.enable_encryption = enable_encryption
        self.retention_days = retention_days
        self._lock = threading.Lock()
        
        self.init_database()
        self._cleanup_old_logs()
    
    def init_database(self):
        """Initialize audit database with enhanced schema"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # Create processing_events table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS processing_events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        file_hash TEXT NOT NULL,
                        filename TEXT NOT NULL,
                        file_size INTEGER,
                        file_type TEXT,
                        processing_time REAL,
                        pii_detected TEXT,
                        logos_detected TEXT,
                        security_findings TEXT,
                        redaction_regions TEXT,
                        verification_results TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        user_agent TEXT,
                        ip_address TEXT,
                        session_id TEXT,
                        processing_status TEXT DEFAULT 'completed',
                        error_message TEXT,
                        INDEX idx_file_hash (file_hash),
                        INDEX idx_timestamp (timestamp),
                        INDEX idx_file_type (file_type)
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
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        resolved BOOLEAN DEFAULT FALSE,
                        resolution_notes TEXT,
                        INDEX idx_event_type (event_type),
                        INDEX idx_severity (severity),
                        INDEX idx_timestamp (timestamp)
                    )
                ''')
                
                # Create processing_stats table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS processing_stats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        date TEXT NOT NULL UNIQUE,
                        files_processed INTEGER DEFAULT 0,
                        total_pii_detected INTEGER DEFAULT 0,
                        total_logos_detected INTEGER DEFAULT 0,
                        total_security_findings INTEGER DEFAULT 0,
                        avg_processing_time REAL DEFAULT 0.0,
                        total_file_size INTEGER DEFAULT 0,
                        verification_accuracy REAL DEFAULT 0.0,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_date (date)
                    )
                ''')
                
                # Create verification_logs table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS verification_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        file_hash TEXT NOT NULL,
                        detection_type TEXT NOT NULL,
                        original_confidence REAL,
                        verification_confidence REAL,
                        verification_result BOOLEAN,
                        verification_method TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_file_hash (file_hash),
                        INDEX idx_detection_type (detection_type)
                    )
                ''')
                
                # Create performance_metrics table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS performance_metrics (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        operation_type TEXT NOT NULL,
                        duration REAL,
                        file_size INTEGER,
                        success BOOLEAN,
                        error_message TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_operation_type (operation_type),
                        INDEX idx_timestamp (timestamp)
                    )
                ''')
                
                conn.commit()
                logger.info("Audit database initialized successfully")
                
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
    
    @contextmanager
    def _get_connection(self):
        """Get database connection with proper error handling"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Database connection error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def log_processing_event(self, event: ProcessingEvent):
        """Log comprehensive processing event"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO processing_events 
                    (file_hash, filename, file_size, file_type, processing_time,
                     pii_detected, logos_detected, security_findings, redaction_regions,
                     verification_results, timestamp, user_agent, ip_address, session_id,
                     processing_status, error_message)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    event.file_hash,
                    event.filename,
                    event.file_size,
                    event.file_type,
                    event.processing_time,
                    json.dumps(event.pii_detected),
                    json.dumps(event.logos_detected),
                    json.dumps(event.security_findings),
                    json.dumps(event.redaction_regions),
                    json.dumps(event.verification_results),
                    event.timestamp.isoformat(),
                    event.user_agent,
                    event.ip_address,
                    event.session_id,
                    event.processing_status,
                    event.error_message
                ))
                
                # Update daily stats
                self._update_daily_stats(cursor, event)
                
                conn.commit()
                logger.info(f"Processing event logged for {event.filename}")
                
        except Exception as e:
            logger.error(f"Failed to log processing event: {e}")
    
    def log_security_event(self, event: SecurityEvent):
        """Log security event"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO security_events 
                    (event_type, severity, description, file_hash, timestamp, resolved, resolution_notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    event.event_type,
                    event.severity,
                    event.description,
                    event.file_hash,
                    event.timestamp.isoformat(),
                    event.resolved,
                    event.resolution_notes
                ))
                
                conn.commit()
                logger.info(f"Security event logged: {event.event_type}")
                
        except Exception as e:
            logger.error(f"Failed to log security event: {e}")
    
    def log_verification_result(self, file_hash: str, detection_type: str,
                               original_confidence: float, verification_confidence: float,
                               verification_result: bool, verification_method: str):
        """Log verification result"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO verification_logs 
                    (file_hash, detection_type, original_confidence, verification_confidence,
                     verification_result, verification_method, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    file_hash,
                    detection_type,
                    original_confidence,
                    verification_confidence,
                    verification_result,
                    verification_method,
                    datetime.now().isoformat()
                ))
                
                conn.commit()
                
        except Exception as e:
            logger.error(f"Failed to log verification result: {e}")
    
    def log_performance_metric(self, operation_type: str, duration: float,
                              file_size: int = 0, success: bool = True,
                              error_message: str = None):
        """Log performance metric"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO performance_metrics 
                    (operation_type, duration, file_size, success, error_message, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    operation_type,
                    duration,
                    file_size,
                    success,
                    error_message,
                    datetime.now().isoformat()
                ))
                
                conn.commit()
                
        except Exception as e:
            logger.error(f"Failed to log performance metric: {e}")
    
    def _update_daily_stats(self, cursor, event: ProcessingEvent):
        """Update daily processing statistics"""
        try:
            today = event.timestamp.strftime('%Y-%m-%d')
            
            # Check if record exists for today
            cursor.execute('SELECT id FROM processing_stats WHERE date = ?', (today,))
            existing = cursor.fetchone()
            
            if existing:
                # Update existing record
                cursor.execute('''
                    UPDATE processing_stats 
                    SET files_processed = files_processed + 1,
                        total_pii_detected = total_pii_detected + ?,
                        total_logos_detected = total_logos_detected + ?,
                        total_security_findings = total_security_findings + ?,
                        total_file_size = total_file_size + ?,
                        avg_processing_time = (avg_processing_time + ?) / 2
                    WHERE date = ?
                ''', (
                    len(event.pii_detected),
                    len(event.logos_detected),
                    len(event.security_findings),
                    event.file_size,
                    event.processing_time,
                    today
                ))
            else:
                # Create new record
                cursor.execute('''
                    INSERT INTO processing_stats 
                    (date, files_processed, total_pii_detected, total_logos_detected,
                     total_security_findings, avg_processing_time, total_file_size)
                    VALUES (?, 1, ?, ?, ?, ?, ?)
                ''', (
                    today,
                    len(event.pii_detected),
                    len(event.logos_detected),
                    len(event.security_findings),
                    event.processing_time,
                    event.file_size
                ))
                
        except Exception as e:
            logger.error(f"Daily stats update failed: {e}")
    
    def get_audit_report(self, 
                        file_hash: str = None,
                        start_date: str = None,
                        end_date: str = None,
                        file_type: str = None,
                        limit: int = 1000) -> List[Dict[str, Any]]:
        """Generate comprehensive audit report"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                query = 'SELECT * FROM processing_events WHERE 1=1'
                params = []
                
                if file_hash:
                    query += ' AND file_hash = ?'
                    params.append(file_hash)
                
                if start_date:
                    query += ' AND timestamp >= ?'
                    params.append(start_date)
                
                if end_date:
                    query += ' AND timestamp <= ?'
                    params.append(end_date)
                
                if file_type:
                    query += ' AND file_type = ?'
                    params.append(file_type)
                
                query += ' ORDER BY timestamp DESC LIMIT ?'
                params.append(limit)
                
                cursor.execute(query, params)
                results = cursor.fetchall()
                
                # Convert to list of dictionaries
                audit_data = []
                for row in results:
                    audit_data.append({
                        'id': row['id'],
                        'file_hash': row['file_hash'],
                        'filename': row['filename'],
                        'file_size': row['file_size'],
                        'file_type': row['file_type'],
                        'processing_time': row['processing_time'],
                        'pii_detected': json.loads(row['pii_detected']) if row['pii_detected'] else [],
                        'logos_detected': json.loads(row['logos_detected']) if row['logos_detected'] else [],
                        'security_findings': json.loads(row['security_findings']) if row['security_findings'] else [],
                        'redaction_regions': json.loads(row['redaction_regions']) if row['redaction_regions'] else [],
                        'verification_results': json.loads(row['verification_results']) if row['verification_results'] else {},
                        'timestamp': row['timestamp'],
                        'user_agent': row['user_agent'],
                        'ip_address': row['ip_address'],
                        'session_id': row['session_id'],
                        'processing_status': row['processing_status'],
                        'error_message': row['error_message']
                    })
                
                return audit_data
                
        except Exception as e:
            logger.error(f"Audit report generation failed: {e}")
            return []
    
    def get_processing_stats(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get processing statistics"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM processing_stats 
                    WHERE timestamp >= datetime('now', '-{} days')
                    ORDER BY date DESC
                '''.format(days))
                
                results = cursor.fetchall()
                
                stats_data = []
                for row in results:
                    stats_data.append({
                        'date': row['date'],
                        'files_processed': row['files_processed'],
                        'total_pii_detected': row['total_pii_detected'],
                        'total_logos_detected': row['total_logos_detected'],
                        'total_security_findings': row['total_security_findings'],
                        'avg_processing_time': row['avg_processing_time'],
                        'total_file_size': row['total_file_size'],
                        'verification_accuracy': row['verification_accuracy']
                    })
                
                return stats_data
                
        except Exception as e:
            logger.error(f"Processing stats retrieval failed: {e}")
            return []
    
    def get_security_events(self, 
                           severity: str = None,
                           resolved: bool = None,
                           days: int = 30) -> List[Dict[str, Any]]:
        """Get security events"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                query = '''
                    SELECT * FROM security_events 
                    WHERE timestamp >= datetime('now', '-{} days')
                '''.format(days)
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
                
                events_data = []
                for row in results:
                    events_data.append({
                        'id': row['id'],
                        'event_type': row['event_type'],
                        'severity': row['severity'],
                        'description': row['description'],
                        'file_hash': row['file_hash'],
                        'timestamp': row['timestamp'],
                        'resolved': row['resolved'],
                        'resolution_notes': row['resolution_notes']
                    })
                
                return events_data
                
        except Exception as e:
            logger.error(f"Security events retrieval failed: {e}")
            return []
    
    def get_verification_accuracy(self, days: int = 30) -> Dict[str, Any]:
        """Get verification accuracy metrics"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT 
                        detection_type,
                        COUNT(*) as total_verifications,
                        AVG(verification_confidence) as avg_confidence,
                        SUM(CASE WHEN verification_result = 1 THEN 1 ELSE 0 END) as successful_verifications
                    FROM verification_logs 
                    WHERE timestamp >= datetime('now', '-{} days')
                    GROUP BY detection_type
                '''.format(days))
                
                results = cursor.fetchall()
                
                accuracy_data = {}
                for row in results:
                    accuracy_data[row['detection_type']] = {
                        'total_verifications': row['total_verifications'],
                        'avg_confidence': row['avg_confidence'],
                        'successful_verifications': row['successful_verifications'],
                        'accuracy_rate': row['successful_verifications'] / row['total_verifications'] if row['total_verifications'] > 0 else 0
                    }
                
                return accuracy_data
                
        except Exception as e:
            logger.error(f"Verification accuracy retrieval failed: {e}")
            return {}
    
    def get_performance_metrics(self, 
                               operation_type: str = None,
                               days: int = 30) -> List[Dict[str, Any]]:
        """Get performance metrics"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                query = '''
                    SELECT * FROM performance_metrics 
                    WHERE timestamp >= datetime('now', '-{} days')
                '''.format(days)
                params = []
                
                if operation_type:
                    query += ' AND operation_type = ?'
                    params.append(operation_type)
                
                query += ' ORDER BY timestamp DESC'
                
                cursor.execute(query, params)
                results = cursor.fetchall()
                
                metrics_data = []
                for row in results:
                    metrics_data.append({
                        'id': row['id'],
                        'operation_type': row['operation_type'],
                        'duration': row['duration'],
                        'file_size': row['file_size'],
                        'success': row['success'],
                        'error_message': row['error_message'],
                        'timestamp': row['timestamp']
                    })
                
                return metrics_data
                
        except Exception as e:
            logger.error(f"Performance metrics retrieval failed: {e}")
            return []
    
    def resolve_security_event(self, event_id: int, resolution_notes: str = None):
        """Mark security event as resolved"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    UPDATE security_events 
                    SET resolved = TRUE, resolution_notes = ?
                    WHERE id = ?
                ''', (resolution_notes, event_id))
                
                conn.commit()
                logger.info(f"Security event {event_id} resolved")
                
        except Exception as e:
            logger.error(f"Security event resolution failed: {e}")
    
    def _cleanup_old_logs(self):
        """Clean up old audit logs based on retention policy"""
        try:
            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
            
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # Clean up old processing events
                cursor.execute('''
                    DELETE FROM processing_events 
                    WHERE timestamp < ?
                ''', (cutoff_date.isoformat(),))
                
                deleted_events = cursor.rowcount
                
                # Clean up old performance metrics
                cursor.execute('''
                    DELETE FROM performance_metrics 
                    WHERE timestamp < ?
                ''', (cutoff_date.isoformat(),))
                
                deleted_metrics = cursor.rowcount
                
                conn.commit()
                
                if deleted_events > 0 or deleted_metrics > 0:
                    logger.info(f"Cleaned up {deleted_events} old events and {deleted_metrics} old metrics")
                
        except Exception as e:
            logger.error(f"Log cleanup failed: {e}")
    
    def export_audit_data(self, 
                         output_path: str = None,
                         format: str = 'json',
                         start_date: str = None,
                         end_date: str = None) -> str:
        """Export audit data to file"""
        try:
            if not output_path:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                output_path = f"audit_export_{timestamp}.{format}"
            
            # Get audit data
            audit_data = self.get_audit_report(start_date=start_date, end_date=end_date)
            stats_data = self.get_processing_stats()
            security_data = self.get_security_events()
            verification_data = self.get_verification_accuracy()
            performance_data = self.get_performance_metrics()
            
            export_data = {
                'export_timestamp': datetime.now().isoformat(),
                'export_period': {
                    'start_date': start_date,
                    'end_date': end_date
                },
                'summary': {
                    'total_events': len(audit_data),
                    'total_stats_records': len(stats_data),
                    'total_security_events': len(security_data),
                    'verification_types': len(verification_data),
                    'performance_records': len(performance_data)
                },
                'processing_events': audit_data,
                'processing_stats': stats_data,
                'security_events': security_data,
                'verification_accuracy': verification_data,
                'performance_metrics': performance_data
            }
            
            if format.lower() == 'json':
                with open(output_path, 'w') as f:
                    json.dump(export_data, f, indent=2)
            else:
                logger.error(f"Unsupported export format: {format}")
                return None
            
            logger.info(f"Audit data exported to: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Audit data export failed: {e}")
            return None
    
    def generate_compliance_report(self, 
                                  start_date: str = None,
                                  end_date: str = None) -> Dict[str, Any]:
        """Generate comprehensive compliance report"""
        try:
            # Get data for the period
            audit_data = self.get_audit_report(start_date=start_date, end_date=end_date)
            stats_data = self.get_processing_stats()
            security_data = self.get_security_events()
            verification_data = self.get_verification_accuracy()
            
            # Calculate compliance metrics
            total_files = len(audit_data)
            successful_files = sum(1 for event in audit_data if event['processing_status'] == 'completed')
            success_rate = (successful_files / total_files * 100) if total_files > 0 else 0
            
            total_pii = sum(len(event['pii_detected']) for event in audit_data)
            total_logos = sum(len(event['logos_detected']) for event in audit_data)
            total_security = sum(len(event['security_findings']) for event in audit_data)
            
            unresolved_security = sum(1 for event in security_data if not event['resolved'])
            
            compliance_report = {
                'report_period': {
                    'start_date': start_date,
                    'end_date': end_date,
                    'generated_at': datetime.now().isoformat()
                },
                'processing_summary': {
                    'total_files_processed': total_files,
                    'successful_processing': successful_files,
                    'processing_success_rate': success_rate,
                    'total_pii_detected': total_pii,
                    'total_logos_detected': total_logos,
                    'total_security_findings': total_security
                },
                'security_compliance': {
                    'total_security_events': len(security_data),
                    'unresolved_security_events': unresolved_security,
                    'security_resolution_rate': ((len(security_data) - unresolved_security) / len(security_data) * 100) if security_data else 100
                },
                'verification_accuracy': verification_data,
                'file_type_breakdown': self._get_file_type_breakdown(audit_data),
                'recommendations': self._generate_recommendations(audit_data, security_data, verification_data)
            }
            
            return compliance_report
            
        except Exception as e:
            logger.error(f"Compliance report generation failed: {e}")
            return {}
    
    def _get_file_type_breakdown(self, audit_data: List[Dict[str, Any]]) -> Dict[str, int]:
        """Get breakdown of processed files by type"""
        breakdown = {}
        for event in audit_data:
            file_type = event['file_type']
            breakdown[file_type] = breakdown.get(file_type, 0) + 1
        return breakdown
    
    def _generate_recommendations(self, 
                                audit_data: List[Dict[str, Any]],
                                security_data: List[Dict[str, Any]],
                                verification_data: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on audit data"""
        recommendations = []
        
        # Check processing success rate
        total_files = len(audit_data)
        successful_files = sum(1 for event in audit_data if event['processing_status'] == 'completed')
        success_rate = (successful_files / total_files * 100) if total_files > 0 else 0
        
        if success_rate < 95:
            recommendations.append(f"Processing success rate is {success_rate:.1f}%. Consider investigating failed processing events.")
        
        # Check verification accuracy
        for detection_type, metrics in verification_data.items():
            if metrics['accuracy_rate'] < 0.8:
                recommendations.append(f"Verification accuracy for {detection_type} is {metrics['accuracy_rate']:.1%}. Consider improving detection algorithms.")
        
        # Check unresolved security events
        unresolved_security = sum(1 for event in security_data if not event['resolved'])
        if unresolved_security > 0:
            recommendations.append(f"{unresolved_security} unresolved security events require attention.")
        
        # Check processing time
        avg_processing_time = sum(event['processing_time'] for event in audit_data) / total_files if total_files > 0 else 0
        if avg_processing_time > 30:  # More than 30 seconds
            recommendations.append(f"Average processing time is {avg_processing_time:.1f} seconds. Consider performance optimization.")
        
        return recommendations
