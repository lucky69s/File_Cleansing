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
            'phone': r'(\+?91[-.\s]?)?\(?([6-9][0-9]{2})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',  # Indian phone numbers (starts with 6-9)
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
        
        # IMPROVED name detection patterns - more specific to avoid false positives
        self.name_patterns = {
            # Only detect names with titles or in specific contexts
            'title_name': r'\b(?:Mr|Mrs|Ms|Dr|Prof|Rev)\.?\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b',  # Mr. John Smith
            'contact_name': r'\b(?:Contact|Call|Email)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',  # Contact Michael Johnson
            'reported_by_name': r'\b(?:reported|said|told|mentioned)\s+by\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',  # reported by John Smith
            'name_reported': r'\b([A-Z][a-z]+\s+[A-Z][a-z]+)\s+(?:reported|said|told|mentioned)',  # John Smith reported
            'employee_name': r'\b(?:employee|staff|worker)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',  # employee John Smith
            'belongs_to_name': r'\b(?:belongs\s+to|owned\s+by)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',  # belongs to John Smith
            # Hindi name patterns - only with context
            'hindi_title_name': r'(?:श्री|श्रीमती|डॉ\.|प्रो\.)\s+[\u0900-\u097F]+',  # Hindi titles
            'hindi_reported_by': r'(?:रिपोर्ट|कहा|बताया)\s+([\u0900-\u097F]+\s+[\u0900-\u097F]+)',  # Hindi reported by
        }
        
        # Context-aware patterns (English and Hindi)
        self.context_patterns = {
            'obfuscated_email': r'[A-Za-z0-9._%+-]+\s*\[(?:at|dot)\]\s*[A-Za-z0-9.-]+\s*\[(?:at|dot)\]\s*[A-Za-z0-9.-]+',
            'company_reference': r'\b(?:from|at|of)\s+[A-Z][a-z]+\s+(?:Inc|Corp|LLC|Ltd|Company|Corporation)\b',
            'contact_info': r'contact\s+(?:me\s+)?at\s+([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})',
            'belongs_to': r'belongs\s+to\s+([A-Z][a-z]+\s+[A-Z][a-z]+)(?=\s+(?:department|team|group|division))',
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
        
        # Layer 6: Filter out false positives
        filtered_detections = self._filter_false_positives(text, all_detections)
        
        # Remove duplicates and sort by position
        unique_detections = self._remove_duplicates(filtered_detections)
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
        """Detect PII using spaCy NER with context filtering"""
        if not self.nlp:
            return []
        
        detections = []
        doc = self.nlp(text)
        
        for ent in doc.ents:
            # Only detect PERSON entities, and only in specific contexts
            if ent.label_ == 'PERSON':
                # Check if it's in a personal context (not business/technical)
                context_start = max(0, ent.start_char - 50)
                context_end = min(len(text), ent.end_char + 50)
                context = text[context_start:context_end].lower()
                
                # Skip if it's in business/technical context
                business_indicators = ['company', 'corporation', 'business', 'server', 'system', 'database', 'network', 'software', 'application']
                if any(indicator in context for indicator in business_indicators):
                    continue
                
                # Only detect if it's in personal context
                personal_indicators = ['reported', 'said', 'told', 'mentioned', 'contact', 'employee', 'belongs to', 'owned by']
                if any(indicator in context for indicator in personal_indicators):
                    detections.append({
                        'type': 'person',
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
                    # Handle captured groups for patterns like "John Smith reported"
                    if match.groups():
                        # Use the first captured group (the name part)
                        name_text = match.group(1)
                        name_start = match.start(1)
                        name_end = match.end(1)
                    else:
                        # Use the full match
                        name_text = match.group()
                        name_start = match.start()
                        name_end = match.end()
                    
                    detections.append({
                        'type': 'name',
                        'text': name_text,
                        'start': name_start,
                        'end': name_end,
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
                if match.groups():
                    captured_text = match.group(1)
                    start_pos = match.start(1)
                    end_pos = match.end(1)
                else:
                    captured_text = match.group()
                    start_pos = match.start()
                    end_pos = match.end()
                
                detections.append({
                    'type': 'contextual_pii',
                    'text': captured_text,
                    'start': start_pos,
                    'end': end_pos,
                    'confidence': 0.9,
                    'method': 'context',
                    'pattern': pattern_name
                })
        
        return detections
    
    def _detect_client_names(self, text: str) -> List[Dict]:
        """Detect potential client company names with improved accuracy"""
        detections = []
        
        # Look for specific client reference patterns
        client_patterns = [
            r'\b(?:client|customer)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\s+(?:reported|said|told|mentioned)',
            r'\b(?:from|at|of)\s+([A-Z][a-z]+\s+(?:Inc|Corp|LLC|Ltd|Company|Corporation))\b',
            r'\b(?:client|customer)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\s+(?:information|data|details)',
        ]
        
        for pattern in client_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                captured_text = match.group(1)
                detections.append({
                    'type': 'client_name',
                    'text': captured_text,
                    'start': match.start(1),
                    'end': match.end(1),
                    'confidence': 0.8,
                    'method': 'client_pattern'
                })
        
        return detections
    
    def _filter_false_positives(self, text: str, detections: List[Dict]) -> List[Dict]:
        """Filter out false positive detections"""
        filtered = []
        
        # Common false positive patterns
        false_positive_patterns = [
            r'\b(?:company|corporation|business|organization)\s+(?:reported|earned|gained|lost)',
            r'\b(?:server|system|database|network)\s+(?:ip|address|configuration)',
            r'\b(?:quarterly|annual|monthly)\s+(?:earnings|revenue|profit)',
            r'\b(?:meeting|conference|event)\s+(?:scheduled|planned|organized)',
            r'\b(?:software|application|program)\s+(?:version|update|patch)',
            r'\b(?:data|information|report|analysis)\s+(?:shows|indicates|suggests)',
            r'\b(?:system|server|database)\s+(?:performance|status|health)',
        ]
        
        for detection in detections:
            should_keep = True
            
            # Check if detection is in a false positive context
            detection_text = detection['text']
            start = max(0, detection['start'] - 100)
            end = min(len(text), detection['end'] + 100)
            context = text[start:end].lower()
            
            # Check against false positive patterns
            for pattern in false_positive_patterns:
                if re.search(pattern, context, re.IGNORECASE):
                    should_keep = False
                    break
            
            # Additional context checks
            if detection['type'] in ['person', 'name', 'contextual_pii']:
                # Skip if it's clearly a business/technical term (but not in personal context)
                business_terms = ['company', 'corporation', 'business', 'server', 'system', 'database', 'network', 'software', 'application']
                
                # Skip department names and common business terms
                department_names = ['it', 'hr', 'finance', 'marketing', 'sales', 'operations', 'legal', 'admin', 'support', 'development', 'engineering', 'quality', 'assurance', 'testing', 'devops', 'frontend', 'backend', 'ui', 'ux', 'design']
                
                detection_text_lower = detection['text'].lower()
                # Check if the entire detection is just a department name
                if detection_text_lower.strip() in department_names:
                    should_keep = False
                # Check if it contains department names (but allow full names that might contain these words)
                elif any(f' {dept}' in f' {detection_text_lower}' or f'{dept} ' in f'{detection_text_lower} ' for dept in department_names):
                    # Only filter if it's clearly a department reference, not a person's name
                    if detection['text'].count(' ') == 0:  # Single word, likely department
                        should_keep = False
                    # Also filter phrases like "the IT", "the HR", etc.
                    elif detection_text_lower.startswith('the ') and detection_text_lower[4:].strip() in department_names:
                        should_keep = False
                
                # Check if it's in a business context (not personal)
                business_context_indicators = ['company reported', 'corporation said', 'business earned', 'server performance', 'system status', 'database health', 'quarterly earnings', 'annual revenue']
                personal_context_indicators = ['reported', 'said', 'told', 'mentioned', 'employee', 'contact', 'belongs to']
                
                # Only filter if it's in business context, not personal context
                is_business_context = any(indicator in context for indicator in business_context_indicators)
                is_personal_context = any(indicator in context for indicator in personal_context_indicators)
                
                # Don't filter if it's clearly a personal name in personal context
                # But only if it hasn't already been filtered as a department name
                if should_keep and detection['text'].count(' ') == 1:  # First Last name pattern
                    if any(personal_word in context for personal_word in ['reported', 'said', 'told', 'mentioned', 'employee', 'contact']):
                        should_keep = True
                elif is_business_context and not is_personal_context:
                    should_keep = False
            
            if detection['type'] == 'ip_address':
                # Skip if it's a server IP
                if any(server_word in context for server_word in ['server', 'database', 'system', 'network']):
                    should_keep = False
            
            if should_keep:
                filtered.append(detection)
        
        return filtered
    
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