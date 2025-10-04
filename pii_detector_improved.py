"""
Improved PII Detection System
Fixes identified false positives and false negatives
"""

import re
import spacy
from typing import Dict, List, Tuple
import hashlib

class ImprovedPIIDetector:
    def __init__(self):
        # Load spaCy model for NER
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            self.nlp = None
        
        # IMPROVED regex patterns - fixes identified issues
        self.patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'(\+?91[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',
            'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'aadhaar': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'aadhaar_with_spaces': r'\b\d{4}\s\d{4}\s\d{4}\b',
            'aadhaar_with_dashes': r'\b\d{4}-\d{4}-\d{4}\b',
            'aadhaar_continuous': r'\b\d{12}\b',
            
            # FIXED: More specific IP address pattern - only detect personal IPs
            'ip_address': r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b(?=\s+(?:user|person|individual|client))',
            
            'address': r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)\b',
            'zip_code': r'\b\d{5}(?:-\d{4})?\b',
            'date_of_birth': r'\b(?:0[1-9]|1[0-2])[-\/](?:0[1-9]|[12][0-9]|3[01])[-\/](?:19|20)\d{2}\b',
            'passport': r'\b[A-Z]{1,2}\d{6,9}\b',
            'license': r'\b[A-Z]\d{7,8}\b'
        }
        
        # IMPROVED name detection patterns
        self.name_patterns = {
            'full_name': r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b',
            'partial_name': r'\b[A-Z]\.\s+[A-Z][a-z]+\b',
            
            # FIXED: Added title + name detection
            'title_name': r'\b(?:Dr|Mr|Mrs|Ms|Prof|Rev)\.?\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b',
            'single_title_name': r'\b(?:Dr|Mr|Mrs|Ms|Prof|Rev)\.?\s+[A-Z][a-z]+\b',
            
            'single_name': r'\b[A-Z][a-z]+\b(?=\s+(?:reported|was|is|said|told))',
            'contact_name': r'\b(?:Contact|Call|Email)\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b',
        }
        
        # IMPROVED context-aware patterns
        self.context_patterns = {
            'obfuscated_email': r'[A-Za-z0-9._%+-]+\s*\[(?:at|dot)\]\s*[A-Za-z0-9.-]+\s*\[(?:at|dot)\]\s*[A-Za-z0-9.-]+',
            
            # FIXED: More specific company reference - only detect when it's clearly a person
            'company_reference': r'\b(?:from|at|of)\s+[A-Z][a-z]+\s+(?:Inc|Corp|LLC|Ltd|Company|Corporation)\b(?=\s+(?:reported|said|told|mentioned))',
            
            'contact_info': r'contact\s+(?:me\s+)?at\s+([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})',
            'belongs_to': r'belongs\s+to\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'reported_by': r'reported\s+by\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            'employee': r'employee\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            
            # FIXED: More specific client detection - only when clearly personal
            'client_personal': r'\b(?:client|customer)\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b(?=\s+(?:reported|said|told|mentioned))',
        }
        
        # IMPROVED client indicators - more specific
        self.client_indicators = [
            'client reported', 'customer said', 'client told', 'customer mentioned',
            'client information', 'customer data', 'client details'
        ]
        
        # Negative patterns - things that should NOT be detected as PII
        self.negative_patterns = [
            r'\b(?:company|corporation|business|organization)\s+(?:reported|earned|gained|lost)',
            r'\b(?:server|system|database|network)\s+(?:ip|address|configuration)',
            r'\b(?:quarterly|annual|monthly)\s+(?:earnings|revenue|profit)',
            r'\b(?:meeting|conference|event)\s+(?:scheduled|planned|organized)',
            r'\b(?:software|application|program)\s+(?:version|update|patch)'
        ]
    
    def detect_and_mask_pii_enhanced(self, text: str) -> Tuple[str, List[Dict]]:
        """Enhanced PII detection with improved accuracy"""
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
        
        # Layer 5: Client name detection (improved)
        client_detections = self._detect_client_names(text)
        all_detections.extend(client_detections)
        
        # NEW: Layer 6 - Filter out false positives
        filtered_detections = self._filter_false_positives(text, all_detections)
        
        # Remove duplicates and sort by position
        unique_detections = self._remove_duplicates(filtered_detections)
        unique_detections.sort(key=lambda x: x['start'])
        
        # Smart masking with context preservation
        masked_text = self._smart_masking(text, unique_detections)
        
        return masked_text, unique_detections
    
    def _filter_false_positives(self, text: str, detections: List[Dict]) -> List[Dict]:
        """Filter out false positive detections"""
        filtered = []
        
        for detection in detections:
            should_keep = True
            
            # Check against negative patterns
            for negative_pattern in self.negative_patterns:
                if re.search(negative_pattern, text, re.IGNORECASE):
                    # Check if detection is in the negative context
                    detection_text = detection['text']
                    if detection_text.lower() in text.lower():
                        # Find the context around the detection
                        start = max(0, detection['start'] - 50)
                        end = min(len(text), detection['end'] + 50)
                        context = text[start:end].lower()
                        
                        # Check if it's in a negative context
                        if any(neg_word in context for neg_word in ['company', 'server', 'quarterly', 'meeting', 'software']):
                            should_keep = False
                            break
            
            # Additional context checks
            if detection['type'] == 'ip_address':
                # Check if it's a server IP (common patterns)
                if any(server_pattern in text.lower() for server_pattern in ['server', 'database', 'system', 'network']):
                    should_keep = False
            
            if detection['type'] == 'client_name':
                # Check if it's financial/business context
                if any(business_word in text.lower() for business_word in ['earnings', 'revenue', 'profit', 'quarterly', 'annual']):
                    should_keep = False
            
            if should_keep:
                filtered.append(detection)
        
        return filtered
    
    def _detect_with_regex(self, text: str) -> List[Dict]:
        """Detect PII using improved regex patterns"""
        detections = []
        
        # Process patterns in order of specificity
        pattern_order = [
            'aadhaar_continuous', 'aadhaar_with_spaces', 'aadhaar_with_dashes', 'aadhaar',
            'email', 'phone', 'ssn', 'credit_card', 'ip_address', 'address', 'zip_code',
            'date_of_birth', 'passport', 'license'
        ]
        
        for pii_type in pattern_order:
            if pii_type in self.patterns:
                pattern = self.patterns[pii_type]
                matches = re.finditer(pattern, text, re.IGNORECASE)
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
            if ent.label_ in ['PERSON', 'ORG', 'GPE']:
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
        """Detect names using improved patterns"""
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
        """Detect PII using improved context clues"""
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
        """Detect potential client company names with improved accuracy"""
        detections = []
        
        # Look for patterns that might indicate company names
        lines = text.split('\n')
        for line_num, line in enumerate(lines):
            line = line.strip()
            if len(line) > 3 and len(line) < 100:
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
