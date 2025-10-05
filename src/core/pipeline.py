#!/usr/bin/env python3
"""
Comprehensive File Processing Pipeline - End-to-end solution connecting all components
"""

import os
import logging
import hashlib
import time
from typing import Dict, Any, List, Optional, Union, Tuple
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import json

# Import core components
from .file_processor import FileProcessorFactory, BatchProcessor
from .ocr_processor import OCRProcessor, OCRBatchProcessor
from .logo_detector import MultiMethodLogoDetector, LogoDetection
from .pii_detector import EnhancedPIIDetector, PIIDetection
from .redactor import MultiFormatRedactor, RedactionRegion
from .audit_logger import AuditLogger, ProcessingEvent, SecurityEvent
from .reporting import ReportGenerator, ReportConfig

logger = logging.getLogger(__name__)


class FileProcessingPipeline:
    """Comprehensive file processing pipeline with all components integrated"""
    
    def __init__(self, 
                 gemini_api_key: str = None,
                 yolo_model_path: str = 'yolov8n.pt',
                 template_paths: List[str] = None,
                 audit_db_path: str = 'audit.db',
                 enable_verification: bool = True,
                 enable_parallel_processing: bool = True,
                 max_workers: int = 4):
        """
        Initialize the comprehensive processing pipeline
        
        Args:
            gemini_api_key: Google Gemini API key for verification
            yolo_model_path: Path to YOLO model for logo detection
            template_paths: List of template image paths for logo detection
            audit_db_path: Path to audit database
            enable_verification: Enable Gemini verification
            enable_parallel_processing: Enable parallel processing
            max_workers: Maximum number of worker threads
        """
        self.gemini_api_key = gemini_api_key
        self.enable_verification = enable_verification
        self.enable_parallel_processing = enable_parallel_processing
        self.max_workers = max_workers
        
        # Initialize core components
        self._initialize_components(yolo_model_path, template_paths, audit_db_path)
        
        logger.info("File Processing Pipeline initialized successfully")
    
    def _initialize_components(self, yolo_model_path: str, template_paths: List[str], audit_db_path: str):
        """Initialize all pipeline components"""
        
        # Initialize OCR processor
        self.ocr_processor = OCRProcessor()
        self.ocr_batch_processor = OCRBatchProcessor(self.ocr_processor, self.max_workers)
        
        # Initialize logo detector
        self.logo_detector = MultiMethodLogoDetector(
            yolo_model_path=yolo_model_path,
            template_paths=template_paths,
            enable_yolo=True,
            enable_template=bool(template_paths),
            enable_features=False
        )
        
        # Initialize PII detector with Gemini verification
        self.pii_detector = EnhancedPIIDetector(
            gemini_api_key=self.gemini_api_key,
            enable_verification=self.enable_verification
        )
        
        # Initialize redactor
        self.redactor = MultiFormatRedactor()
        
        # Initialize audit logger
        self.audit_logger = AuditLogger(db_path=audit_db_path)
        
        # Initialize report generator
        self.report_generator = ReportGenerator()
        
        # Initialize file processors
        self.file_processor_factory = FileProcessorFactory()
        self.batch_processor = BatchProcessor(self.file_processor_factory)
        
        logger.info("All pipeline components initialized")
    
    def process_single_file(self, 
                           file_path: str,
                           output_dir: str = None,
                           user_agent: str = None,
                           ip_address: str = None,
                           session_id: str = None) -> Dict[str, Any]:
        """
        Process a single file through the complete pipeline
        
        Args:
            file_path: Path to input file
            output_dir: Output directory for processed files
            user_agent: User agent string for audit logging
            ip_address: IP address for audit logging
            session_id: Session ID for audit logging
            
        Returns:
            Comprehensive processing results
        """
        start_time = time.time()
        
        try:
            # Generate file hash for audit trail
            file_hash = self._generate_file_hash(file_path)
            file_size = os.path.getsize(file_path)
            filename = os.path.basename(file_path)
            file_type = Path(file_path).suffix.lower()
            
            logger.info(f"Starting processing of {filename} (hash: {file_hash[:8]}...)")
            
            # Setup output directory
            if not output_dir:
                output_dir = os.path.join(os.path.dirname(file_path), "processed_output")
            os.makedirs(output_dir, exist_ok=True)
            
            # Step 1: File Processing and Content Extraction
            logger.info("Step 1: File processing and content extraction")
            file_processor = self.file_processor_factory.create_processor(
                file_path,
                ocr_processor=self.ocr_processor,
                logo_detector=self.logo_detector
            )
            
            if not file_processor:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            file_results = file_processor.process(file_path)
            
            if 'error' in file_results:
                raise Exception(f"File processing failed: {file_results['error']}")
            
            # Step 2: PII Detection and Verification
            logger.info("Step 2: PII detection and verification")
            pii_detections = []
            verification_results = {'total_count': 0, 'verified_count': 0, 'accuracy': 0.0}
            
            # Extract text content for PII detection
            text_content = self._extract_text_content(file_results)
            
            if text_content:
                pii_detections = self.pii_detector.detect_and_verify(text_content)
                verification_results['total_count'] = len(pii_detections)
                verification_results['verified_count'] = sum(1 for d in pii_detections if d.verified)
                verification_results['accuracy'] = verification_results['verified_count'] / verification_results['total_count'] if verification_results['total_count'] > 0 else 0.0
            
            # Step 3: Logo Detection and Verification
            logger.info("Step 3: Logo detection and verification")
            logo_detections = []
            
            # Extract images for logo detection
            images = self._extract_images(file_results, file_path)
            
            for image_data in images:
                logos = self.logo_detector.detect(image_data)
                logo_detections.extend(logos)
            
            # Step 4: Security Analysis
            logger.info("Step 4: Security analysis")
            security_findings = self._analyze_security_content(text_content)
            
            # Step 5: Redaction
            logger.info("Step 5: Applying redaction")
            redaction_regions = self.redactor.create_redaction_regions_from_detections(
                pii_detections, logo_detections
            )
            
            # Apply redaction
            redacted_files = self._apply_redaction(
                file_path, file_results, redaction_regions, output_dir
            )
            
            # Step 6: Generate Output Files
            logger.info("Step 6: Generating output files")
            output_files = self._generate_output_files(
                file_path, file_results, redacted_files, output_dir
            )
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Step 7: Audit Logging
            logger.info("Step 7: Logging processing event")
            processing_event = ProcessingEvent(
                file_hash=file_hash,
                filename=filename,
                file_size=file_size,
                file_type=file_type,
                processing_time=processing_time,
                pii_detected=[self._detection_to_dict(d) for d in pii_detections],
                logos_detected=[self._detection_to_dict(d) for d in logo_detections],
                security_findings=security_findings,
                redaction_regions=[self._region_to_dict(r) for r in redaction_regions],
                verification_results=verification_results,
                timestamp=datetime.now(),
                user_agent=user_agent,
                ip_address=ip_address,
                session_id=session_id,
                processing_status='completed'
            )
            
            self.audit_logger.log_processing_event(processing_event)
            
            # Log performance metrics
            self.audit_logger.log_performance_metric(
                operation_type='single_file_processing',
                duration=processing_time,
                file_size=file_size,
                success=True
            )
            
            # Compile results
            results = {
                'file_info': {
                    'filename': filename,
                    'file_hash': file_hash,
                    'file_size': file_size,
                    'file_type': file_type,
                    'processing_time': processing_time
                },
                'content_extraction': file_results,
                'pii_detections': [self._detection_to_dict(d) for d in pii_detections],
                'logo_detections': [self._detection_to_dict(d) for d in logo_detections],
                'security_findings': security_findings,
                'redaction_regions': [self._region_to_dict(r) for r in redaction_regions],
                'verification_results': verification_results,
                'output_files': output_files,
                'processing_summary': {
                    'total_pii_detected': len(pii_detections),
                    'total_logos_detected': len(logo_detections),
                    'total_security_findings': len(security_findings),
                    'verification_accuracy': verification_results['accuracy'],
                    'redaction_applied': len(redaction_regions) > 0
                }
            }
            
            logger.info(f"Processing completed for {filename} in {processing_time:.2f} seconds")
            return results
            
        except Exception as e:
            processing_time = time.time() - start_time
            error_message = str(e)
            
            logger.error(f"Processing failed for {filename}: {error_message}")
            
            # Log failed processing event
            try:
                failed_event = ProcessingEvent(
                    file_hash=file_hash if 'file_hash' in locals() else 'unknown',
                    filename=filename if 'filename' in locals() else os.path.basename(file_path),
                    file_size=file_size if 'file_size' in locals() else 0,
                    file_type=file_type if 'file_type' in locals() else 'unknown',
                    processing_time=processing_time,
                    pii_detected=[],
                    logos_detected=[],
                    security_findings=[],
                    redaction_regions=[],
                    verification_results={},
                    timestamp=datetime.now(),
                    user_agent=user_agent,
                    ip_address=ip_address,
                    session_id=session_id,
                    processing_status='failed',
                    error_message=error_message
                )
                
                self.audit_logger.log_processing_event(failed_event)
                
                # Log performance metrics for failed operation
                self.audit_logger.log_performance_metric(
                    operation_type='single_file_processing',
                    duration=processing_time,
                    file_size=file_size if 'file_size' in locals() else 0,
                    success=False,
                    error_message=error_message
                )
                
            except Exception as log_error:
                logger.error(f"Failed to log processing event: {log_error}")
            
            return {
                'error': error_message,
                'file_info': {
                    'filename': os.path.basename(file_path),
                    'processing_time': processing_time,
                    'status': 'failed'
                }
            }
    
    def process_batch_files(self, 
                           file_paths: List[str],
                           output_dir: str = None,
                           user_agent: str = None,
                           ip_address: str = None,
                           session_id: str = None,
                           progress_callback=None) -> Dict[str, Any]:
        """
        Process multiple files in batch
        
        Args:
            file_paths: List of file paths to process
            output_dir: Output directory for processed files
            user_agent: User agent string for audit logging
            ip_address: IP address for audit logging
            session_id: Session ID for audit logging
            progress_callback: Callback function for progress updates
            
        Returns:
            Batch processing results
        """
        start_time = time.time()
        
        logger.info(f"Starting batch processing of {len(file_paths)} files")
        
        # Setup output directory
        if not output_dir:
            output_dir = "batch_processed_output"
        os.makedirs(output_dir, exist_ok=True)
        
        results = {
            'batch_info': {
                'total_files': len(file_paths),
                'start_time': datetime.now().isoformat(),
                'output_directory': output_dir
            },
            'files_processed': {},
            'summary': {
                'successful': 0,
                'failed': 0,
                'total_processing_time': 0,
                'total_pii_detected': 0,
                'total_logos_detected': 0,
                'total_security_findings': 0
            }
        }
        
        if self.enable_parallel_processing:
            # Parallel processing
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                future_to_file = {
                    executor.submit(
                        self.process_single_file,
                        file_path,
                        os.path.join(output_dir, Path(file_path).stem),
                        user_agent,
                        ip_address,
                        session_id
                    ): file_path
                    for file_path in file_paths
                }
                
                completed = 0
                for future in as_completed(future_to_file):
                    file_path = future_to_file[future]
                    try:
                        file_result = future.result()
                        results['files_processed'][file_path] = file_result
                        
                        # Update summary
                        if 'error' not in file_result:
                            results['summary']['successful'] += 1
                            results['summary']['total_processing_time'] += file_result['file_info']['processing_time']
                            
                            if 'processing_summary' in file_result:
                                summary = file_result['processing_summary']
                                results['summary']['total_pii_detected'] += summary['total_pii_detected']
                                results['summary']['total_logos_detected'] += summary['total_logos_detected']
                                results['summary']['total_security_findings'] += summary['total_security_findings']
                        else:
                            results['summary']['failed'] += 1
                        
                        completed += 1
                        if progress_callback:
                            progress_callback(completed, len(file_paths), file_path)
                            
                    except Exception as e:
                        logger.error(f"Batch processing failed for {file_path}: {e}")
                        results['files_processed'][file_path] = {'error': str(e)}
                        results['summary']['failed'] += 1
                        completed += 1
                        
                        if progress_callback:
                            progress_callback(completed, len(file_paths), file_path)
        else:
            # Sequential processing
            for i, file_path in enumerate(file_paths):
                try:
                    file_result = self.process_single_file(
                        file_path,
                        os.path.join(output_dir, Path(file_path).stem),
                        user_agent,
                        ip_address,
                        session_id
                    )
                    
                    results['files_processed'][file_path] = file_result
                    
                    # Update summary
                    if 'error' not in file_result:
                        results['summary']['successful'] += 1
                        results['summary']['total_processing_time'] += file_result['file_info']['processing_time']
                        
                        if 'processing_summary' in file_result:
                            summary = file_result['processing_summary']
                            results['summary']['total_pii_detected'] += summary['total_pii_detected']
                            results['summary']['total_logos_detected'] += summary['total_logos_detected']
                            results['summary']['total_security_findings'] += summary['total_security_findings']
                    else:
                        results['summary']['failed'] += 1
                    
                    if progress_callback:
                        progress_callback(i + 1, len(file_paths), file_path)
                        
                except Exception as e:
                    logger.error(f"Batch processing failed for {file_path}: {e}")
                    results['files_processed'][file_path] = {'error': str(e)}
                    results['summary']['failed'] += 1
                    
                    if progress_callback:
                        progress_callback(i + 1, len(file_paths), file_path)
        
        # Finalize batch results
        total_time = time.time() - start_time
        results['batch_info']['end_time'] = datetime.now().isoformat()
        results['batch_info']['total_processing_time'] = total_time
        results['summary']['success_rate'] = (results['summary']['successful'] / len(file_paths) * 100) if file_paths else 0
        
        # Generate batch report
        batch_report_path = os.path.join(output_dir, "batch_processing_report.json")
        with open(batch_report_path, 'w') as f:
            json.dump(results, f, indent=2)
        
        results['batch_report_path'] = batch_report_path
        
        logger.info(f"Batch processing completed: {results['summary']['successful']}/{len(file_paths)} files successful")
        return results
    
    def generate_comprehensive_report(self, 
                                    start_date: str = None,
                                    end_date: str = None,
                                    report_type: str = 'processing') -> Dict[str, Any]:
        """Generate comprehensive report from audit data"""
        
        logger.info(f"Generating {report_type} report")
        
        # Get audit data
        audit_data = self.audit_logger.get_audit_report(start_date=start_date, end_date=end_date)
        stats_data = self.audit_logger.get_processing_stats()
        verification_data = self.audit_logger.get_verification_accuracy()
        performance_data = self.audit_logger.get_performance_metrics()
        security_events = self.audit_logger.get_security_events()
        
        # Generate appropriate report
        if report_type == 'processing':
            report = self.report_generator.generate_processing_report(
                audit_data, stats_data, verification_data, performance_data
            )
        elif report_type == 'security':
            report = self.report_generator.generate_security_report(
                security_events, audit_data
            )
        elif report_type == 'compliance':
            report = self.report_generator.generate_compliance_report(
                audit_data, security_events, verification_data
            )
        else:
            raise ValueError(f"Unsupported report type: {report_type}")
        
        # Save report
        report_path = self.report_generator.save_report(report)
        report['report_path'] = report_path
        
        logger.info(f"Report generated and saved to: {report_path}")
        return report
    
    def _generate_file_hash(self, file_path: str) -> str:
        """Generate SHA-256 hash of file"""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    
    def _extract_text_content(self, file_results: Dict[str, Any]) -> str:
        """Extract text content from file processing results"""
        text_content = ""
        
        # Extract text from different file types
        if 'pages' in file_results:  # PDF
            for page_key, page_data in file_results['pages'].items():
                if 'content' in page_data and 'text' in page_data['content']:
                    text_content += page_data['content']['text'] + "\n"
        
        elif 'content' in file_results and 'text' in file_results['content']:  # Images, text files
            text_content = file_results['content']['text']
        
        elif 'slides' in file_results:  # PowerPoint
            for slide_key, slide_data in file_results['slides'].items():
                if 'content' in slide_data and 'text' in slide_data['content']:
                    text_content += slide_data['content']['text'] + "\n"
        
        elif 'sheets' in file_results:  # Excel
            for sheet_key, sheet_data in file_results['sheets'].items():
                if 'content' in sheet_data and 'text' in sheet_data['content']:
                    text_content += sheet_data['content']['text'] + "\n"
        
        return text_content.strip()
    
    def _extract_images(self, file_results: Dict[str, Any], file_path: str) -> List:
        """Extract images from file processing results"""
        images = []
        
        # For PDFs, extract page images
        if 'pages' in file_results:
            # This would need to be implemented based on the specific file processor
            # For now, return empty list
            pass
        
        # For image files, load the image
        elif file_results.get('file_type') in ['image']:
            import cv2
            img = cv2.imread(file_path)
            if img is not None:
                images.append(img)
        
        return images
    
    def _analyze_security_content(self, text_content: str) -> List[Dict[str, Any]]:
        """Analyze text content for security-related information"""
        security_patterns = {
            'iam_policies': [
                r'policy\s+.*?allow.*?deny',
                r'iam.*?role.*?permission',
                r'access.*?control.*?list'
            ],
            'firewall_rules': [
                r'firewall.*?rule',
                r'iptables.*?rule',
                r'access.*?list.*?\d+'
            ],
            'ids_ips_logs': [
                r'intrusion.*?detection',
                r'security.*?alert',
                r'threat.*?detected'
            ],
            'network_config': [
                r'network.*?configuration',
                r'routing.*?table',
                r'vlan.*?configuration'
            ]
        }
        
        security_findings = []
        
        for category, patterns in security_patterns.items():
            for pattern in patterns:
                import re
                matches = re.findall(pattern, text_content, re.IGNORECASE)
                for match in matches:
                    security_findings.append({
                        'category': category,
                        'pattern': pattern,
                        'match': match,
                        'confidence': 0.8
                    })
        
        return security_findings
    
    def _apply_redaction(self, 
                       file_path: str,
                       file_results: Dict[str, Any],
                       redaction_regions: List[RedactionRegion],
                       output_dir: str) -> Dict[str, str]:
        """Apply redaction to file and generate redacted versions"""
        redacted_files = {}
        
        if not redaction_regions:
            return redacted_files
        
        file_ext = Path(file_path).suffix.lower()
        base_name = Path(file_path).stem
        
        try:
            if file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
                # Image redaction
                import cv2
                img = cv2.imread(file_path)
                redacted_img = self.redactor.image_redactor.redact(img, redaction_regions)
                
                redacted_path = os.path.join(output_dir, f"{base_name}_redacted{file_ext}")
                cv2.imwrite(redacted_path, redacted_img)
                redacted_files['redacted_image'] = redacted_path
            
            elif file_ext == '.pdf':
                # PDF redaction
                redacted_path = os.path.join(output_dir, f"{base_name}_redacted.pdf")
                success = self.redactor.pdf_redactor.redact(file_path, redaction_regions, redacted_path)
                if success:
                    redacted_files['redacted_pdf'] = redacted_path
            
            elif file_ext in ['.pptx', '.xlsx', '.xls']:
                # Document redaction
                redacted_path = os.path.join(output_dir, f"{base_name}_redacted{file_ext}")
                success = self.redactor.document_redactor.redact(file_path, redaction_regions, redacted_path)
                if success:
                    redacted_files[f'redacted_{file_ext[1:]}'] = redacted_path
            
            # Text redaction
            text_content = self._extract_text_content(file_results)
            if text_content:
                redacted_text = self.redactor.text_redactor.redact(text_content, redaction_regions)
                redacted_text_path = os.path.join(output_dir, f"{base_name}_redacted.txt")
                with open(redacted_text_path, 'w', encoding='utf-8') as f:
                    f.write(redacted_text)
                redacted_files['redacted_text'] = redacted_text_path
        
        except Exception as e:
            logger.error(f"Redaction failed for {file_path}: {e}")
        
        return redacted_files
    
    def _generate_output_files(self, 
                             file_path: str,
                             file_results: Dict[str, Any],
                             redacted_files: Dict[str, str],
                             output_dir: str) -> Dict[str, str]:
        """Generate comprehensive output files"""
        output_files = {}
        
        # Add redacted files
        output_files.update(redacted_files)
        
        # Generate analysis report
        base_name = Path(file_path).stem
        analysis_report_path = os.path.join(output_dir, f"{base_name}_analysis.json")
        
        analysis_report = {
            'file_info': {
                'original_path': file_path,
                'filename': os.path.basename(file_path),
                'file_type': Path(file_path).suffix.lower(),
                'processing_timestamp': datetime.now().isoformat()
            },
            'content_extraction': file_results,
            'redacted_files': redacted_files
        }
        
        with open(analysis_report_path, 'w') as f:
            json.dump(analysis_report, f, indent=2)
        
        output_files['analysis_report'] = analysis_report_path
        
        return output_files
    
    def _detection_to_dict(self, detection) -> Dict[str, Any]:
        """Convert detection object to dictionary"""
        if hasattr(detection, '__dict__'):
            return detection.__dict__
        elif isinstance(detection, dict):
            return detection
        else:
            return {'text': str(detection), 'type': 'unknown'}
    
    def _region_to_dict(self, region) -> Dict[str, Any]:
        """Convert redaction region to dictionary"""
        if hasattr(region, '__dict__'):
            return region.__dict__
        elif isinstance(region, dict):
            return region
        else:
            return {'bbox': (0, 0, 0, 0), 'type': 'unknown'}
    
    def get_pipeline_status(self) -> Dict[str, Any]:
        """Get current pipeline status and component health"""
        status = {
            'pipeline_initialized': True,
            'components': {},
            'configuration': {
                'gemini_api_key_configured': bool(self.gemini_api_key),
                'verification_enabled': self.enable_verification,
                'parallel_processing_enabled': self.enable_parallel_processing,
                'max_workers': self.max_workers
            }
        }
        
        # Check component status
        try:
            status['components']['ocr_processor'] = self.ocr_processor.validate_installation()
        except Exception as e:
            status['components']['ocr_processor'] = {'status': 'error', 'error': str(e)}
        
        try:
            status['components']['logo_detector'] = self.logo_detector.get_detector_info()
        except Exception as e:
            status['components']['logo_detector'] = {'status': 'error', 'error': str(e)}
        
        try:
            status['components']['pii_detector'] = {'status': 'loaded', 'verification_enabled': self.enable_verification}
        except Exception as e:
            status['components']['pii_detector'] = {'status': 'error', 'error': str(e)}
        
        try:
            status['components']['audit_logger'] = {'status': 'connected', 'db_path': self.audit_logger.db_path}
        except Exception as e:
            status['components']['audit_logger'] = {'status': 'error', 'error': str(e)}
        
        return status
