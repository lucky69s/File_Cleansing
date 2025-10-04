"""
Simplified ML-based PII Detection System
Uses scikit-learn and spaCy for PII detection without heavy transformers
"""

import re
import json
import numpy as np
from typing import Dict, List, Tuple, Optional
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
import pickle
import warnings
warnings.filterwarnings("ignore")

class SimplifiedMLDetector:
    def __init__(self):
        """Initialize simplified ML detector"""
        self.models = {}
        self.vectorizer = None
        self.classifier = None
        
        # Initialize models
        self._initialize_models()
        
        # Enhanced patterns for context
        self.context_patterns = {
            'aadhaar_context': [
                r'aadhaar\s+(?:number|id|card)\s*:?\s*(\d{4}[-\s]?\d{4}[-\s]?\d{4})',
                r'uid\s+(?:number|id)\s*:?\s*(\d{4}[-\s]?\d{4}[-\s]?\d{4})',
                r'identity\s+(?:number|id)\s*:?\s*(\d{4}[-\s]?\d{4}[-\s]?\d{4})'
            ],
            'pan_context': [
                r'pan\s+(?:number|id|card)\s*:?\s*([A-Z]{5}[0-9]{4}[A-Z]{1})',
                r'permanent\s+account\s+number\s*:?\s*([A-Z]{5}[0-9]{4}[A-Z]{1})'
            ],
            'phone_context': [
                r'phone\s+(?:number|id)\s*:?\s*(\+?91[-.\s]?\d{10})',
                r'mobile\s+(?:number|id)\s*:?\s*(\+?91[-.\s]?\d{10})',
                r'contact\s+(?:number|id)\s*:?\s*(\+?91[-.\s]?\d{10})'
            ]
        }
    
    def _initialize_models(self):
        """Initialize ML models"""
        try:
            # spaCy NER
            print("Loading spaCy model...")
            self.models['spacy'] = spacy.load("en_core_web_sm")
            print("✅ spaCy model loaded")
        except Exception as e:
            print(f"⚠️ spaCy model failed: {e}")
            self.models['spacy'] = None
        
        # Load custom ML model if available
        try:
            self._load_custom_model()
            print("✅ Custom ML model loaded")
        except Exception as e:
            print(f"⚠️ Custom ML model not available: {e}")
            self.models['custom_ml'] = None
    
    def _load_custom_model(self):
        """Load custom ML model"""
        try:
            with open('pii_ml_model.pkl', 'rb') as f:
                model_data = pickle.load(f)
            
            self.vectorizer = model_data['vectorizer']
            self.classifier = model_data['classifier']
            self.models['custom_ml'] = True
        except FileNotFoundError:
            self.models['custom_ml'] = None
    
    def detect_pii_ml_enhanced(self, text: str) -> Tuple[str, List[Dict]]:
        """Enhanced ML-based PII detection"""
        if not text:
            return text, []
        
        all_detections = []
        
        # 1. spaCy NER detection
        if self.models.get('spacy'):
            spacy_detections = self._detect_with_spacy(text)
            all_detections.extend(spacy_detections)
        
        # 2. Context-aware pattern detection
        context_detections = self._detect_contextual_pii(text)
        all_detections.extend(context_detections)
        
        # 3. Custom ML detection
        if self.models.get('custom_ml'):
            ml_detections = self._detect_with_custom_ml(text)
            all_detections.extend(ml_detections)
        
        # 4. Basic regex patterns as fallback
        regex_detections = self._detect_with_regex(text)
        all_detections.extend(regex_detections)
        
        # 5. Remove duplicates and sort by position
        unique_detections = self._remove_duplicates(all_detections)
        unique_detections.sort(key=lambda x: x['start'])
        
        # 6. Smart masking
        masked_text = self._smart_ml_masking(text, unique_detections)
        
        return masked_text, unique_detections
    
    def _detect_with_spacy(self, text: str) -> List[Dict]:
        """Detect PII using spaCy NER"""
        if not self.models.get('spacy'):
            return []
        
        try:
            doc = self.models['spacy'](text)
            detections = []
            
            for ent in doc.ents:
                if ent.label_ in ['PERSON', 'ORG', 'GPE', 'MONEY', 'DATE']:
                    detections.append({
                        'type': ent.label_.lower(),
                        'text': ent.text,
                        'start': ent.start_char,
                        'end': ent.end_char,
                        'confidence': 0.85,
                        'method': 'spacy'
                    })
            
            return detections
        except Exception as e:
            print(f"spaCy detection error: {e}")
            return []
    
    def _detect_contextual_pii(self, text: str) -> List[Dict]:
        """Detect PII using context-aware patterns"""
        detections = []
        
        for pattern_type, patterns in self.context_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    captured_text = match.group(1) if match.groups() else match.group()
                    
                    # Determine PII type from pattern
                    if 'aadhaar' in pattern_type:
                        pii_type = 'aadhaar'
                    elif 'pan' in pattern_type:
                        pii_type = 'pan'
                    elif 'phone' in pattern_type:
                        pii_type = 'phone'
                    else:
                        pii_type = 'contextual_pii'
                    
                    detections.append({
                        'type': pii_type,
                        'text': captured_text,
                        'start': match.start(),
                        'end': match.end(),
                        'confidence': 0.95,  # High confidence for context-aware
                        'method': 'context'
                    })
        
        return detections
    
    def _detect_with_custom_ml(self, text: str) -> List[Dict]:
        """Detect PII using custom ML model"""
        if not self.models.get('custom_ml'):
            return []
        
        try:
            # Vectorize text
            X = self.vectorizer.transform([text])
            
            # Predict
            prediction = self.classifier.predict(X)[0]
            probability = self.classifier.predict_proba(X)[0][1]
            
            if prediction and probability > 0.5:
                # If ML model predicts PII, use regex to find specific instances
                return self._find_specific_pii(text)
            
            return []
        except Exception as e:
            print(f"Custom ML detection error: {e}")
            return []
    
    def _find_specific_pii(self, text: str) -> List[Dict]:
        """Find specific PII instances in text"""
        detections = []
        
        # Aadhaar patterns
        aadhaar_patterns = [
            r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            r'\b\d{12}\b'
        ]
        
        for pattern in aadhaar_patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                detections.append({
                    'type': 'aadhaar',
                    'text': match.group(),
                    'start': match.start(),
                    'end': match.end(),
                    'confidence': 0.9,
                    'method': 'ml_enhanced'
                })
        
        # PAN patterns
        pan_pattern = r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b'
        matches = re.finditer(pan_pattern, text)
        for match in matches:
            detections.append({
                'type': 'pan',
                'text': match.group(),
                'start': match.start(),
                'end': match.end(),
                'confidence': 0.9,
                'method': 'ml_enhanced'
            })
        
        # Phone patterns
        phone_pattern = r'\b\+?91[-.\s]?\d{10}\b'
        matches = re.finditer(phone_pattern, text)
        for match in matches:
            detections.append({
                'type': 'phone',
                'text': match.group(),
                'start': match.start(),
                'end': match.end(),
                'confidence': 0.9,
                'method': 'ml_enhanced'
            })
        
        return detections
    
    def _detect_with_regex(self, text: str) -> List[Dict]:
        """Detect PII using regex patterns as fallback"""
        patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b\+?91[-.\s]?\d{10}\b',
            'aadhaar': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'pan': r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b'
        }
        
        detections = []
        for pii_type, pattern in patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                detections.append({
                    'type': pii_type,
                    'text': match.group(),
                    'start': match.start(),
                    'end': match.end(),
                    'confidence': 0.8,
                    'method': 'regex'
                })
        
        return detections
    
    def _remove_duplicates(self, detections: List[Dict]) -> List[Dict]:
        """Remove duplicate detections based on position overlap"""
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
                    break
            
            if not overlaps:
                unique_detections.append(detection)
        
        return unique_detections
    
    def _smart_ml_masking(self, text: str, detections: List[Dict]) -> str:
        """Smart masking with ML-enhanced context awareness"""
        masked_text = text
        
        # Sort by position in reverse order
        for detection in sorted(detections, key=lambda x: x['start'], reverse=True):
            original = detection['text']
            pii_type = detection['type']
            confidence = detection.get('confidence', 0.5)
            
            # ML-enhanced masking based on confidence and type
            if confidence > 0.9:
                # High confidence - use specific masking
                if pii_type == 'aadhaar':
                    masked = '[AADHAAR_MASKED]'
                elif pii_type == 'pan':
                    masked = '[PAN_MASKED]'
                elif pii_type == 'phone':
                    masked = '[PHONE_MASKED]'
                elif pii_type == 'email':
                    masked = '[EMAIL_MASKED]'
                elif pii_type == 'person':
                    masked = '[NAME_MASKED]'
                elif pii_type == 'org':
                    masked = '[COMPANY_MASKED]'
                else:
                    masked = f'[{pii_type.upper()}_MASKED]'
            else:
                # Lower confidence - use generic masking
                masked = '[PII_MASKED]'
            
            # Replace in text
            masked_text = masked_text[:detection['start']] + masked + masked_text[detection['end']:]
        
        return masked_text
    
    def get_ml_detection_summary(self, detections: List[Dict]) -> Dict:
        """Get comprehensive ML detection summary"""
        summary = {
            'total_detections': len(detections),
            'by_type': {},
            'by_method': {},
            'confidence_distribution': {'high': 0, 'medium': 0, 'low': 0}
        }
        
        for detection in detections:
            # By type
            pii_type = detection['type']
            summary['by_type'][pii_type] = summary['by_type'].get(pii_type, 0) + 1
            
            # By method
            method = detection.get('method', 'unknown')
            summary['by_method'][method] = summary['by_method'].get(method, 0) + 1
            
            # Confidence distribution
            confidence = detection.get('confidence', 0.5)
            if confidence > 0.8:
                summary['confidence_distribution']['high'] += 1
            elif confidence > 0.6:
                summary['confidence_distribution']['medium'] += 1
            else:
                summary['confidence_distribution']['low'] += 1
        
        return summary

# Example usage and testing
if __name__ == "__main__":
    # Initialize ML detector
    detector = SimplifiedMLDetector()
    
    # Test text with various PII types
    test_text = """
    Employee Verification Form
    
    Name: Rajesh Kumar
    Aadhaar Number: 1234 5678 9012
    PAN Number: ABCDE1234F
    Phone: +91-9876543210
    Email: rajesh.kumar@company.com
    
    Company: Tech Solutions Pvt Ltd
    Address: 123 Main Street, Mumbai
    """
    
    # Detect PII using ML
    masked_text, detections = detector.detect_pii_ml_enhanced(test_text)
    
    print("=== ML-Enhanced PII Detection ===")
    print(f"Original text: {test_text}")
    print(f"Masked text: {masked_text}")
    print(f"Detections: {len(detections)}")
    
    for detection in detections:
        print(f"Type: {detection['type']}, Text: {detection['text']}, "
              f"Confidence: {detection['confidence']:.2f}, Method: {detection.get('method', 'unknown')}")
    
    # Get summary
    summary = detector.get_ml_detection_summary(detections)
    print(f"\nSummary: {summary}")
