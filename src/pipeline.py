"""
Main File Cleansing Pipeline
Orchestrates the entire file processing workflow
"""

import os
import tempfile
import time
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import logging

# Import our modules
from .detectors import DetectionPipeline, create_detection_pipeline
from .file_processor import FileProcessorFactory, ProcessingResult
from .redactor import RedactionPipeline, RedactionResult
from .audit_logger import AuditLogger, ProcessingLog, AuditEvent

logger = logging.getLogger(__name__)

@dataclass
class CleansingConfig:
    """Configuration for file cleansing pipeline"""
    # Detection settings
    use_regex: bool = True
    use_context: bool = True
    use_ml: bool = True
    use_ocr: bool = True
    use_gemini: bool = False
    gemini_api_key: Optional[str] = None
    confidence_threshold: float = 0.7
    
    # Redaction settings
    redaction_method: str = 'black_mask'
    irreversible: bool = True
    merge_overlapping_boxes: bool = True
    
    # Processing settings
    enable_ocr: bool = True
    ocr_dpi: int = 150
    enable_logo_detection: bool = True
    
    # Audit settings
    enable_audit_logging: bool = True
    audit_db_path: str = 'audit.db'
    
    # Performance settings
    enable_multiprocessing: bool = False
    max_workers: int = 4

@dataclass
class CleansingResult:
    """Result of file cleansing operation"""
    success: bool
    original_file: str
    processed_file: Optional[str] = None
    masked_text: str = ""
    pii_detections: List[Dict] = None
    logo_detections: List[Dict] = None
    redaction_count: int = 0
    processing_time: float = 0.0
    file_info: Optional[Dict] = None
    error_message: Optional[str] = None
    audit_log: Optional[ProcessingLog] = None

class FileCleansingPipeline:
    """Main file cleansing pipeline"""
    
    def __init__(self, config: CleansingConfig = None):
        self.config = config or CleansingConfig()
        
        # Initialize components
        self.file_processor = FileProcessorFactory()
        self.detection_pipeline = self._create_detection_pipeline()
        self.redaction_pipeline = RedactionPipeline()
        self.audit_logger = AuditLogger(self.config.audit_db_path) if self.config.enable_audit_logging else None
        
        logger.info("✅ File Cleansing Pipeline initialized")
    
    def _create_detection_pipeline(self) -> DetectionPipeline:
        """Create detection pipeline based on configuration"""
        return create_detection_pipeline(
            use_regex=self.config.use_regex,
            use_context=self.config.use_context,
            use_ml=self.config.use_ml,
            use_ocr=self.config.enable_ocr,
            use_gemini=self.config.use_gemini,
            gemini_api_key=self.config.gemini_api_key,
            confidence_threshold=self.config.confidence_threshold
        )
    
    def process_file(self, file_path: str, output_path: str = None, 
                    user_id: str = None, ip_address: str = None, 
                    user_agent: str = None) -> CleansingResult:
        """Process a single file through the cleansing pipeline"""
        start_time = time.time()
        
        try:
            logger.info(f"🔄 Processing file: {file_path}")
            
            # Step 1: Extract text from file
            processing_result = self.file_processor.process_file(file_path)
            
            if not processing_result.success:
                return CleansingResult(
                    success=False,
                    original_file=file_path,
                    error_message=f"File processing failed: {processing_result.error_message}",
                    processing_time=time.time() - start_time
                )
            
            # Step 2: Detect PII and sensitive information
            if processing_result.file_info.file_type == 'image':
                # For images, use OCR-based detection with bounding boxes
                pii_detections = self._detect_pii_in_image(file_path)
                masked_text = processing_result.text_content  # OCR text
            else:
                # For text documents, use traditional detection
                masked_text, pii_detections = self.detection_pipeline.detect(processing_result.text_content)
            
            # Step 3: Detect logos (for images)
            logo_detections = []
            if self.config.enable_logo_detection and processing_result.file_info.file_type == 'image':
                logo_detections = self._detect_logos(file_path)
            
            # Step 4: Apply redaction if needed
            redaction_count = 0
            processed_file = None
            
            if pii_detections or logo_detections:
                redaction_result = self._apply_redaction(
                    file_path, output_path, pii_detections, logo_detections
                )
                
                if redaction_result.success:
                    redaction_count = redaction_result.redaction_count
                    processed_file = redaction_result.output_path
                else:
                    logger.warning(f"Redaction failed: {redaction_result.error_message}")
            
            # Step 5: Create result
            result = CleansingResult(
                success=True,
                original_file=file_path,
                processed_file=processed_file,
                masked_text=masked_text,
                pii_detections=[self._detection_to_dict(d) for d in pii_detections],
                logo_detections=logo_detections,
                redaction_count=redaction_count,
                processing_time=time.time() - start_time,
                file_info=self._file_info_to_dict(processing_result.file_info)
            )
            
            # Step 6: Log audit trail
            if self.audit_logger:
                self._log_processing(result, user_id, ip_address, user_agent)
            
            logger.info(f"✅ File processing completed: {file_path}")
            return result
            
        except Exception as e:
            logger.error(f"❌ File processing failed: {e}")
            return CleansingResult(
                success=False,
                original_file=file_path,
                error_message=str(e),
                processing_time=time.time() - start_time
            )
    
    def process_files(self, file_paths: List[str], output_dir: str = None,
                     user_id: str = None, ip_address: str = None,
                     user_agent: str = None) -> List[CleansingResult]:
        """Process multiple files"""
        results = []
        
        for file_path in file_paths:
            # Generate output path if not provided
            if output_dir:
                filename = os.path.basename(file_path)
                name, ext = os.path.splitext(filename)
                output_path = os.path.join(output_dir, f"{name}_cleaned{ext}")
            else:
                output_path = None
            
            result = self.process_file(
                file_path, output_path, user_id, ip_address, user_agent
            )
            results.append(result)
        
        return results
    
    def _detect_pii_in_image(self, file_path: str) -> List:
        """Detect PII in image using OCR and Gemini Vision"""
        detections = []
        
        try:
            # Try Gemini Vision first if available
            if self.config.use_gemini and self.config.gemini_api_key:
                from .detectors import GeminiDetector
                gemini_detector = GeminiDetector(self.config.gemini_api_key)
                gemini_detections = gemini_detector.detect_from_image(file_path)
                detections.extend(gemini_detections)
            
            # Fallback to OCR if Gemini failed or not available
            if not detections:
                from .detectors import OCRDetector
                ocr_detector = OCRDetector(confidence_threshold=self.config.confidence_threshold)
                ocr_detections = ocr_detector.detect_from_image(file_path)
                detections.extend(ocr_detections)
            
            logger.info(f"Found {len(detections)} PII detections in image")
            return detections
            
        except Exception as e:
            logger.error(f"Image PII detection failed: {e}")
            return []
    
    def _detect_logos(self, file_path: str) -> List[Dict]:
        """Detect logos in image files"""
        try:
            # This would integrate with your existing logo detection
            # For now, return empty list
            return []
        except Exception as e:
            logger.error(f"Logo detection failed: {e}")
            return []
    
    def _apply_redaction(self, file_path: str, output_path: str,
                        pii_detections: List, logo_detections: List) -> RedactionResult:
        """Apply redaction to file"""
        try:
            # Determine file type
            file_type = 'pdf' if file_path.lower().endswith('.pdf') else 'image'
            
            # Generate output path if not provided
            if not output_path:
                name, ext = os.path.splitext(file_path)
                output_path = f"{name}_redacted{ext}"
            
            # Combine all detections
            all_detections = list(pii_detections) + logo_detections
            
            # Apply redaction
            return self.redaction_pipeline.redact_file(
                file_path, output_path, all_detections, file_type, self.config.redaction_method
            )
            
        except Exception as e:
            logger.error(f"Redaction failed: {e}")
            return RedactionResult(
                success=False,
                output_path="",
                redaction_count=0,
                processing_time=0,
                error_message=str(e)
            )
    
    def _detection_to_dict(self, detection) -> Dict:
        """Convert detection object to dictionary"""
        return {
            'type': detection.type,
            'text': detection.text,
            'start': detection.start,
            'end': detection.end,
            'confidence': detection.confidence,
            'method': detection.method,
            'category': detection.category
        }
    
    def _file_info_to_dict(self, file_info) -> Dict:
        """Convert file info to dictionary"""
        return {
            'filename': file_info.filename,
            'file_size': file_info.file_size,
            'file_type': file_info.file_type,
            'extension': file_info.extension,
            'mime_type': file_info.mime_type,
            'modified_at': file_info.modified_at
        }
    
    def _log_processing(self, result: CleansingResult, user_id: str = None,
                       ip_address: str = None, user_agent: str = None):
        """Log processing result for audit"""
        try:
            processing_log = ProcessingLog(
                file_hash=self.audit_logger.get_file_hash(result.original_file),
                filename=os.path.basename(result.original_file),
                file_size=result.file_info['file_size'] if result.file_info else 0,
                file_type=result.file_info['file_type'] if result.file_info else 'unknown',
                processing_time=result.processing_time,
                pii_detected=result.pii_detections or [],
                security_findings=result.logo_detections or [],
                redaction_count=result.redaction_count,
                success=result.success,
                error_message=result.error_message,
                user_id=user_id,
                ip_address=ip_address,
                user_agent=user_agent,
                timestamp=time.strftime('%Y-%m-%d %H:%M:%S')
            )
            
            self.audit_logger.log_processing(processing_log)
            result.audit_log = processing_log
            
        except Exception as e:
            logger.error(f"Audit logging failed: {e}")
    
    def get_processing_stats(self) -> Dict:
        """Get processing statistics"""
        if not self.audit_logger:
            return {}
        
        try:
            stats = self.audit_logger.get_processing_stats(30)  # Last 30 days
            detection_stats = self.detection_pipeline.get_stats()
            
            return {
                'daily_stats': stats,
                'detection_stats': {
                    'total_detections': detection_stats.total_detections,
                    'high_confidence': detection_stats.high_confidence,
                    'medium_confidence': detection_stats.medium_confidence,
                    'low_confidence': detection_stats.low_confidence,
                    'false_positives_filtered': detection_stats.false_positives_filtered,
                    'processing_time': detection_stats.processing_time
                },
                'pipeline_config': {
                    'use_regex': self.config.use_regex,
                    'use_context': self.config.use_context,
                    'use_ml': self.config.use_ml,
                    'use_gemini': self.config.use_gemini,
                    'confidence_threshold': self.config.confidence_threshold,
                    'redaction_method': self.config.redaction_method
                }
            }
        except Exception as e:
            logger.error(f"Failed to get processing stats: {e}")
            return {}
    
    def generate_compliance_report(self, report_type: str = 'gdpr',
                                 start_date: str = None, end_date: str = None) -> Dict:
        """Generate compliance report"""
        if not self.audit_logger:
            return {}
        
        try:
            from .audit_logger import ComplianceReporter
            reporter = ComplianceReporter(self.audit_logger)
            
            if report_type.lower() == 'gdpr':
                return reporter.generate_gdpr_report(start_date, end_date)
            elif report_type.lower() == 'sox':
                return reporter.generate_sox_report(start_date, end_date)
            else:
                return self.audit_logger.get_compliance_report(start_date, end_date)
                
        except Exception as e:
            logger.error(f"Failed to generate compliance report: {e}")
            return {}
    
    def update_config(self, **kwargs):
        """Update pipeline configuration"""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        
        # Recreate detection pipeline if detection settings changed
        detection_keys = ['use_regex', 'use_context', 'use_ml', 'use_gemini', 
                         'gemini_api_key', 'confidence_threshold']
        if any(key in kwargs for key in detection_keys):
            self.detection_pipeline = self._create_detection_pipeline()
        
        logger.info("✅ Pipeline configuration updated")

# Convenience functions
def create_pipeline(config: CleansingConfig = None) -> FileCleansingPipeline:
    """Create file cleansing pipeline"""
    return FileCleansingPipeline(config)

def process_single_file(file_path: str, output_path: str = None, 
                       config: CleansingConfig = None) -> CleansingResult:
    """Process a single file"""
    pipeline = create_pipeline(config)
    return pipeline.process_file(file_path, output_path)

def process_multiple_files(file_paths: List[str], output_dir: str = None,
                          config: CleansingConfig = None) -> List[CleansingResult]:
    """Process multiple files"""
    pipeline = create_pipeline(config)
    return pipeline.process_files(file_paths, output_dir)
