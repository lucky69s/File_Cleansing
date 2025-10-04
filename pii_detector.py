"""
Enhanced PII Detection System for VIT File Cleansing
Advanced PII detection with ML and context awareness
"""

import re
import spacy
from typing import Dict, List, Tuple
import hashlib

class PIIDetector:
    def __init__(self):
        # Load spaCy model for NER
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            # Fallback if model not available
            self.nlp = None
        
        # Enhanced regex patterns for PII detection
        self.patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'(\+?91[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',  # Indian phone numbers
            'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'aadhaar': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',  # 12-digit Aadhaar number
            'aadhaar_with_spaces': r'\b\d{4}\s\d{4}\s\d{4}\b',  # Aadhaar with spaces
            'aadhaar_with_dashes': r'\b\d{4}-\d{4}-\d{4}\b',  # Aadhaar with dashes
            'aadhaar_continuous': r'\b\d{12}\b',  # 12-digit continuous Aadhaar
            'ip_address': r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',
            'address': r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Place|Pl|Court|Ct|Way|Circle|Cir|Parkway|Pkwy)\b',
            'multi_line_address': r'\b\d+\s+[A-Za-z\s,.-]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Place|Pl|Court|Ct|Way|Circle|Cir|Parkway|Pkwy)[\s\S]*?(?=\n\n|\n[A-Z]|\n\d{5}|\n[A-Za-z]+\s+[A-Za-z]+|\Z)',
            'hindi_address': r'[\u0900-\u097F\s\d,.-]+(?:गली|मार्ग|रोड|सड़क|प्लेस|कोर्ट|वे|सर्कल|पार्कवे)',
            'apartment_address': r'(?:Apt|Apartment|Unit|Suite|Ste|#)\s*\d+[A-Za-z]?',
            'zip_code': r'\b\d{5}(?:-\d{4})?\b',
            'date_of_birth': r'\b(?:0[1-9]|1[0-2])[-\/](?:0[1-9]|[12][0-9]|3[01])[-\/](?:19|20)\d{2}\b',
            'passport': r'\b[A-Z]{1,2}\d{6,9}\b',
            'license': r'\b[A-Z]\d{7,8}\b'
        }
        
        # Enhanced name detection patterns (English and Hindi)
        self.name_patterns = {
            'full_name': r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b',  # John Smith
            'partial_name': r'\b[A-Z]\.\s+[A-Z][a-z]+\b',  # J. Smith
            'title_name': r'\b(?:Mr|Mrs|Ms|Dr|Prof)\.?\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b',  # Mr. John Smith
            'single_name': r'\b[A-Z][a-z]+\b(?=\s+(?:reported|was|is|said|told))',  # John reported
            'contact_name': r'\b(?:Contact|Call|Email)\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b',  # Contact Michael Johnson
            # Hindi name patterns
            'hindi_name': r'[\u0900-\u097F]+\s+[\u0900-\u097F]+',  # Hindi names (Unicode range for Devanagari)
            'hindi_title_name': r'(?:श्री|श्रीमती|डॉ\.|प्रो\.)\s+[\u0900-\u097F]+',  # Hindi titles
        }
        
        # Context-aware patterns (English and Hindi)
        self.context_patterns = {
            'obfuscated_email': r'[A-Za-z0-9._%+-]+\s*\[(?:at|dot)\]\s*[A-Za-z0-9.-]+\s*\[(?:at|dot)\]\s*[A-Za-z0-9.-]+',
            'company_reference': r'\b(?:from|at|of)\s+[A-Z][a-z]+\s+(?:Inc|Corp|LLC|Ltd|Company|Corporation)\b',
            'contact_info': r'contact\s+(?:me\s+)?at\s+([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})',
            'belongs_to': r'belongs\s+to\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'reported_by': r'reported\s+by\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'employee': r'employee\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            # Hindi context patterns
            'hindi_contact': r'संपर्क\s+([\u0900-\u097F]+)',  # Contact in Hindi
            'hindi_employee': r'कर्मचारी\s+([\u0900-\u097F]+)',  # Employee in Hindi
            'hindi_reported_by': r'रिपोर्ट\s+([\u0900-\u097F]+)',  # Reported by in Hindi
            'hindi_belongs_to': r'संबंधित\s+([\u0900-\u097F]+)',  # Belongs to in Hindi
        }
        
        # Common client company names to detect and mask (English and Hindi)
        self.client_indicators = [
            'client', 'customer', 'company', 'corp', 'inc', 'llc', 'ltd',
            'enterprise', 'solutions', 'systems', 'technologies', 'services',
            'consulting', 'group', 'partners', 'associates',
            # Hindi client indicators
            'ग्राहक', 'कंपनी', 'संस्था', 'समूह', 'सेवा', 'समाधान'
        ]
    
    def detect_and_mask_pii_enhanced(self, text: str) -> Tuple[str, List[Dict]]:
        """Enhanced PII detection with ML and context awareness"""
        if not text:
            return text, []
        
        all_detections = []
        
        # Layer 1: Basic regex patterns
        regex_detections = self._detect_with_regex(text)
        all_detections.extend(regex_detections)
        
        # Layer 2: spaCy NER (if available)
        if self.nlp:
            ner_detections = self._detect_with_ner(text)
            all_detections.extend(ner_detections)
        
        # Layer 3: Context-aware detection
        context_detections = self._detect_contextual_pii(text)
        all_detections.extend(context_detections)
        
        # Layer 4: Enhanced name detection
        name_detections = self._detect_names(text)
        all_detections.extend(name_detections)
        
        # Layer 5: Client name detection
        client_detections = self._detect_client_names(text)
        all_detections.extend(client_detections)
        
        # Remove duplicates and sort by position
        unique_detections = self._remove_duplicates(all_detections)
        unique_detections.sort(key=lambda x: x['start'])
        
        # Smart masking with context preservation
        masked_text = self._smart_masking(text, unique_detections)
        
        return masked_text, unique_detections
    
    def detect_and_mask_pii_basic(self, text: str) -> Tuple[str, List[Dict]]:
        """Basic PII detection using regex patterns only"""
        if not text:
            return text, []
        
        masked_text = text
        pii_found = []
        
        # Detect and mask each PII type
        for pii_type, pattern in self.patterns.items():
            matches = re.finditer(pattern, masked_text, re.IGNORECASE)
            for match in matches:
                pii_found.append({
                    'type': pii_type,
                    'text': match.group(),
                    'start': match.start(),
                    'end': match.end(),
                    'confidence': 0.8
                })
                
                # Replace with masked version
                masked_text = masked_text[:match.start()] + f'[{pii_type.upper()}_MASKED]' + masked_text[match.end():]
        
        return masked_text, pii_found
    
    def _detect_with_regex(self, text: str) -> List[Dict]:
        """Detect PII using regex patterns"""
        detections = []
        
        # Process patterns in order of specificity (most specific first)
        pattern_order = [
            'aadhaar_continuous', 'aadhaar_with_spaces', 'aadhaar_with_dashes', 'aadhaar',
            'email', 'phone', 'ssn', 'credit_card', 'ip_address', 'multi_line_address', 
            'hindi_address', 'apartment_address', 'address', 'zip_code',
            'date_of_birth', 'passport', 'license'
        ]
        
        for pii_type in pattern_order:
            if pii_type in self.patterns:
                pattern = self.patterns[pii_type]
                # Use multiline mode for address patterns
                flags = re.IGNORECASE | re.MULTILINE if 'address' in pii_type else re.IGNORECASE
                matches = re.finditer(pattern, text, flags)
                for match in matches:
                    # Check if this match overlaps with existing detections
                    overlaps = False
                    for existing in detections:
                        if (match.start() < existing['end'] and match.end() > existing['start']):
                            overlaps = True
                            break
                    
                    if not overlaps:
                        detections.append({
                            'type': pii_type,
                            'text': match.group(),
                            'start': match.start(),
                            'end': match.end(),
                            'confidence': 0.9,
                            'method': 'regex'
                        })
        
        return detections
    
    def _detect_with_ner(self, text: str) -> List[Dict]:
        """Detect PII using spaCy NER"""
        if not self.nlp:
            return []
        
        detections = []
        doc = self.nlp(text)
        
        for ent in doc.ents:
            if ent.label_ in ['PERSON', 'ORG', 'GPE']:  # Person, Organization, Geopolitical entity
                detections.append({
                    'type': ent.label_.lower(),
                    'text': ent.text,
                    'start': ent.start_char,
                    'end': ent.end_char,
                    'confidence': 0.85,
                    'method': 'ner'
                })
        
        return detections
    
    def _detect_names(self, text: str) -> List[Dict]:
        """Detect names using enhanced patterns"""
        detections = []
        
        for pattern_name, pattern in self.name_patterns.items():
            matches = re.finditer(pattern, text)
            for match in matches:
                # Check if this match overlaps with existing detections
                overlaps = False
                for existing in detections:
                    if (match.start() < existing['end'] and match.end() > existing['start']):
                        overlaps = True
                        break
                
                if not overlaps:
                    detections.append({
                        'type': 'name',
                        'text': match.group(),
                        'start': match.start(),
                        'end': match.end(),
                        'confidence': 0.8,
                        'method': 'name_pattern'
                    })
        
        return detections
    
    def _detect_contextual_pii(self, text: str) -> List[Dict]:
        """Detect PII using context clues"""
        detections = []
        
        for pattern_name, pattern in self.context_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Extract the captured group
                captured_text = match.group(1) if match.groups() else match.group()
                
                detections.append({
                    'type': 'contextual_pii',
                    'text': captured_text,
                    'start': match.start(),
                    'end': match.end(),
                    'confidence': 0.9,
                    'method': 'context',
                    'pattern': pattern_name
                })
        
        return detections
    
    def _detect_client_names(self, text: str) -> List[Dict]:
        """Detect potential client company names"""
        detections = []
        
        # Look for patterns that might indicate company names
        lines = text.split('\n')
        for line_num, line in enumerate(lines):
            line = line.strip()
            if len(line) > 3 and len(line) < 100:  # Reasonable company name length
                # Check if line contains client indicators
                if any(indicator in line.lower() for indicator in self.client_indicators):
                    # Find the position in the original text
                    start_pos = text.find(line)
                    if start_pos != -1:
                        detections.append({
                            'type': 'client_name',
                            'text': line,
                            'start': start_pos,
                            'end': start_pos + len(line),
                            'confidence': 0.7,
                            'method': 'client_detection'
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
    
    def _smart_masking(self, text: str, detections: List[Dict]) -> str:
        """Smart masking that preserves readability"""
        masked_text = text
        
        # Sort by position in reverse order to avoid index issues
        for detection in sorted(detections, key=lambda x: x['start'], reverse=True):
            original = detection['text']
            pii_type = detection['type']
            
            # Context-aware masking
            if pii_type == 'email' or 'email' in pii_type:
                masked = '[EMAIL_MASKED]'
            elif pii_type == 'phone':
                masked = '[PHONE_MASKED]'
            elif pii_type in ['aadhaar', 'aadhaar_with_spaces', 'aadhaar_with_dashes', 'aadhaar_continuous']:
                masked = '[AADHAAR_MASKED]'
            elif pii_type in ['person', 'contextual_pii']:
                masked = '[NAME_MASKED]'
            elif pii_type == 'organization' or pii_type == 'org':
                masked = '[COMPANY_MASKED]'
            elif pii_type == 'client_name':
                masked = '[CLIENT_NAME_MASKED]'
            else:
                masked = f'[{pii_type.upper()}_MASKED]'
            
            # Replace in text
            masked_text = masked_text[:detection['start']] + masked + masked_text[detection['end']:]
        
        return masked_text
    
    def get_detection_summary(self, detections: List[Dict]) -> Dict[str, int]:
        """Get summary of detected PII types"""
        summary = {}
        for detection in detections:
            pii_type = detection['type']
            summary[pii_type] = summary.get(pii_type, 0) + 1
        return summary
    
    def validate_detection_accuracy(self, text: str, expected_pii: List[str]) -> Dict[str, float]:
        """Validate PII detection accuracy"""
        _, detections = self.detect_and_mask_pii_enhanced(text)
        
        detected_texts = [d['text'] for d in detections]
        
        # Calculate precision and recall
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