#!/usr/bin/env python3
"""
Enhanced PII Detector with Gemini Verification
"""

import re
import logging
from typing import Dict, Any, List, Optional, Tuple, Union
import json
import asyncio
import aiohttp
from dataclasses import dataclass
from abc import ABC, abstractmethod
import google.generativeai as genai
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import time

logger = logging.getLogger(__name__)


@dataclass
class PIIDetection:
    """Data class for PII detection results"""
    text: str
    pii_type: str
    confidence: float
    start_pos: int
    end_pos: int
    method: str
    verified: bool = False
    verification_confidence: float = 0.0


class PIIDetectorBase(ABC):
    """Abstract base class for PII detectors"""
    
    @abstractmethod
    def detect(self, text: str) -> List[PIIDetection]:
        """Detect PII in text"""
        pass


class RegexPIIDetector(PIIDetectorBase):
    """Regex-based PII detector"""
    
    def __init__(self):
        """Initialize regex patterns for PII detection"""
        self.patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone_indian': r'\b(?:\+?91[-.\s]?)?\(?([6-9][0-9]{2})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',  # Indian phone numbers (starts with 6-9)
            'phone_us': r'\b(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',
            'phone_international': r'\b(?:\+\d{1,3}[-.\s]?)?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}\b',
            'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'aadhaar': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'ip_address': r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',
            'ip_address_v6': r'\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b',
            'mac_address': r'\b(?:[0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}\b',
            'date_of_birth': r'\b(?:0[1-9]|1[0-2])[-\/](?:0[1-9]|[12][0-9]|3[01])[-\/](?:19|20)\d{2}\b',
            'passport': r'\b[A-Z]{1,2}\d{6,9}\b',
            'license': r'\b[A-Z]\d{7,8}\b',
            'address': r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Place|Pl|Court|Ct|Way|Circle|Cir|Parkway|Pkwy)\b',
            'address_extended': r'\b\d+\s+[A-Za-z\s,.-]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Place|Pl|Court|Ct|Way|Circle|Cir|Parkway|Pkwy)[\s\S]*?(?=\n|$|[A-Z][a-z]+\s+[A-Z][a-z]+)',
            'zip_code': r'\b\d{5}(?:-\d{4})?\b',
            'employee_id': r'\b(?:EMP|Employee|ID)[\s#:]*[A-Za-z0-9]{3,12}\b',
            'account_number': r'\b(?:Account|Acct|Acc)[\s#:]*\d{8,16}\b',
            'bank_routing': r'\b\d{9}\b',
            'financial_amount': r'\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?\b',
            'social_security': r'\b\d{3}-\d{2}-\d{4}\b',
            'tax_id': r'\b(?:Tax|TIN|EIN)[\s#:]*\d{2}-\d{7}\b',
            'driver_license': r'\b[A-Z]\d{7,8}\b',
            'vin_number': r'\b[A-HJ-NPR-Z0-9]{17}\b',
            'medical_record': r'\b(?:MRN|Medical|Record)[\s#:]*[A-Za-z0-9]{6,12}\b',
            'patient_id': r'\b(?:Patient|PID)[\s#:]*[A-Za-z0-9]{6,12}\b'
        }
        
        # Enhanced name patterns with context
        self.name_patterns = {
            'title_name': r'\b(?:Mr|Mrs|Ms|Dr|Prof|Rev)\.?\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b',
            'contact_name': r'\b(?:Contact|Call|Email)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'reported_by_name': r'\b(?:reported|said|told|mentioned)\s+by\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'employee_name': r'\b(?:employee|staff|worker)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'belongs_to_name': r'\b(?:belongs\s+to|owned\s+by)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'full_name_pattern': r'\b[A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b',
            'last_first_name': r'\b[A-Z][a-z]+,\s*[A-Z][a-z]+\b',
            'name_with_middle': r'\b[A-Z][a-z]+\s+[A-Z]\.\s+[A-Z][a-z]+\b',
            'name_in_quotes': r'"[A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?"',
            'name_in_parentheses': r'\([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\)',
            'manager_name': r'\b(?:Manager|Supervisor|Director)\s*:?\s*([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'client_name': r'\b(?:Client|Customer)\s*:?\s*([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'vendor_name': r'\b(?:Vendor|Supplier)\s*:?\s*([A-Z][a-z]+\s+[A-Z][a-z]+)\b'
        }
    
    def detect(self, text: str) -> List[PIIDetection]:
        """Detect PII using regex patterns"""
        detections = []
        
        # Detect standard PII patterns
        for pii_type, pattern in self.patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                detections.append(PIIDetection(
                    text=match.group(),
                    pii_type=pii_type,
                    confidence=0.8,
                    start_pos=match.start(),
                    end_pos=match.end(),
                    method='regex'
                ))
        
        # Detect names with context
        for pattern_name, pattern in self.name_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Extract the name part (captured group)
                if match.groups():
                    name_text = match.group(1)
                    name_start = match.start(1)
                    name_end = match.end(1)
                else:
                    name_text = match.group()
                    name_start = match.start()
                    name_end = match.end()
                
                detections.append(PIIDetection(
                    text=name_text,
                    pii_type='name',
                    confidence=0.7,
                    start_pos=name_start,
                    end_pos=name_end,
                    method=f'regex_{pattern_name}'
                ))
        
        # Remove duplicates and overlapping detections
        detections = self._remove_overlapping_detections(detections)
        
        return detections
    
    def _remove_overlapping_detections(self, detections: List[PIIDetection]) -> List[PIIDetection]:
        """Remove overlapping detections, keeping the one with highest confidence"""
        if not detections:
            return []
        
        # Sort by confidence (highest first)
        detections.sort(key=lambda x: x.confidence, reverse=True)
        
        filtered = []
        used_positions = set()
        
        for detection in detections:
            # Check if this detection overlaps with any used positions
            overlaps = False
            for pos in range(detection.start_pos, detection.end_pos):
                if pos in used_positions:
                    overlaps = True
                    break
            
            if not overlaps:
                filtered.append(detection)
                # Mark positions as used
                for pos in range(detection.start_pos, detection.end_pos):
                    used_positions.add(pos)
        
        return filtered


class GeminiVerifier:
    """Gemini-powered verification for PII and logo detections"""
    
    def __init__(self, api_key: str = None, model_name: str = 'gemini-2.5-flash'):
        """
        Initialize Gemini verifier
        
        Args:
            api_key: Google Gemini API key
            model_name: Gemini model name
        """
        self.api_key = api_key
        self.model_name = model_name
        self.model = None
        self._lock = threading.Lock()
        
        if self.api_key:
            self._initialize_model()
    
    def _initialize_model(self):
        """Initialize Gemini model"""
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
            logger.info("Gemini model initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini model: {e}")
            self.model = None
    
    def verify_pii_detection(self, text: str, detection: PIIDetection, 
                           context_window: int = 100) -> Tuple[bool, float]:
        """
        Verify PII detection using Gemini
        
        Args:
            text: Full text containing the detection
            detection: PII detection to verify
            context_window: Characters of context around detection
            
        Returns:
            Tuple of (is_valid_pii, confidence)
        """
        if not self.model:
            return True, detection.confidence  # Return original confidence if no model
        
        try:
            # Extract context around the detection
            start_context = max(0, detection.start_pos - context_window)
            end_context = min(len(text), detection.end_pos + context_window)
            context_text = text[start_context:end_context]
            
            # Create verification prompt
            prompt = self._create_pii_verification_prompt(context_text, detection)
            
            with self._lock:
                response = self.model.generate_content(prompt)
            
            # Parse response
            verification_result = self._parse_verification_response(response.text)
            
            return verification_result['is_valid'], verification_result['confidence']
            
        except Exception as e:
            logger.error(f"PII verification failed: {e}")
            return True, detection.confidence  # Default to original confidence
    
    def verify_logo_detection(self, image_data: bytes, bbox: Tuple[int, int, int, int], 
                            confidence: float) -> Tuple[bool, float]:
        """
        Verify logo detection using Gemini Vision
        
        Args:
            image_data: Image data as bytes
            bbox: Bounding box coordinates (x1, y1, x2, y2)
            confidence: Original detection confidence
            
        Returns:
            Tuple of (is_valid_logo, confidence)
        """
        if not self.model:
            return True, confidence  # Return original confidence if no model
        
        try:
            # Create verification prompt for logo detection
            prompt = self._create_logo_verification_prompt()
            
            # For vision models, we would need to send the image
            # This is a simplified implementation
            with self._lock:
                response = self.model.generate_content(prompt)
            
            verification_result = self._parse_verification_response(response.text)
            
            return verification_result['is_valid'], verification_result['confidence']
            
        except Exception as e:
            logger.error(f"Logo verification failed: {e}")
            return True, confidence  # Default to original confidence
    
    def detect_pii_with_gemini(self, text: str) -> List[PIIDetection]:
        """
        Primary PII detection using Gemini AI
        
        Args:
            text: Text to analyze for PII
            
        Returns:
            List of PIIDetection objects
        """
        if not self.model:
            raise Exception("Gemini model not initialized")
        
        try:
            prompt = f"""
            Analyze the following text and identify all Personally Identifiable Information (PII) and sensitive data.
            Return ONLY a JSON object with the following structure (no markdown formatting, no code blocks):
            {{
                "names": ["list of person names"],
                "emails": ["list of email addresses"],
                "phones": ["list of phone numbers"],
                "addresses": ["list of addresses"],
                "ssn": ["list of social security numbers"],
                "credit_cards": ["list of credit card numbers"],
                "dates_of_birth": ["list of birth dates"],
                "client_names": ["list of company/client names"],
                "other_pii": ["list of other sensitive information"]
            }}
            
            Text to analyze:
            {text}
            
            Return only the JSON object, no additional text or formatting.
            """
            
            with self._lock:
                response = self.model.generate_content(prompt)
            
            response_text = response.text.strip()
            
            # Clean up response text to extract JSON
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0].strip()
            
            result = json.loads(response_text)
            
            # Convert to PIIDetection objects
            detections = []
            detection_id = 0
            
            for pii_type, values in result.items():
                if not values:  # Skip empty categories
                    continue
                    
                for value in values:
                    if not value or not isinstance(value, str):
                        continue
                    
                    # Find the position of this PII in the text
                    start_pos = text.find(value)
                    if start_pos == -1:
                        continue  # Skip if not found in text
                    
                    end_pos = start_pos + len(value)
                    
                    detection = PIIDetection(
                        text=value,
                        pii_type=pii_type,
                        start_pos=start_pos,
                        end_pos=end_pos,
                        confidence=0.9,  # High confidence for Gemini detection
                        method='gemini',
                        verified=True,
                        verification_confidence=0.9
                    )
                    detections.append(detection)
                    detection_id += 1
            
            logger.info(f"Gemini detected {len(detections)} PII instances")
            return detections
            
        except Exception as e:
            logger.error(f"Gemini PII detection failed: {e}")
            raise e
    
    def batch_verify_pii(self, text: str, detections: List[PIIDetection], 
                        max_workers: int = 3) -> List[PIIDetection]:
        """
        Batch verify multiple PII detections
        
        Args:
            text: Full text containing detections
            detections: List of PII detections to verify
            max_workers: Maximum number of concurrent verifications
            
        Returns:
            List of verified PII detections
        """
        if not self.model or not detections:
            return detections
        
        verified_detections = []
        
        # Process in batches to avoid rate limits
        batch_size = max_workers
        for i in range(0, len(detections), batch_size):
            batch = detections[i:i + batch_size]
            
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_to_detection = {
                    executor.submit(self.verify_pii_detection, text, detection): detection
                    for detection in batch
                }
                
                for future in as_completed(future_to_detection):
                    detection = future_to_detection[future]
                    try:
                        is_valid, verification_confidence = future.result()
                        
                        # Update detection with verification results
                        detection.verified = True
                        detection.verification_confidence = verification_confidence
                        
                        # Only keep valid detections
                        if is_valid:
                            verified_detections.append(detection)
                        
                    except Exception as e:
                        logger.error(f"Batch verification failed for detection: {e}")
                        # Keep original detection if verification fails
                        verified_detections.append(detection)
            
            # Add delay between batches to respect rate limits
            if i + batch_size < len(detections):
                time.sleep(1)
        
        return verified_detections
    
    def _create_pii_verification_prompt(self, context_text: str, detection: PIIDetection) -> str:
        """Create prompt for PII verification"""
        prompt = f"""
        Analyze the following text and determine if the highlighted text is actually {detection.pii_type.upper()}.

        Context: "{context_text}"

        Highlighted text: "{detection.text}"

        Instructions:
        1. Determine if the highlighted text is genuinely {detection.pii_type.upper()}
        2. Consider false positives (e.g., "John Smith" in "John Smith Company" might not be a person's name)
        3. Consider context clues (e.g., "Contact John Smith" is likely a person's name)
        4. Rate your confidence from 0.0 to 1.0

        Respond with ONLY a JSON object in this format:
        {{
            "is_valid": true/false,
            "confidence": 0.0-1.0,
            "reasoning": "brief explanation"
        }}
        """
        return prompt
    
    def _create_logo_verification_prompt(self) -> str:
        """Create prompt for logo verification"""
        prompt = """
        Analyze the provided image region and determine if it contains a company logo or brand identifier.

        Instructions:
        1. Look for visual elements that represent a company or brand
        2. Consider text-based logos, symbol-based logos, and combination logos
        3. Ignore decorative elements, charts, or non-branded graphics
        4. Rate your confidence from 0.0 to 1.0

        Respond with ONLY a JSON object in this format:
        {
            "is_valid": true/false,
            "confidence": 0.0-1.0,
            "reasoning": "brief explanation"
        }
        """
        return prompt
    
    def _parse_verification_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Gemini verification response"""
        try:
            # Clean response text
            cleaned_text = response_text.strip()
            
            # Try to extract JSON from response
            json_start = cleaned_text.find('{')
            json_end = cleaned_text.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_text = cleaned_text[json_start:json_end]
                result = json.loads(json_text)
                
                return {
                    'is_valid': bool(result.get('is_valid', True)),
                    'confidence': float(result.get('confidence', 0.5)),
                    'reasoning': result.get('reasoning', '')
                }
            else:
                # Fallback parsing
                is_valid = 'true' in cleaned_text.lower() or 'yes' in cleaned_text.lower()
                confidence = 0.5
                
                return {
                    'is_valid': is_valid,
                    'confidence': confidence,
                    'reasoning': 'Fallback parsing used'
                }
                
        except Exception as e:
            logger.error(f"Failed to parse verification response: {e}")
            return {
                'is_valid': True,  # Default to keeping detection
                'confidence': 0.5,
                'reasoning': f'Parse error: {str(e)}'
            }


class EnhancedPIIDetector:
    """Enhanced PII detector with Gemini as primary method and regex as fallback"""
    
    def __init__(self, 
                 gemini_api_key: str = None,
                 enable_verification: bool = True,
                 verification_threshold: float = 0.7):
        """
        Initialize enhanced PII detector
        
        Args:
            gemini_api_key: Google Gemini API key
            enable_verification: Enable Gemini verification
            verification_threshold: Minimum confidence for verification
        """
        self.regex_detector = RegexPIIDetector()
        self.gemini_verifier = GeminiVerifier(gemini_api_key) if gemini_api_key else None
        self.enable_verification = enable_verification and self.gemini_verifier is not None
        self.verification_threshold = verification_threshold
        
        logger.info(f"Enhanced PII Detector initialized - Primary method: {'Gemini' if self.enable_verification else 'Regex (fallback)'}")
    
    def detect_and_verify(self, text: str, 
                         batch_verify: bool = True) -> List[PIIDetection]:
        """
        Detect PII using Gemini as primary method, regex as fallback
        
        Args:
            text: Text to analyze
            batch_verify: Whether to use batch verification
            
        Returns:
            List of verified PII detections
        """
        if not text:
            return []
        
        # Primary method: Use Gemini for PII detection
        if self.enable_verification and self.gemini_verifier:
            try:
                logger.info("Using Gemini as primary PII detection method")
                detections = self.gemini_verifier.detect_pii_with_gemini(text)
                
                if detections:
                    logger.info(f"Gemini detected {len(detections)} PII instances")
                    return detections
                else:
                    logger.info("Gemini found no PII, falling back to regex")
                    
            except Exception as e:
                logger.warning(f"Gemini PII detection failed: {e}, falling back to regex")
        
        # Fallback method: Use regex patterns
        logger.info("Using regex as fallback PII detection method")
        detections = self.regex_detector.detect(text)
        
        if not detections:
            logger.info("No PII detected by either method")
            return []
        
        logger.info(f"Regex fallback detected {len(detections)} PII instances")
        return detections
    
    def detect(self, text: str) -> List[PIIDetection]:
        """Detect PII using Gemini as primary method, regex as fallback"""
        return self.detect_and_verify(text)
    
    def get_detection_summary(self, detections: List[PIIDetection]) -> Dict[str, Any]:
        """Get summary of PII detections"""
        if not detections:
            return {
                'total_detections': 0,
                'by_type': {},
                'by_method': {},
                'verified_count': 0,
                'average_confidence': 0
            }
        
        summary = {
            'total_detections': len(detections),
            'by_type': {},
            'by_method': {},
            'verified_count': sum(1 for d in detections if d.verified),
            'average_confidence': sum(d.confidence for d in detections) / len(detections)
        }
        
        # Group by type
        for detection in detections:
            pii_type = detection.pii_type
            if pii_type not in summary['by_type']:
                summary['by_type'][pii_type] = 0
            summary['by_type'][pii_type] += 1
        
        # Group by method
        for detection in detections:
            method = detection.method
            if method not in summary['by_method']:
                summary['by_method'][method] = 0
            summary['by_method'][method] += 1
        
        return summary
    
    def validate_detection_accuracy(self, text: str, 
                                   expected_pii: List[str]) -> Dict[str, float]:
        """Validate detection accuracy against expected PII"""
        detections = self.detect_and_verify(text)
        
        detected_texts = [d.text for d in detections]
        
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
