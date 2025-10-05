"""
LLM-Enhanced PII Detection System
Integrates Large Language Models for superior PII detection and content analysis
"""

import re
import json
import hashlib
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

# Try to import LLM libraries
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False

class LLMEnhancedPIIDetector:
    """
    LLM-Enhanced PII Detection System
    Combines traditional regex/ML with LLM capabilities for superior accuracy
    """
    
    def __init__(self, openai_api_key: str = None, model_name: str = "gpt-3.5-turbo"):
        """Initialize the LLM-enhanced PII detector"""
        self.openai_api_key = openai_api_key
        self.model_name = model_name
        
        # Initialize traditional components
        self._initialize_traditional_components()
        
        # Initialize LLM components
        self._initialize_llm_components()
        
        # Processing statistics
        self.stats = {
            'total_detections': 0,
            'llm_detections': 0,
            'traditional_detections': 0,
            'high_confidence': 0,
            'processing_time': 0
        }
    
    def _initialize_traditional_components(self):
        """Initialize traditional PII detection components"""
        # Enhanced regex patterns
        self.patterns = {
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
        
        # Context-aware patterns
        self.context_patterns = {
            'name_with_title': r'\b(?:Mr|Mrs|Ms|Dr|Prof|Rev)\.?\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'reported_by': r'reported\s+by\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'contact_person': r'contact\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'employee_name': r'employee\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'belongs_to': r'belongs\s+to\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'client_name': r'client\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'company_name': r'\b([A-Z][a-z]+\s+(?:Inc|Corp|LLC|Ltd|Company|Corporation))\b'
        }
        
        # Address patterns
        self.address_patterns = {
            'street_address': r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Place|Pl|Court|Ct|Way|Circle|Cir|Parkway|Pkwy)\b',
            'apartment': r'(?:Apt|Apartment|Unit|Suite|Ste|#)\s*\d+[A-Za-z]?',
            'zip_code': r'\b\d{5}(?:-\d{4})?\b',
            'city_state': r'\b[A-Za-z\s]+,\s*[A-Z]{2}\s+\d{5}\b'
        }
        
        # Initialize spaCy if available
        if SPACY_AVAILABLE:
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                self.nlp = None
        else:
            self.nlp = None
    
    def _initialize_llm_components(self):
        """Initialize LLM components"""
        if OPENAI_AVAILABLE and self.openai_api_key:
            openai.api_key = self.openai_api_key
            self.openai_available = True
        else:
            self.openai_available = False
        
        # Initialize transformer models if available
        if TRANSFORMERS_AVAILABLE:
            try:
                self.ner_pipeline = pipeline(
                    "token-classification",
                    model="dbmdz/bert-large-cased-finetuned-conll03-english",
                    aggregation_strategy="simple"
                )
            except Exception as e:
                print(f"⚠️ Transformer model failed to load: {e}")
                self.ner_pipeline = None
        else:
            self.ner_pipeline = None
    
    def detect_pii_with_llm(self, text: str, confidence_threshold: float = 0.7) -> Tuple[str, List[Dict]]:
        """
        Enhanced PII detection using LLM and traditional methods
        
        Args:
            text: Input text to analyze
            confidence_threshold: Minimum confidence for auto-detection
            
        Returns:
            Tuple of (masked_text, detections)
        """
        if not text:
            return text, []
        
        start_time = datetime.now()
        all_detections = []
        
        # Layer 1: Traditional regex detection
        traditional_detections = self._detect_with_traditional_methods(text)
        all_detections.extend(traditional_detections)
        self.stats['traditional_detections'] += len(traditional_detections)
        
        # Layer 2: LLM-based detection
        if self.openai_available:
            llm_detections = self._detect_with_llm(text)
            all_detections.extend(llm_detections)
            self.stats['llm_detections'] += len(llm_detections)
        
        # Layer 3: Transformer-based NER
        if self.ner_pipeline:
            transformer_detections = self._detect_with_transformer(text)
            all_detections.extend(transformer_detections)
        
        # Layer 4: Context-aware detection
        context_detections = self._detect_contextual_pii(text)
        all_detections.extend(context_detections)
        
        # Layer 5: Address detection
        address_detections = self._detect_addresses(text)
        all_detections.extend(address_detections)
        
        # Layer 6: Filter false positives
        filtered_detections = self._filter_false_positives(text, all_detections)
        
        # Layer 7: Remove duplicates
        unique_detections = self._remove_duplicates(filtered_detections)
        unique_detections.sort(key=lambda x: x['start'])
        
        # Layer 8: Apply confidence threshold
        high_confidence_detections = [
            d for d in unique_detections 
            if d.get('confidence', 0.5) >= confidence_threshold
        ]
        
        # Layer 9: Smart masking
        masked_text = self._smart_masking(text, high_confidence_detections)
        
        # Update statistics
        self.stats['total_detections'] = len(unique_detections)
        self.stats['high_confidence'] = len(high_confidence_detections)
        self.stats['processing_time'] = (datetime.now() - start_time).total_seconds()
        
        return masked_text, high_confidence_detections
    
    def _detect_with_traditional_methods(self, text: str) -> List[Dict]:
        """Detect PII using traditional regex and spaCy methods"""
        detections = []
        
        # Regex patterns
        for pii_type, pattern in self.patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                detections.append({
                    'type': pii_type,
                    'text': match.group(),
                    'start': match.start(),
                    'end': match.end(),
                    'confidence': 0.95,
                    'method': 'regex',
                    'category': 'structured'
                })
        
        # spaCy NER
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ in ['PERSON', 'ORG', 'GPE', 'MONEY', 'DATE']:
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
    
    def _detect_with_llm(self, text: str) -> List[Dict]:
        """Detect PII using LLM analysis"""
        if not self.openai_available:
            return []
        
        try:
            # Create a comprehensive prompt for PII detection
            prompt = f"""
            Analyze the following text and identify all Personally Identifiable Information (PII) and sensitive data.
            
            Look for:
            - Names of people (first and last names)
            - Email addresses
            - Phone numbers
            - Social Security Numbers
            - Credit card numbers
            - Addresses
            - Dates of birth
            - Passport numbers
            - Driver's license numbers
            - Company names that might be client information
            - Any other sensitive personal information
            
            Text to analyze:
            {text}
            
            Return your analysis as a JSON array where each item has:
            - "type": the category of PII (e.g., "name", "email", "phone", "address")
            - "text": the exact text that contains PII
            - "start": character position where it starts
            - "end": character position where it ends
            - "confidence": confidence score from 0.0 to 1.0
            - "reasoning": brief explanation of why this is PII
            
            Only return the JSON array, no other text.
            """
            
            response = openai.ChatCompletion.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are an expert in data privacy and PII detection. Analyze text for personally identifiable information and return structured JSON results."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.1
            )
            
            # Parse LLM response
            llm_response = response.choices[0].message.content.strip()
            
            # Try to extract JSON from response
            try:
                # Find JSON array in response
                json_start = llm_response.find('[')
                json_end = llm_response.rfind(']') + 1
                if json_start != -1 and json_end != -1:
                    json_str = llm_response[json_start:json_end]
                    llm_detections = json.loads(json_str)
                    
                    # Convert to our format
                    detections = []
                    for detection in llm_detections:
                        detections.append({
                            'type': detection.get('type', 'unknown'),
                            'text': detection.get('text', ''),
                            'start': detection.get('start', 0),
                            'end': detection.get('end', 0),
                            'confidence': detection.get('confidence', 0.8),
                            'method': 'llm',
                            'category': 'llm',
                            'reasoning': detection.get('reasoning', '')
                        })
                    
                    return detections
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Error parsing LLM response: {e}")
                return []
                
        except Exception as e:
            print(f"LLM detection error: {e}")
            return []
    
    def _detect_with_transformer(self, text: str) -> List[Dict]:
        """Detect PII using transformer models"""
        if not self.ner_pipeline:
            return []
        
        try:
            results = self.ner_pipeline(text)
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
    
    def get_llm_content_analysis(self, text: str) -> Dict:
        """Get LLM-powered content analysis"""
        if not self.openai_available:
            return {"error": "LLM not available"}
        
        try:
            prompt = f"""
            Analyze the following text for privacy and security concerns:
            
            Text: {text}
            
            Provide analysis on:
            1. Privacy risk level (Low/Medium/High)
            2. Types of sensitive information present
            3. Potential compliance issues (GDPR, CCPA, etc.)
            4. Recommendations for data protection
            5. Summary of content without revealing sensitive details
            
            Return as JSON with keys: risk_level, sensitive_types, compliance_issues, recommendations, summary
            """
            
            response = openai.ChatCompletion.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a privacy and security expert. Analyze text for privacy risks and provide recommendations."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.1
            )
            
            # Parse response
            llm_response = response.choices[0].message.content.strip()
            
            # Try to extract JSON
            try:
                json_start = llm_response.find('{')
                json_end = llm_response.rfind('}') + 1
                if json_start != -1 and json_end != -1:
                    json_str = llm_response[json_start:json_end]
                    return json.loads(json_str)
            except (json.JSONDecodeError, KeyError):
                pass
            
            # Fallback: return raw response
            return {"analysis": llm_response}
            
        except Exception as e:
            return {"error": f"LLM analysis failed: {str(e)}"}
    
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
            if confidence >= 0.9:
                summary['by_confidence']['high'] += 1
            elif confidence >= 0.7:
                summary['by_confidence']['medium'] += 1
            else:
                summary['by_confidence']['low'] += 1
        
        return summary


# Example usage and testing
if __name__ == "__main__":
    # Initialize LLM-enhanced detector
    detector = LLMEnhancedPIIDetector()
    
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
    
    # Detect PII with LLM-enhanced system
    masked_text, detections = detector.detect_pii_with_llm(test_text)
    
    print("=== LLM-Enhanced PII Detection Results ===")
    print(f"Original text:\n{test_text}")
    print(f"\nMasked text:\n{masked_text}")
    print(f"\nDetections: {len(detections)}")
    
    for detection in detections:
        print(f"Type: {detection['type']}, Text: '{detection['text']}', "
              f"Confidence: {detection['confidence']:.2f}, Method: {detection.get('method', 'unknown')}")
    
    # Get summary
    summary = detector.get_detection_summary(detections)
    print(f"\nSummary: {json.dumps(summary, indent=2)}")
    
    # Get LLM content analysis
    analysis = detector.get_llm_content_analysis(test_text)
    print(f"\nLLM Analysis: {json.dumps(analysis, indent=2)}")
