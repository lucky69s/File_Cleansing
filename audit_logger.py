"""
Audit Logger for VIT File Cleansing System
Comprehensive logging for compliance and traceability
"""

import sqlite3
import json
import hashlib
from datetime import datetime
import os

class AuditLogger:
    def __init__(self, db_path='audit.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize audit database"""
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
                    processing_time REAL,
                    pii_detected TEXT,
                    security_findings TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    user_agent TEXT,
                    ip_address TEXT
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
                    avg_processing_time REAL DEFAULT 0,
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
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    resolved BOOLEAN DEFAULT FALSE
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Database initialization failed: {e}")
    
    def log_processing(self, file_hash: str, filename: str, file_size: int, 
                      processing_time: float, pii_detected: list, 
                      security_findings: list, user_agent: str = None, 
                      ip_address: str = None):
        """Log file processing details"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO audit_logs 
                (file_hash, filename, file_size, processing_time, pii_detected, security_findings, user_agent, ip_address)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                file_hash,
                filename,
                file_size,
                processing_time,
                json.dumps(pii_detected),
                json.dumps(security_findings),
                user_agent,
                ip_address
            ))
            
            # Update daily stats
            self._update_daily_stats(cursor, len(pii_detected), len(security_findings), processing_time)
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Audit logging failed: {e}")
    
    def _update_daily_stats(self, cursor, pii_count: int, security_count: int, processing_time: float):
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
                        avg_processing_time = (avg_processing_time + ?) / 2
                    WHERE date = ?
                ''', (pii_count, security_count, processing_time, today))
            else:
                # Create new record
                cursor.execute('''
                    INSERT INTO processing_stats 
                    (date, files_processed, total_pii_detected, total_security_findings, avg_processing_time)
                    VALUES (?, 1, ?, ?, ?)
                ''', (today, pii_count, security_count, processing_time))
                
        except Exception as e:
            print(f"Daily stats update failed: {e}")
    
    def log_security_event(self, event_type: str, severity: str, description: str, 
                          file_hash: str = None):
        """Log security events"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO security_events 
                (event_type, severity, description, file_hash)
                VALUES (?, ?, ?, ?)
            ''', (event_type, severity, description, file_hash))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Security event logging failed: {e}")
    
    def get_audit_report(self, file_hash: str = None, days: int = 30):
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
            
            return results
            
        except Exception as e:
            print(f"Audit report generation failed: {e}")
            return []
    
    def get_processing_stats(self, days: int = 30):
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
            
            return results
            
        except Exception as e:
            print(f"Processing stats retrieval failed: {e}")
            return []
    
    def get_security_events(self, severity: str = None, resolved: bool = None):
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
            
            return results
            
        except Exception as e:
            print(f"Security events retrieval failed: {e}")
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
            
        except Exception as e:
            print(f"Security event resolution failed: {e}")
    
    def get_compliance_report(self, start_date: str = None, end_date: str = None):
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
                        SUM(json_array_length(security_findings)) as total_security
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
                        SUM(json_array_length(security_findings)) as total_security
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
            
            conn.close()
            
            return {
                'summary': summary,
                'security_events': security_events,
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Compliance report generation failed: {e}")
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
            
            return deleted_count
            
        except Exception as e:
            print(f"Log cleanup failed: {e}")
            return 0
    
    def export_audit_logs(self, file_path: str = None):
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
            
            for log in logs:
                export_data['logs'].append({
                    'id': log[0],
                    'file_hash': log[1],
                    'filename': log[2],
                    'file_size': log[3],
                    'processing_time': log[4],
                    'pii_detected': json.loads(log[5]) if log[5] else [],
                    'security_findings': json.loads(log[6]) if log[6] else [],
                    'timestamp': log[7],
                    'user_agent': log[8],
                    'ip_address': log[9]
                })
            
            with open(file_path, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            conn.close()
            return file_path
            
        except Exception as e:
            print(f"Audit log export failed: {e}")
            return None
