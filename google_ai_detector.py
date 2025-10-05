"""
Google AI PII Detection System
Uses Google Gemini AI with your API key for premium AI capabilities
"""

import re
import json
import hashlib
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

# Google AI imports
try:
    import google.generativeai as genai
    GOOGLE_AI_AVAILABLE = True
except ImportError:
    GOOGLE_AI_AVAILABLE = False

try:
    from google.cloud import translate_v2 as translate
    GOOGLE_TRANSLATE_AVAILABLE = True
except ImportError:
    GOOGLE_TRANSLATE_AVAILABLE = False

class GoogleAIDetector:
    """
    Google AI PII Detection System
    Uses Google Gemini AI with API key for premium AI capabilities
    """
    
    def __init__(self, api_key: str = None):
        """Initialize the Google AI detector"""
        self.api_key = api_key
        self.models = {}
        self.confidence_thresholds = {
            'high': 0.9,
            'medium': 0.7,
            'low': 0.5
        }
        
        # Initialize Google AI
        self._initialize_google_ai()
        self._initialize_patterns()
        
        # Processing statistics
        self.stats = {
            'total_detections': 0,
            'ai_detections': 0,
            'traditional_detections': 0,
            'high_confidence': 0,
            'processing_time': 0
        }
    
    def _initialize_google_ai(self):
        """Initialize Google AI models"""
        if not self.api_key:
            print("⚠️ No Google API key provided")
            return
        
        try:
            # Configure Google AI
            genai.configure(api_key=self.api_key)
            
            # Initialize Gemini models
            self.models['gemini_pro'] = genai.GenerativeModel('gemini-pro')
            self.models['gemini_pro_vision'] = genai.GenerativeModel('gemini-pro-vision')
            
            print("✅ Google Gemini AI initialized successfully")
            print("✅ Gemini Pro model loaded")
            print("✅ Gemini Pro Vision model loaded")
            
        except Exception as e:
            print(f"⚠️ Google AI initialization failed: {e}")
            self.models = {}
    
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
    
    def detect_pii_with_google_ai(self, text: str, confidence_threshold: float = 0.7) -> Tuple[str, List[Dict]]:
        """
        Google AI PII detection using Gemini models
        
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
        
        # Layer 2: Google Gemini AI detection
        if self.models.get('gemini_pro'):
            gemini_detections = self._detect_with_gemini_ai(text)
            all_detections.extend(gemini_detections)
            self.stats['ai_detections'] += len(gemini_detections)
        
        # Layer 3: Context-aware detection
        context_detections = self._detect_contextual_pii(text)
        all_detections.extend(context_detections)
        
        # Layer 4: Filter false positives
        filtered_detections = self._filter_false_positives(text, all_detections)
        
        # Layer 5: Remove duplicates
        unique_detections = self._remove_duplicates(filtered_detections)
        unique_detections.sort(key=lambda x: x['start'])
        
        # Layer 6: Apply confidence threshold
        high_confidence_detections = [
            d for d in unique_detections 
            if d.get('confidence', 0.5) >= confidence_threshold
        ]
        
        # Layer 7: Smart masking
        masked_text = self._smart_masking(text, high_confidence_detections)
        
        # Update statistics
        self.stats['total_detections'] = len(unique_detections)
        self.stats['high_confidence'] = len(high_confidence_detections)
        self.stats['processing_time'] = (datetime.now() - start_time).total_seconds()
        
        return masked_text, high_confidence_detections
    
    def _detect_with_traditional_methods(self, text: str) -> List[Dict]:
        """Detect PII using traditional regex patterns"""
        detections = []
        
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
        
        return detections
    
    def _detect_with_gemini_ai(self, text: str) -> List[Dict]:
        """Detect PII using Google Gemini AI"""
        if not self.models.get('gemini_pro'):
            return []
        
        try:
            # Create prompt for Gemini
            prompt = f"""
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
            
            # Get response from Gemini
            response = self.models['gemini_pro'].generate_content(prompt)
            
            # Parse response
            detections = self._parse_gemini_response(response.text, text)
            return detections
            
        except Exception as e:
            print(f"Gemini AI detection error: {e}")
            return []
    
    def _parse_gemini_response(self, response: str, original_text: str) -> List[Dict]:
        """Parse Gemini AI response and extract detections"""
        detections = []
        
        try:
            # Try to parse JSON response
            if response.strip().startswith('[') or response.strip().startswith('{'):
                # Extract JSON from response
                json_start = response.find('[')
                json_end = response.rfind(']') + 1
                if json_start != -1 and json_end > json_start:
                    json_str = response[json_start:json_end]
                    data = json.loads(json_str)
                    
                    for item in data:
                        if isinstance(item, dict) and 'text' in item:
                            # Find position in original text
                            start_pos = original_text.find(item['text'])
                            if start_pos != -1:
                                detections.append({
                                    'type': item.get('type', 'unknown'),
                                    'text': item['text'],
                                    'start': start_pos,
                                    'end': start_pos + len(item['text']),
                                    'confidence': float(item.get('confidence', 0.8)),
                                    'method': 'gemini_ai',
                                    'category': 'ai'
                                })
            
            # Fallback: Use regex to find PII mentioned in response
            else:
                # Look for PII patterns in the response
                for pii_type, pattern in self.patterns.items():
                    matches = re.finditer(pattern, response, re.IGNORECASE)
                    for match in matches:
                        # Find in original text
                        start_pos = original_text.find(match.group())
                        if start_pos != -1:
                            detections.append({
                                'type': pii_type,
                                'text': match.group(),
                                'start': start_pos,
                                'end': start_pos + len(match.group()),
                                'confidence': 0.9,
                                'method': 'gemini_ai',
                                'category': 'ai'
                            })
        
        except Exception as e:
            print(f"Error parsing Gemini response: {e}")
        
        return detections
    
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
    
    def _get_context(self, text: str, start: int, end: int, window: int = 50) -> str:
        """Get context around a detection"""
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        return text[context_start:context_end].lower()
    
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
    
    def get_google_ai_analysis(self, text: str) -> Dict:
        """Get Google AI content analysis"""
        analysis = {
            'word_count': len(text.split()),
            'character_count': len(text),
            'sentence_count': len(re.split(r'[.!?]+', text)),
            'paragraph_count': len(text.split('\n\n')),
            'processing_method': 'google_gemini_ai',
            'api_required': True,
            'cost': 0.0  # Free tier
        }
        
        # Google AI sentiment analysis
        if self.models.get('gemini_pro'):
            try:
                prompt = f"""
                Analyze the sentiment of the following text and provide:
                1. Overall sentiment (positive, negative, neutral)
                2. Sentiment score (0.0 to 1.0)
                3. Key emotional indicators
                
                Text: {text}
                """
                
                response = self.models['gemini_pro'].generate_content(prompt)
                analysis['sentiment_analysis'] = response.text
                
            except Exception as e:
                analysis['sentiment_analysis'] = 'Error: ' + str(e)
        
        # Google AI content classification
        if self.models.get('gemini_pro'):
            try:
                prompt = f"""
                Classify the following text into one of these categories:
                - HR document
                - Financial document
                - Medical document
                - Legal document
                - Technical document
                - Personal document
                - Business document
                
                Provide the category and confidence level.
                
                Text: {text}
                """
                
                response = self.models['gemini_pro'].generate_content(prompt)
                analysis['content_classification'] = response.text
                
            except Exception as e:
                analysis['content_classification'] = 'Error: ' + str(e)
        
        return analysis
    
    def get_detection_summary(self, detections: List[Dict]) -> Dict:
        """Get comprehensive detection summary"""
        summary = {
            'total_detections': len(detections),
            'by_type': {},
            'by_method': {},
            'by_confidence': {'high': 0, 'medium': 0, 'low': 0},
            'processing_stats': self.stats.copy(),
            'api_required': True,
            'cost': 0.0,  # Free tier
            'ai_provider': 'Google Gemini'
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
    # Initialize Google AI detector with your API key
    api_key = "AIzaSyA-bfeTNr1KmfiBSOGxLCIimt36Of_Q8B0"
    detector = GoogleAIDetector(api_key=api_key)
    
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
    
    # Detect PII with Google AI
    masked_text, detections = detector.detect_pii_with_google_ai(test_text)
    
    print("=== Google AI PII Detection Results ===")
    print(f"Original text:\n{test_text}")
    print(f"\nMasked text:\n{masked_text}")
    print(f"\nDetections: {len(detections)}")
    
    for detection in detections:
        print(f"Type: {detection['type']}, Text: '{detection['text']}', "
              f"Confidence: {detection['confidence']:.2f}, Method: {detection.get('method', 'unknown')}")
    
    # Get summary
    summary = detector.get_detection_summary(detections)
    print(f"\nSummary: {json.dumps(summary, indent=2)}")
    
    # Get Google AI analysis
    analysis = detector.get_google_ai_analysis(test_text)
    print(f"\nGoogle AI Analysis: {json.dumps(analysis, indent=2)}")
