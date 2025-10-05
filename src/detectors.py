"""
Core Detection Engine
Modular PII and logo detection with intelligent filtering
"""

import re
import json
import hashlib
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime
from dataclasses import dataclass
import logging
import warnings
warnings.filterwarnings("ignore")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class DetectionResult:
    """Standardized detection result"""
    type: str
    text: str
    start: int
    end: int
    confidence: float
    method: str
    category: str
    coordinates: Optional[Dict] = None
    context: Optional[str] = None
    metadata: Optional[Dict] = None

@dataclass
class ProcessingStats:
    """Processing statistics"""
    total_detections: int = 0
    high_confidence: int = 0
    medium_confidence: int = 0
    low_confidence: int = 0
    false_positives_filtered: int = 0
    processing_time: float = 0.0

class BaseDetector(ABC):
    """Abstract base class for all detectors"""
    
    def __init__(self, confidence_threshold: float = 0.7):
        self.confidence_threshold = confidence_threshold
        self.stats = ProcessingStats()
    
    @abstractmethod
    def detect(self, text: str) -> List[DetectionResult]:
        """Detect sensitive information in text"""
        pass
    
    def get_stats(self) -> ProcessingStats:
        """Get processing statistics"""
        return self.stats

class RegexDetector(BaseDetector):
    """Regex-based PII detector for structured data"""
    
    def __init__(self, confidence_threshold: float = 0.9):
        super().__init__(confidence_threshold)
        self.patterns = self._initialize_patterns()
    
    def _initialize_patterns(self) -> Dict[str, str]:
        """Initialize regex patterns for structured PII"""
        return {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone_indian': r'(\+?91[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',
            'phone_international': r'(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',
            'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'aadhaar': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'pan': r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b',
            'ip_address': r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',
            'date_of_birth': r'\b(?:0[1-9]|1[0-2])[-\/](?:0[1-9]|[12][0-9]|3[01])[-\/](?:19|20)\d{2}\b',
            'passport': r'\b[A-Z]{1,2}\d{6,9}\b',
            'license': r'\b[A-Z]\d{7,8}\b'
        }
    
    def detect(self, text: str) -> List[DetectionResult]:
        """Detect structured PII using regex patterns"""
        detections = []
        
        for pii_type, pattern in self.patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                detections.append(DetectionResult(
                    type=pii_type,
                    text=match.group(),
                    start=match.start(),
                    end=match.end(),
                    confidence=self.confidence_threshold,
                    method='regex',
                    category='structured'
                ))
        
        self.stats.total_detections += len(detections)
        return detections

class ContextDetector(BaseDetector):
    """Context-aware detector for names and sensitive information"""
    
    def __init__(self, confidence_threshold: float = 0.8):
        super().__init__(confidence_threshold)
        self.context_patterns = self._initialize_context_patterns()
    
    def _initialize_context_patterns(self) -> Dict[str, str]:
        """Initialize context-aware patterns"""
        return {
            'name_with_title': r'\b(?:Mr|Mrs|Ms|Dr|Prof|Rev)\.?\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'reported_by': r'reported\s+by\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'contact_person': r'contact\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'employee_name': r'employee\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'belongs_to': r'belongs\s+to\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'client_name': r'client\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'company_name': r'\b([A-Z][a-z]+\s+(?:Inc|Corp|LLC|Ltd|Company|Corporation))\b'
        }
    
    def detect(self, text: str) -> List[DetectionResult]:
        """Detect context-aware PII"""
        detections = []
        
        for pattern_name, pattern in self.context_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                captured_text = match.group(1) if match.groups() else match.group()
                start_pos = match.start(1) if match.groups() else match.start()
                end_pos = match.end(1) if match.groups() else match.end()
                
                detections.append(DetectionResult(
                    type='contextual_pii',
                    text=captured_text,
                    start=start_pos,
                    end=end_pos,
                    confidence=self.confidence_threshold,
                    method='context',
                    category='contextual',
                    metadata={'pattern': pattern_name}
                ))
        
        self.stats.total_detections += len(detections)
        return detections

class MLDetector(BaseDetector):
    """ML-based detector using spaCy and transformers"""
    
    def __init__(self, confidence_threshold: float = 0.7):
        super().__init__(confidence_threshold)
        self.models = {}
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize ML models"""
        try:
            import spacy
            self.models['spacy'] = spacy.load("en_core_web_sm")
            logger.info("✅ spaCy model loaded")
        except OSError:
            logger.warning("⚠️ spaCy model not available")
            self.models['spacy'] = None
        
        try:
            from transformers import pipeline
            self.models['transformer'] = pipeline(
                "token-classification",
                model="dbmdz/bert-large-cased-finetuned-conll03-english",
                aggregation_strategy="simple"
            )
            logger.info("✅ Transformer model loaded")
        except Exception as e:
            logger.warning(f"⚠️ Transformer model failed: {e}")
            self.models['transformer'] = None
    
    def detect(self, text: str) -> List[DetectionResult]:
        """Detect PII using ML models"""
        detections = []
        
        # spaCy NER
        if self.models.get('spacy'):
            spacy_detections = self._detect_with_spacy(text)
            detections.extend(spacy_detections)
        
        # Transformer NER
        if self.models.get('transformer'):
            transformer_detections = self._detect_with_transformer(text)
            detections.extend(transformer_detections)
        
        self.stats.total_detections += len(detections)
        return detections
    
    def _detect_with_spacy(self, text: str) -> List[DetectionResult]:
        """Detect PII using spaCy NER"""
        if not self.models.get('spacy'):
            return []
        
        detections = []
        doc = self.models['spacy'](text)
        
        for ent in doc.ents:
            if ent.label_ in ['PERSON', 'ORG', 'GPE', 'MONEY', 'DATE']:
                context = self._get_context(text, ent.start_char, ent.end_char)
                if self._is_personal_context(context, ent.text):
                    detections.append(DetectionResult(
                        type=ent.label_.lower(),
                        text=ent.text,
                        start=ent.start_char,
                        end=ent.end_char,
                        confidence=0.85,
                        method='spacy',
                        category='ml',
                        context=context
                    ))
        
        return detections
    
    def _detect_with_transformer(self, text: str) -> List[DetectionResult]:
        """Detect PII using transformer model"""
        if not self.models.get('transformer'):
            return []
        
        detections = []
        try:
            results = self.models['transformer'](text)
            
            for result in results:
                if result['entity_group'] in ['PER', 'ORG', 'LOC']:
                    context = self._get_context(text, result['start'], result['end'])
                    if self._is_personal_context(context, result['word']):
                        detections.append(DetectionResult(
                            type=result['entity_group'].lower(),
                            text=result['word'],
                            start=result['start'],
                            end=result['end'],
                            confidence=result['score'],
                            method='transformer',
                            category='ml',
                            context=context
                        ))
        except Exception as e:
            logger.error(f"Transformer detection failed: {e}")
        
        return detections
    
    def _get_context(self, text: str, start: int, end: int, window: int = 50) -> str:
        """Get context around a detection"""
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        return text[context_start:context_end].lower()
    
    def _is_personal_context(self, context: str, text: str) -> bool:
        """Check if detection is in personal context"""
        personal_indicators = [
            'reported', 'said', 'told', 'mentioned', 'contact', 'employee',
            'belongs to', 'owned by', 'client', 'customer'
        ]
        
        business_indicators = [
            'company', 'corporation', 'business', 'server', 'system',
            'database', 'network', 'software', 'application'
        ]
        
        has_personal = any(indicator in context for indicator in personal_indicators)
        has_business = any(indicator in context for indicator in business_indicators)
        
        if has_business and not has_personal:
            return False
        
        business_terms = ['it', 'hr', 'finance', 'marketing', 'sales', 'operations']
        if text.lower().strip() in business_terms:
            return False
        
        return True

class OCRDetector(BaseDetector):
    """OCR-based detector for images and PDFs with bounding boxes"""
    
    def __init__(self, confidence_threshold: float = 0.7):
        super().__init__(confidence_threshold)
        self.tesseract_available = False
        self.easyocr_available = False
        self._initialize_ocr()
    
    def _initialize_ocr(self):
        """Initialize OCR engines"""
        try:
            import pytesseract
            pytesseract.get_tesseract_version()
            self.tesseract_available = True
            logger.info("✅ Tesseract OCR available")
        except Exception as e:
            logger.warning(f"⚠️ Tesseract not available: {e}")
        
        try:
            import easyocr
            self.easyocr_reader = easyocr.Reader(['en'])
            self.easyocr_available = True
            logger.info("✅ EasyOCR available")
        except Exception as e:
            logger.warning(f"⚠️ EasyOCR not available: {e}")
    
    def detect_from_image(self, image_path: str) -> List[DetectionResult]:
        """Detect PII from image using OCR with bounding boxes"""
        detections = []
        
        if not self.tesseract_available and not self.easyocr_available:
            logger.warning("No OCR engines available")
            return detections
        
        try:
            # Try EasyOCR first (better accuracy)
            if self.easyocr_available:
                easyocr_detections = self._detect_with_easyocr(image_path)
                detections.extend(easyocr_detections)
            
            # Fallback to Tesseract
            if not detections and self.tesseract_available:
                tesseract_detections = self._detect_with_tesseract(image_path)
                detections.extend(tesseract_detections)
            
            # Apply regex patterns to OCR text
            regex_detections = self._apply_regex_to_ocr_detections(detections)
            detections.extend(regex_detections)
            
            self.stats.total_detections += len(detections)
            return detections
            
        except Exception as e:
            logger.error(f"OCR detection failed: {e}")
            return []
    
    def _detect_with_easyocr(self, image_path: str) -> List[DetectionResult]:
        """Detect text using EasyOCR with bounding boxes"""
        detections = []
        
        try:
            results = self.easyocr_reader.readtext(image_path)
            
            for (bbox, text, confidence) in results:
                if confidence >= self.confidence_threshold:
                    # Extract bounding box coordinates
                    x_coords = [point[0] for point in bbox]
                    y_coords = [point[1] for point in bbox]
                    x = int(min(x_coords))
                    y = int(min(y_coords))
                    width = int(max(x_coords) - min(x_coords))
                    height = int(max(y_coords) - min(y_coords))
                    
                    detections.append(DetectionResult(
                        type='ocr_text',
                        text=text.strip(),
                        start=0,  # Not applicable for image coordinates
                        end=len(text),
                        confidence=confidence,
                        method='easyocr',
                        category='ocr',
                        coordinates={
                            'x': x, 'y': y, 'width': width, 'height': height,
                            'bbox': bbox
                        }
                    ))
        except Exception as e:
            logger.error(f"EasyOCR detection failed: {e}")
        
        return detections
    
    def _detect_with_tesseract(self, image_path: str) -> List[DetectionResult]:
        """Detect text using Tesseract with bounding boxes"""
        detections = []
        
        try:
            import pytesseract
            from PIL import Image
            
            # Load image
            image = Image.open(image_path)
            
            # Get word-level data with bounding boxes
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            for i in range(len(data['text'])):
                text = data['text'][i].strip()
                confidence = float(data['conf'][i]) / 100.0
                
                if text and confidence >= self.confidence_threshold:
                    x = data['left'][i]
                    y = data['top'][i]
                    width = data['width'][i]
                    height = data['height'][i]
                    
                    detections.append(DetectionResult(
                        type='ocr_text',
                        text=text,
                        start=0,  # Not applicable for image coordinates
                        end=len(text),
                        confidence=confidence,
                        method='tesseract',
                        category='ocr',
                        coordinates={
                            'x': x, 'y': y, 'width': width, 'height': height
                        }
                    ))
        except Exception as e:
            logger.error(f"Tesseract detection failed: {e}")
        
        return detections
    
    def _apply_regex_to_ocr_detections(self, ocr_detections: List[DetectionResult]) -> List[DetectionResult]:
        """Apply regex patterns to OCR text to find PII"""
        pii_detections = []
        regex_detector = RegexDetector()
        
        for ocr_detection in ocr_detections:
            text = ocr_detection.text
            regex_matches = regex_detector.detect(text)
            
            for match in regex_matches:
                # Create PII detection with OCR coordinates
                pii_detections.append(DetectionResult(
                    type=match.type,
                    text=match.text,
                    start=match.start,
                    end=match.end,
                    confidence=match.confidence,
                    method='ocr_regex',
                    category='pii',
                    coordinates=ocr_detection.coordinates,
                    context=text
                ))
        
        return pii_detections
    
    def detect(self, text: str) -> List[DetectionResult]:
        """Detect PII in text (fallback for non-image processing)"""
        # For text processing, use regex patterns
        regex_detector = RegexDetector()
        return regex_detector.detect(text)

class GeminiDetector(BaseDetector):
    """Google Gemini AI detector for intelligent PII detection"""
    
    def __init__(self, api_key: str, confidence_threshold: float = 0.8):
        super().__init__(confidence_threshold)
        self.api_key = api_key
        self.text_model = None
        self.vision_model = None
        self._initialize_gemini()
    
    def _initialize_gemini(self):
        """Initialize Google Gemini AI"""
        if not self.api_key:
            logger.warning("⚠️ No Google API key provided")
            return
        
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self.text_model = genai.GenerativeModel('gemini-pro')
            self.vision_model = genai.GenerativeModel('gemini-1.5-flash')
            logger.info("✅ Google Gemini AI initialized (text + vision)")
        except Exception as e:
            logger.error(f"⚠️ Gemini initialization failed: {e}")
            self.text_model = None
            self.vision_model = None
    
    def detect(self, text: str) -> List[DetectionResult]:
        """Detect PII using Google Gemini AI text model"""
        if not self.text_model:
            return []
        
        try:
            prompt = self._create_detection_prompt(text)
            response = self.text_model.generate_content(prompt)
            detections = self._parse_gemini_response(response.text, text)
            
            self.stats.total_detections += len(detections)
            return detections
            
        except Exception as e:
            logger.error(f"Gemini text detection failed: {e}")
            return []
    
    def detect_from_image(self, image_path: str) -> List[DetectionResult]:
        """Detect PII from image using Gemini Vision"""
        if not self.vision_model:
            logger.warning("Gemini Vision not available, falling back to OCR")
            return []
        
        try:
            import google.generativeai as genai
            from PIL import Image
            
            # Load image
            image = Image.open(image_path)
            
            # Create vision prompt
            prompt = self._create_vision_detection_prompt()
            
            # Generate content with image
            response = self.vision_model.generate_content([prompt, image])
            detections = self._parse_gemini_vision_response(response.text, image_path)
            
            self.stats.total_detections += len(detections)
            return detections
            
        except Exception as e:
            logger.error(f"Gemini vision detection failed: {e}")
            return []
    
    def _create_vision_detection_prompt(self) -> str:
        """Create prompt for Gemini Vision detection"""
        return """
        Analyze this image and identify all Personally Identifiable Information (PII) including:
        - Names (first, last, full names)
        - Email addresses
        - Phone numbers
        - Social Security Numbers (SSN)
        - Credit card numbers
        - Addresses
        - Dates of birth
        - Passport numbers
        - Driver's license numbers
        - Aadhaar numbers
        - PAN numbers
        - Company names
        - Any other sensitive personal information
        
        For each PII found, provide:
        1. Type of PII
        2. Exact text found
        3. Approximate bounding box coordinates (x, y, width, height)
        4. Confidence level (0.0 to 1.0)
        
        Respond in JSON format with an array of detections.
        """
    
    def _parse_gemini_vision_response(self, response: str, image_path: str) -> List[DetectionResult]:
        """Parse Gemini Vision response and extract detections"""
        detections = []
        
        try:
            if response.strip().startswith('[') or response.strip().startswith('{'):
                json_start = response.find('[')
                json_end = response.rfind(']') + 1
                if json_start != -1 and json_end > json_start:
                    json_str = response[json_start:json_end]
                    data = json.loads(json_str)
                    
                    for item in data:
                        if isinstance(item, dict) and 'text' in item:
                            # Extract coordinates if available
                            coords = None
                            if 'bbox' in item:
                                bbox = item['bbox']
                                coords = {
                                    'x': bbox.get('x', 0),
                                    'y': bbox.get('y', 0),
                                    'width': bbox.get('width', 100),
                                    'height': bbox.get('height', 20)
                                }
                            
                            detections.append(DetectionResult(
                                type=item.get('type', 'unknown'),
                                text=item['text'],
                                start=0,  # Not applicable for image coordinates
                                end=len(item['text']),
                                confidence=float(item.get('confidence', 0.8)),
                                method='gemini_vision',
                                category='ai',
                                coordinates=coords
                            ))
        except Exception as e:
            logger.error(f"Error parsing Gemini vision response: {e}")
        
        return detections
    
    def _create_detection_prompt(self, text: str) -> str:
        """Create prompt for Gemini AI detection"""
        return f"""
        Analyze the following text and identify all Personally Identifiable Information (PII) including:
        - Names (first, last, full names)
        - Email addresses
        - Phone numbers
        - Social Security Numbers (SSN)
        - Credit card numbers
        - Addresses
        - Dates of birth
        - Passport numbers
        - Driver's license numbers
        - Aadhaar numbers
        - PAN numbers
        - Company names
        - Any other sensitive personal information
        
        For each PII found, provide:
        1. Type of PII
        2. Exact text found
        3. Start position in text
        4. End position in text
        5. Confidence level (0.0 to 1.0)
        
        Text to analyze:
        {text}
        
        Respond in JSON format with an array of detections.
        """
    
    def _parse_gemini_response(self, response: str, original_text: str) -> List[DetectionResult]:
        """Parse Gemini AI response and extract detections"""
        detections = []
        
        try:
            if response.strip().startswith('[') or response.strip().startswith('{'):
                json_start = response.find('[')
                json_end = response.rfind(']') + 1
                if json_start != -1 and json_end > json_start:
                    json_str = response[json_start:json_end]
                    data = json.loads(json_str)
                    
                    for item in data:
                        if isinstance(item, dict) and 'text' in item:
                            start_pos = original_text.find(item['text'])
                            if start_pos != -1:
                                detections.append(DetectionResult(
                                    type=item.get('type', 'unknown'),
                                    text=item['text'],
                                    start=start_pos,
                                    end=start_pos + len(item['text']),
                                    confidence=float(item.get('confidence', 0.8)),
                                    method='gemini_ai',
                                    category='ai'
                                ))
        except Exception as e:
            logger.error(f"Error parsing Gemini response: {e}")
        
        return detections

class DetectionPipeline:
    """Main detection pipeline that combines multiple detectors"""
    
    def __init__(self, detectors: List[BaseDetector], confidence_threshold: float = 0.7):
        self.detectors = detectors
        self.confidence_threshold = confidence_threshold
        self.stats = ProcessingStats()
    
    def detect(self, text: str) -> Tuple[str, List[DetectionResult]]:
        """Run detection pipeline and return masked text with detections"""
        if not text:
            return text, []
        
        start_time = datetime.now()
        all_detections = []
        
        # Run all detectors
        for detector in self.detectors:
            detections = detector.detect(text)
            all_detections.extend(detections)
        
        # Filter false positives
        filtered_detections = self._filter_false_positives(text, all_detections)
        
        # Remove duplicates
        unique_detections = self._remove_duplicates(filtered_detections)
        unique_detections.sort(key=lambda x: x.start)
        
        # Apply confidence threshold
        high_confidence_detections = [
            d for d in unique_detections 
            if d.confidence >= self.confidence_threshold
        ]
        
        # Smart masking
        masked_text = self._smart_masking(text, high_confidence_detections)
        
        # Update statistics
        self.stats.total_detections = len(unique_detections)
        self.stats.high_confidence = len(high_confidence_detections)
        self.stats.processing_time = (datetime.now() - start_time).total_seconds()
        
        return masked_text, high_confidence_detections
    
    def _filter_false_positives(self, text: str, detections: List[DetectionResult]) -> List[DetectionResult]:
        """Filter out false positive detections"""
        filtered = []
        
        for detection in detections:
            should_keep = True
            
            # Get context
            context = self._get_context(text, detection.start, detection.end)
            
            # Filter business/technical contexts
            if detection.type in ['person', 'contextual_pii']:
                business_contexts = [
                    'company reported', 'corporation said', 'business earned',
                    'server performance', 'system status', 'database health'
                ]
                
                if any(ctx in context for ctx in business_contexts):
                    should_keep = False
            
            # Filter IP addresses in server contexts
            if detection.type == 'ip_address':
                server_contexts = ['server', 'database', 'system', 'network']
                if any(ctx in context for ctx in server_contexts):
                    should_keep = False
            
            if should_keep:
                filtered.append(detection)
            else:
                self.stats.false_positives_filtered += 1
        
        return filtered
    
    def _get_context(self, text: str, start: int, end: int, window: int = 50) -> str:
        """Get context around a detection"""
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        return text[context_start:context_end].lower()
    
    def _remove_duplicates(self, detections: List[DetectionResult]) -> List[DetectionResult]:
        """Remove duplicate detections"""
        if not detections:
            return []
        
        detections.sort(key=lambda x: x.start)
        unique_detections = []
        
        for detection in detections:
            overlaps = False
            for existing in unique_detections:
                if (detection.start < existing.end and detection.end > existing.start):
                    overlaps = True
                    if detection.confidence > existing.confidence:
                        unique_detections.remove(existing)
                        unique_detections.append(detection)
                    break
            
            if not overlaps:
                unique_detections.append(detection)
        
        return unique_detections
    
    def _smart_masking(self, text: str, detections: List[DetectionResult]) -> str:
        """Smart masking with context awareness"""
        masked_text = text
        
        for detection in sorted(detections, key=lambda x: x.start, reverse=True):
            pii_type = detection.type
            
            if pii_type == 'email':
                masked = '[EMAIL_MASKED]'
            elif pii_type in ['phone_indian', 'phone_international']:
                masked = '[PHONE_MASKED]'
            elif pii_type == 'aadhaar':
                masked = '[AADHAAR_MASKED]'
            elif pii_type == 'pan':
                masked = '[PAN_MASKED]'
            elif pii_type in ['person', 'contextual_pii']:
                masked = '[NAME_MASKED]'
            elif pii_type == 'org':
                masked = '[COMPANY_MASKED]'
            elif pii_type == 'address':
                masked = '[ADDRESS_MASKED]'
            else:
                masked = f'[{pii_type.upper()}_MASKED]'
            
            masked_text = masked_text[:detection.start] + masked + masked_text[detection.end:]
        
        return masked_text
    
    def get_stats(self) -> ProcessingStats:
        """Get processing statistics"""
        return self.stats

# Factory function for creating detection pipelines
def create_detection_pipeline(
    use_regex: bool = True,
    use_context: bool = True,
    use_ml: bool = True,
    use_ocr: bool = True,
    use_gemini: bool = False,
    gemini_api_key: str = None,
    confidence_threshold: float = 0.7
) -> DetectionPipeline:
    """Create a detection pipeline with specified detectors"""
    
    detectors = []
    
    if use_regex:
        detectors.append(RegexDetector(confidence_threshold=0.9))
    
    if use_context:
        detectors.append(ContextDetector(confidence_threshold=0.8))
    
    if use_ml:
        detectors.append(MLDetector(confidence_threshold=0.7))
    
    if use_ocr:
        detectors.append(OCRDetector(confidence_threshold=0.7))
    
    if use_gemini and gemini_api_key:
        detectors.append(GeminiDetector(gemini_api_key, confidence_threshold=0.8))
    
    return DetectionPipeline(detectors, confidence_threshold)
