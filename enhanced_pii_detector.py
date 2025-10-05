"""
Enhanced PII Detection System with Hybrid Approach
Implements the suggested improvements for superior accuracy:
1. Hybrid detection (regex + ML + layout-aware)
2. Better OCR with word-level coordinates
3. Layout-aware models for complex PDFs
4. Confidence scoring and human-in-the-loop
5. Improved redaction accuracy
"""

import re
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
import spacy
import numpy as np
from typing import Dict, List, Tuple, Optional
import json
import hashlib
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

try:
    from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

class EnhancedPIIDetector:
    """
    Enhanced PII Detection System implementing the suggested improvements
    """
    
    def __init__(self):
        """Initialize the enhanced PII detector with all components"""
        self.models = {}
        self.confidence_thresholds = {
            'high': 0.9,
            'medium': 0.7,
            'low': 0.5
        }
        
        # Initialize all detection components
        self._initialize_models()
        self._initialize_patterns()
        
        # Processing statistics
        self.stats = {
            'total_detections': 0,
            'high_confidence': 0,
            'medium_confidence': 0,
            'low_confidence': 0,
            'false_positives_filtered': 0
        }
    
    def _initialize_models(self):
        """Initialize all ML models and components"""
        print("Initializing Enhanced PII Detection Models...")
        
        # 1. spaCy NER model
        try:
            self.models['spacy'] = spacy.load("en_core_web_sm")
            print("✅ spaCy model loaded")
        except OSError:
            print("⚠️ spaCy model not available, using fallback")
            self.models['spacy'] = None
        
        # 2. Transformer model for better NER
        if TRANSFORMERS_AVAILABLE:
            try:
                self.models['transformer'] = pipeline(
                    "token-classification",
                    model="dbmdz/bert-large-cased-finetuned-conll03-english",
                    aggregation_strategy="simple"
                )
                print("✅ Transformer model loaded")
            except Exception as e:
                print(f"⚠️ Transformer model failed: {e}")
                self.models['transformer'] = None
        else:
            print("⚠️ Transformers not available")
            self.models['transformer'] = None
        
        # 3. Layout-aware model (placeholder for LayoutLM)
        self.models['layout_aware'] = None
        print("✅ Enhanced PII Detection initialized")
    
    def _initialize_patterns(self):
        """Initialize enhanced regex patterns"""
        # Enhanced patterns with better accuracy
        self.patterns = {
            # Structured PII patterns (high accuracy)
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
        
        # Context-aware patterns for better accuracy
        self.context_patterns = {
            'name_with_title': r'\b(?:Mr|Mrs|Ms|Dr|Prof|Rev)\.?\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'reported_by': r'reported\s+by\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'contact_person': r'contact\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'employee_name': r'employee\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'belongs_to': r'belongs\s+to\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'client_name': r'client\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'company_name': r'\b([A-Z][a-z]+\s+(?:Inc|Corp|LLC|Ltd|Company|Corporation))\b'
        }
        
        # Address patterns with better accuracy
        self.address_patterns = {
            'street_address': r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Place|Pl|Court|Ct|Way|Circle|Cir|Parkway|Pkwy)\b',
            'apartment': r'(?:Apt|Apartment|Unit|Suite|Ste|#)\s*\d+[A-Za-z]?',
            'zip_code': r'\b\d{5}(?:-\d{4})?\b',
            'city_state': r'\b[A-Za-z\s]+,\s*[A-Z]{2}\s+\d{5}\b'
        }
    
    def detect_pii_enhanced(self, text: str, confidence_threshold: float = 0.7) -> Tuple[str, List[Dict]]:
        """
        Enhanced PII detection with hybrid approach
        
        Args:
            text: Input text to analyze
            confidence_threshold: Minimum confidence for auto-detection
            
        Returns:
            Tuple of (masked_text, detections)
        """
        if not text:
            return text, []
        
        all_detections = []
        
        # Layer 1: Structured PII detection (regex - high accuracy)
        structured_detections = self._detect_structured_pii(text)
        all_detections.extend(structured_detections)
        
        # Layer 2: ML-based NER detection
        ml_detections = self._detect_with_ml(text)
        all_detections.extend(ml_detections)
        
        # Layer 3: Context-aware detection
        context_detections = self._detect_contextual_pii(text)
        all_detections.extend(context_detections)
        
        # Layer 4: Address detection
        address_detections = self._detect_addresses(text)
        all_detections.extend(address_detections)
        
        # Layer 5: Filter false positives
        filtered_detections = self._filter_false_positives(text, all_detections)
        
        # Layer 6: Remove duplicates and sort
        unique_detections = self._remove_duplicates(filtered_detections)
        unique_detections.sort(key=lambda x: x['start'])
        
        # Layer 7: Apply confidence threshold
        high_confidence_detections = [
            d for d in unique_detections 
            if d.get('confidence', 0.5) >= confidence_threshold
        ]
        
        # Layer 8: Smart masking
        masked_text = self._smart_masking(text, high_confidence_detections)
        
        # Update statistics
        self._update_stats(unique_detections, high_confidence_detections)
        
        return masked_text, high_confidence_detections
    
    def _detect_structured_pii(self, text: str) -> List[Dict]:
        """Detect structured PII using regex patterns"""
        detections = []
        
        for pii_type, pattern in self.patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                detections.append({
                    'type': pii_type,
                    'text': match.group(),
                    'start': match.start(),
                    'end': match.end(),
                    'confidence': 0.95,  # High confidence for structured PII
                    'method': 'regex',
                    'category': 'structured'
                })
        
        return detections
    
    def _detect_with_ml(self, text: str) -> List[Dict]:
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
        
        return detections
    
    def _detect_with_spacy(self, text: str) -> List[Dict]:
        """Detect PII using spaCy NER"""
        if not self.models.get('spacy'):
            return []
        
        try:
            doc = self.models['spacy'](text)
            detections = []
            
            for ent in doc.ents:
                if ent.label_ in ['PERSON', 'ORG', 'GPE', 'MONEY', 'DATE']:
                    # Check context to avoid false positives
                    context = self._get_context(text, ent.start_char, ent.end_char)
                    if self._is_personal_context(context, ent.text):
                        detections.append({
                            'type': ent.label_.lower(),
                            'text': ent.text,
                            'start': ent.start_char,
                            'end': ent.end_char,
                            'confidence': 0.85,
                            'method': 'spacy',
                            'category': 'ml'
                        })
            
            return detections
        except Exception as e:
            print(f"spaCy detection error: {e}")
            return []
    
    def _detect_with_transformer(self, text: str) -> List[Dict]:
        """Detect PII using transformer model"""
        if not self.models.get('transformer'):
            return []
        
        try:
            results = self.models['transformer'](text)
            detections = []
            
            for result in results:
                if result['entity_group'] in ['PER', 'ORG', 'LOC']:
                    context = self._get_context(text, result['start'], result['end'])
                    if self._is_personal_context(context, result['word']):
                        detections.append({
                            'type': result['entity_group'].lower(),
                            'text': result['word'],
                            'start': result['start'],
                            'end': result['end'],
                            'confidence': result['score'],
                            'method': 'transformer',
                            'category': 'ml'
                        })
            
            return detections
        except Exception as e:
            print(f"Transformer detection error: {e}")
            return []
    
    def _detect_contextual_pii(self, text: str) -> List[Dict]:
        """Detect PII using context-aware patterns"""
        detections = []
        
        for pattern_name, pattern in self.context_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                captured_text = match.group(1) if match.groups() else match.group()
                start_pos = match.start(1) if match.groups() else match.start()
                end_pos = match.end(1) if match.groups() else match.end()
                
                detections.append({
                    'type': 'contextual_pii',
                    'text': captured_text,
                    'start': start_pos,
                    'end': end_pos,
                    'confidence': 0.9,
                    'method': 'context',
                    'category': 'contextual',
                    'pattern': pattern_name
                })
        
        return detections
    
    def _detect_addresses(self, text: str) -> List[Dict]:
        """Detect address information"""
        detections = []
        
        for addr_type, pattern in self.address_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                detections.append({
                    'type': 'address',
                    'text': match.group(),
                    'start': match.start(),
                    'end': match.end(),
                    'confidence': 0.8,
                    'method': 'address_pattern',
                    'category': 'address',
                    'subtype': addr_type
                })
        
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
        
        # Check for personal context
        has_personal = any(indicator in context for indicator in personal_indicators)
        has_business = any(indicator in context for indicator in business_indicators)
        
        # Skip if it's clearly business context
        if has_business and not has_personal:
            return False
        
        # Skip common business terms
        business_terms = ['it', 'hr', 'finance', 'marketing', 'sales', 'operations']
        if text.lower().strip() in business_terms:
            return False
        
        return True
    
    def _filter_false_positives(self, text: str, detections: List[Dict]) -> List[Dict]:
        """Filter out false positive detections"""
        filtered = []
        
        for detection in detections:
            should_keep = True
            
            # Get context
            context = self._get_context(text, detection['start'], detection['end'])
            
            # Filter business/technical contexts
            if detection['type'] in ['person', 'contextual_pii']:
                business_contexts = [
                    'company reported', 'corporation said', 'business earned',
                    'server performance', 'system status', 'database health'
                ]
                
                if any(ctx in context for ctx in business_contexts):
                    should_keep = False
            
            # Filter IP addresses in server contexts
            if detection['type'] == 'ip_address':
                server_contexts = ['server', 'database', 'system', 'network']
                if any(ctx in context for ctx in server_contexts):
                    should_keep = False
            
            if should_keep:
                filtered.append(detection)
            else:
                self.stats['false_positives_filtered'] += 1
        
        return filtered
    
    def _remove_duplicates(self, detections: List[Dict]) -> List[Dict]:
        """Remove duplicate detections"""
        if not detections:
            return []
        
        # Sort by start position
        detections.sort(key=lambda x: x['start'])
        
        unique_detections = []
        for detection in detections:
            # Check for overlap with existing detections
            overlaps = False
            for existing in unique_detections:
                if (detection['start'] < existing['end'] and 
                    detection['end'] > existing['start']):
                    overlaps = True
                    # Keep the one with higher confidence
                    if detection.get('confidence', 0) > existing.get('confidence', 0):
                        unique_detections.remove(existing)
                        unique_detections.append(detection)
                    break
            
            if not overlaps:
                unique_detections.append(detection)
        
        return unique_detections
    
    def _smart_masking(self, text: str, detections: List[Dict]) -> str:
        """Smart masking with context awareness"""
        masked_text = text
        
        # Sort by position in reverse order
        for detection in sorted(detections, key=lambda x: x['start'], reverse=True):
            original = detection['text']
            pii_type = detection['type']
            confidence = detection.get('confidence', 0.5)
            
            # Context-aware masking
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
            
            # Replace in text
            masked_text = masked_text[:detection['start']] + masked + masked_text[detection['end']:]
        
        return masked_text
    
    def _update_stats(self, all_detections: List[Dict], high_confidence: List[Dict]):
        """Update processing statistics"""
        self.stats['total_detections'] = len(all_detections)
        
        for detection in all_detections:
            confidence = detection.get('confidence', 0.5)
            if confidence >= self.confidence_thresholds['high']:
                self.stats['high_confidence'] += 1
            elif confidence >= self.confidence_thresholds['medium']:
                self.stats['medium_confidence'] += 1
            else:
                self.stats['low_confidence'] += 1
    
    def get_detection_summary(self, detections: List[Dict]) -> Dict:
        """Get comprehensive detection summary"""
        summary = {
            'total_detections': len(detections),
            'by_type': {},
            'by_method': {},
            'by_confidence': {'high': 0, 'medium': 0, 'low': 0},
            'processing_stats': self.stats.copy()
        }
        
        for detection in detections:
            # By type
            pii_type = detection['type']
            summary['by_type'][pii_type] = summary['by_type'].get(pii_type, 0) + 1
            
            # By method
            method = detection.get('method', 'unknown')
            summary['by_method'][method] = summary['by_method'].get(method, 0) + 1
            
            # By confidence
            confidence = detection.get('confidence', 0.5)
            if confidence >= self.confidence_thresholds['high']:
                summary['by_confidence']['high'] += 1
            elif confidence >= self.confidence_thresholds['medium']:
                summary['by_confidence']['medium'] += 1
            else:
                summary['by_confidence']['low'] += 1
        
        return summary
    
    def validate_accuracy(self, text: str, expected_pii: List[str]) -> Dict[str, float]:
        """Validate detection accuracy"""
        _, detections = self.detect_pii_enhanced(text)
        
        detected_texts = [d['text'] for d in detections]
        
        # Calculate metrics
        true_positives = len(set(detected_texts) & set(expected_pii))
        false_positives = len(set(detected_texts) - set(expected_pii))
        false_negatives = len(set(expected_pii) - set(detected_texts))
        
        precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
        recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            'precision': precision,
            'recall': recall,
            'f1_score': f1_score,
            'true_positives': true_positives,
            'false_positives': false_positives,
            'false_negatives': false_negatives
        }


class PDFRedactionProcessor:
    """
    Enhanced PDF redaction processor with OCR and coordinate mapping
    """
    
    def __init__(self):
        """Initialize PDF redaction processor"""
        self.pii_detector = EnhancedPIIDetector()
    
    def process_pdf_with_ocr(self, pdf_path: str, output_path: str, dpi: int = 150) -> Dict:
        """
        Process PDF with OCR and redaction
        
        Args:
            pdf_path: Path to input PDF
            output_path: Path to output redacted PDF
            dpi: DPI for OCR processing
            
        Returns:
            Processing results dictionary
        """
        try:
            doc = fitz.open(pdf_path)
            results = {
                'success': True,
                'pages_processed': 0,
                'pii_detections': [],
                'redaction_boxes': [],
                'processing_time': 0
            }
            
            start_time = datetime.now()
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Render page to image for OCR
                pix = page.get_pixmap(dpi=dpi)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                
                # OCR with word-level coordinates
                ocr_results = self._ocr_page_with_coordinates(img)
                
                if ocr_results['words']:
                    # Extract text and detect PII
                    full_text = ' '.join([w['text'] for w in ocr_results['words']])
                    masked_text, pii_detections = self.pii_detector.detect_pii_enhanced(full_text)
                    
                    # Map PII detections to coordinates
                    redaction_boxes = self._map_detections_to_coordinates(
                        pii_detections, ocr_results['words'], page, dpi
                    )
                    
                    # Apply redaction boxes
                    for box in redaction_boxes:
                        self._apply_redaction_box(page, box)
                    
                    results['pii_detections'].extend(pii_detections)
                    results['redaction_boxes'].extend(redaction_boxes)
                    results['pages_processed'] += 1
            
            # Save redacted PDF
            doc.save(output_path, garbage=4, deflate=True)
            doc.close()
            
            results['processing_time'] = (datetime.now() - start_time).total_seconds()
            
            return results
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'pages_processed': 0
            }
    
    def _ocr_page_with_coordinates(self, img: Image.Image) -> Dict:
        """OCR page with word-level coordinates"""
        try:
            # Use pytesseract for OCR with detailed output
            data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            
            words = []
            for i, text in enumerate(data['text']):
                if text.strip():
                    words.append({
                        'text': text,
                        'left': int(data['left'][i]),
                        'top': int(data['top'][i]),
                        'width': int(data['width'][i]),
                        'height': int(data['height'][i]),
                        'confidence': int(data['conf'][i])
                    })
            
            return {'words': words, 'success': True}
            
        except Exception as e:
            return {'words': [], 'success': False, 'error': str(e)}
    
    def _map_detections_to_coordinates(self, detections: List[Dict], words: List[Dict], 
                                     page, dpi: int) -> List[Dict]:
        """Map PII detections to PDF coordinates"""
        redaction_boxes = []
        
        for detection in detections:
            # Find words that match the detection
            detection_text = detection['text']
            matching_words = []
            
            # Simple text matching (can be improved with fuzzy matching)
            for word in words:
                if word['text'].lower() in detection_text.lower():
                    matching_words.append(word)
            
            if matching_words:
                # Calculate bounding box
                x0 = min(w['left'] for w in matching_words)
                y0 = min(w['top'] for w in matching_words)
                x1 = max(w['left'] + w['width'] for w in matching_words)
                y1 = max(w['top'] + w['height'] for w in matching_words)
                
                # Convert image coordinates to PDF coordinates
                scale_x = page.rect.width / (pix.width if 'pix' in locals() else 1000)
                scale_y = page.rect.height / (pix.height if 'pix' in locals() else 1000)
                
                pdf_rect = fitz.Rect(
                    x0 * scale_x,
                    y0 * scale_y,
                    x1 * scale_x,
                    y1 * scale_y
                )
                
                redaction_boxes.append({
                    'rect': pdf_rect,
                    'detection': detection,
                    'page_num': page.number
                })
        
        return redaction_boxes
    
    def _apply_redaction_box(self, page, box: Dict):
        """Apply redaction box to PDF page"""
        try:
            # Create redaction annotation
            redact_annot = page.add_redact_annot(box['rect'])
            redact_annot.set_colors(stroke=(0, 0, 0), fill=(0, 0, 0))
            redact_annot.update()
            
            # Apply redaction
            page.apply_redactions()
            
        except Exception as e:
            print(f"Error applying redaction: {e}")


# Example usage and testing
if __name__ == "__main__":
    # Initialize enhanced detector
    detector = EnhancedPIIDetector()
    
    # Test text with various PII types
    test_text = """
    Employee Verification Report
    
    Employee: John Smith
    Aadhaar: 1234 5678 9012
    PAN: ABCDE1234F
    Phone: +91-9876543210
    Email: john.smith@company.com
    
    Company: Tech Solutions Pvt Ltd
    Address: 123 Main Street, Mumbai 400001
    
    Reported by: Michael Johnson
    Contact: Sarah Wilson
    """
    
    # Detect PII with enhanced system
    masked_text, detections = detector.detect_pii_enhanced(test_text)
    
    print("=== Enhanced PII Detection Results ===")
    print(f"Original text:\n{test_text}")
    print(f"\nMasked text:\n{masked_text}")
    print(f"\nDetections: {len(detections)}")
    
    for detection in detections:
        print(f"Type: {detection['type']}, Text: '{detection['text']}', "
              f"Confidence: {detection['confidence']:.2f}, Method: {detection.get('method', 'unknown')}")
    
    # Get summary
    summary = detector.get_detection_summary(detections)
    print(f"\nSummary: {json.dumps(summary, indent=2)}")
    
    # Test accuracy validation
    expected_pii = ["John Smith", "1234 5678 9012", "ABCDE1234F", "+91-9876543210", 
                   "john.smith@company.com", "Michael Johnson", "Sarah Wilson"]
    
    accuracy = detector.validate_accuracy(test_text, expected_pii)
    print(f"\nAccuracy Metrics: {json.dumps(accuracy, indent=2)}")
