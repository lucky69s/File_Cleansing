"""
Advanced ML-based PII Detection System for VIT Enterprise Security
Uses transformers, NER, and ensemble methods for superior PII detection
"""

import re
import json
import numpy as np
from typing import Dict, List, Tuple, Optional
import spacy
from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
import torch
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import pickle
import warnings
warnings.filterwarnings("ignore")

class MLPIIDetector:
    def __init__(self):
        """Initialize ML-based PII detector with multiple models"""
        self.models = {}
        self.vectorizer = None
        self.ensemble_weights = {
            'transformer': 0.4,
            'spacy_ner': 0.3,
            'custom_ml': 0.3
        }
        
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
        """Initialize all ML models"""
        try:
            # 1. Transformer-based NER for PII
            print("Loading transformer model...")
            self.models['transformer'] = pipeline(
                "token-classification",
                model="dbmdz/bert-large-cased-finetuned-conll03-english",
                aggregation_strategy="simple"
            )
            print("✅ Transformer model loaded")
        except Exception as e:
            print(f"⚠️ Transformer model failed: {e}")
            self.models['transformer'] = None
        
        try:
            # 2. spaCy NER
            print("Loading spaCy model...")
            self.models['spacy'] = spacy.load("en_core_web_sm")
            print("✅ spaCy model loaded")
        except Exception as e:
            print(f"⚠️ spaCy model failed: {e}")
            self.models['spacy'] = None
        
        try:
            # 3. Custom ML model for Indian PII
            self._initialize_custom_ml_model()
            print("✅ Custom ML model initialized")
        except Exception as e:
            print(f"⚠️ Custom ML model failed: {e}")
            self.models['custom_ml'] = None
    
    def _initialize_custom_ml_model(self):
        """Initialize custom ML model for Indian PII detection"""
        # This would be trained on Indian PII data
        # For now, we'll create a placeholder
        self.models['custom_ml'] = {
            'vectorizer': TfidfVectorizer(max_features=1000, ngram_range=(1, 3)),
            'classifier': RandomForestClassifier(n_estimators=100, random_state=42)
        }
    
    def detect_pii_ml_enhanced(self, text: str) -> Tuple[str, List[Dict]]:
        """Enhanced ML-based PII detection"""
        if not text:
            return text, []
        
        all_detections = []
        
        # 1. Transformer-based detection
        if self.models.get('transformer'):
            transformer_detections = self._detect_with_transformer(text)
            all_detections.extend(transformer_detections)
        
        # 2. spaCy NER detection
        if self.models.get('spacy'):
            spacy_detections = self._detect_with_spacy(text)
            all_detections.extend(spacy_detections)
        
        # 3. Context-aware pattern detection
        context_detections = self._detect_contextual_pii(text)
        all_detections.extend(context_detections)
        
        # 4. Custom ML detection
        if self.models.get('custom_ml'):
            ml_detections = self._detect_with_custom_ml(text)
            all_detections.extend(ml_detections)
        
        # 5. Ensemble voting and confidence scoring
        final_detections = self._ensemble_voting(all_detections)
        
        # 6. Smart masking
        masked_text = self._smart_ml_masking(text, final_detections)
        
        return masked_text, final_detections
    
    def _detect_with_transformer(self, text: str) -> List[Dict]:
        """Detect PII using transformer model"""
        if not self.models.get('transformer'):
            return []
        
        try:
            results = self.models['transformer'](text)
            detections = []
            
            for result in results:
                if result['entity_group'] in ['PER', 'ORG', 'LOC']:  # Person, Organization, Location
                    detections.append({
                        'type': result['entity_group'].lower(),
                        'text': result['word'],
                        'start': result['start'],
                        'end': result['end'],
                        'confidence': result['score'],
                        'method': 'transformer'
                    })
            
            return detections
        except Exception as e:
            print(f"Transformer detection error: {e}")
            return []
    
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
            # This would use a trained model
            # For now, return empty list
            return []
        except Exception as e:
            print(f"Custom ML detection error: {e}")
            return []
    
    def _ensemble_voting(self, detections: List[Dict]) -> List[Dict]:
        """Use ensemble voting to combine multiple detection methods"""
        if not detections:
            return []
        
        # Group detections by position
        position_groups = {}
        for detection in detections:
            key = f"{detection['start']}-{detection['end']}"
            if key not in position_groups:
                position_groups[key] = []
            position_groups[key].append(detection)
        
        final_detections = []
        for position, group in position_groups.items():
            if len(group) == 1:
                # Single detection
                final_detections.append(group[0])
            else:
                # Multiple detections - use ensemble voting
                best_detection = self._vote_on_detections(group)
                final_detections.append(best_detection)
        
        return final_detections
    
    def _vote_on_detections(self, detections: List[Dict]) -> Dict:
        """Vote on multiple detections for the same position"""
        # Weight by method confidence
        method_weights = {
            'transformer': 0.4,
            'spacy': 0.3,
            'context': 0.3,
            'custom_ml': 0.2
        }
        
        weighted_scores = {}
        for detection in detections:
            method = detection.get('method', 'unknown')
            weight = method_weights.get(method, 0.1)
            score = detection.get('confidence', 0.5) * weight
            
            if detection['type'] not in weighted_scores:
                weighted_scores[detection['type']] = 0
            weighted_scores[detection['type']] += score
        
        # Get the type with highest weighted score
        best_type = max(weighted_scores.items(), key=lambda x: x[1])[0]
        
        # Return the detection with the best type
        for detection in detections:
            if detection['type'] == best_type:
                # Boost confidence based on ensemble agreement
                agreement_boost = len(detections) / 3.0  # Max boost of 1.0
                detection['confidence'] = min(0.99, detection['confidence'] + agreement_boost * 0.1)
                detection['ensemble_agreement'] = len(detections)
                return detection
        
        # Fallback to first detection
        return detections[0]
    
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
            'confidence_distribution': {'high': 0, 'medium': 0, 'low': 0},
            'ensemble_agreements': 0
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
            
            # Ensemble agreements
            if 'ensemble_agreement' in detection:
                summary['ensemble_agreements'] += 1
        
        return summary
    
    def train_custom_model(self, training_data: List[Dict]):
        """Train custom ML model on Indian PII data"""
        # This would implement actual training
        # For now, it's a placeholder
        print("Custom model training would be implemented here")
        pass

# Example usage and testing
if __name__ == "__main__":
    # Initialize ML detector
    detector = MLPIIDetector()
    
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
