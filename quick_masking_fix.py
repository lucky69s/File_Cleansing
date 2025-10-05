"""
Quick Fix for Random Masking Issues
This script provides immediate fixes for the most common random masking problems
"""

import re
import logging
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)

class QuickMaskingFix:
    """Quick fixes for common random masking issues"""
    
    def __init__(self):
        # Improved patterns that are more specific
        self.improved_patterns = {
            # Email - more specific validation
            'email': r'\b[A-Za-z0-9]([A-Za-z0-9._%-]*[A-Za-z0-9])?@[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,}\b',
            
            # Phone - exclude version numbers and IP-like patterns
            'phone_us': r'\b(?:\+1[-.\s]?)?\(?([2-9][0-9]{2})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',
            
            # SSN - exclude obvious invalid patterns
            'ssn': r'\b(?!000|666|9\d{2})\d{3}[-.]?(?!00)\d{2}[-.]?(?!0000)\d{4}\b',
            
            # Credit card - more specific validation
            'credit_card': r'\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|3[0-9]{13}|6(?:011|5[0-9]{2})[0-9]{12})\b',
            
            # Aadhaar - exclude obvious invalid patterns
            'aadhaar': r'\b(?!0000|1111|2222|3333|4444|5555|6666|7777|8888|9999)\d{4}[-.\s]?\d{4}[-.\s]?\d{4}\b',
            
            # IP addresses - more specific validation
            'ip_address': r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b',
            
            # Dates - more specific (avoid version numbers)
            'date_of_birth': r'\b(?:0[1-9]|1[0-2])[-\/](?:0[1-9]|[12][0-9]|3[01])[-\/](?:19[0-9][0-9]|20[0-2][0-9])\b',
        }
        
        # Patterns that should NOT be masked (common false positives)
        self.exclusion_patterns = [
            # Version numbers
            r'\b(?:version|release|build|update|patch)\s+\d+\.\d+(?:\.\d+)?\b',
            
            # Technical identifiers
            r'\b(?:server|database|system|network|config)\s+(?:ip|address|id|number)\b',
            
            # Geographic locations
            r'\b(?:New|Los|San|Las|Fort|Saint|Mount)\s+(?:York|Angeles|Francisco|Vegas|Worth|Louis|Vernon)\b',
            
            # Business terms
            r'\b(?:Data|System|Network|Server|Database|Application|Software|Hardware)\s+(?:Center|Management|Administration|Configuration|Integration)\b',
            
            # Common business departments
            r'\b(?:IT|HR|Finance|Marketing|Sales|Operations|Legal|Admin|Support|Development|Engineering|Quality|Assurance|Testing|DevOps|Frontend|Backend|UI|UX|Design)\b',
        ]
        
        # Words that are commonly false positives
        self.false_positive_words = {
            'version', 'release', 'build', 'update', 'patch',
            'data center', 'system admin', 'network config', 'server status',
            'new york', 'los angeles', 'san francisco', 'las vegas',
            'it department', 'hr department', 'finance team'
        }

    def is_likely_false_positive(self, matched_text: str, pii_type: str, context: str) -> bool:
        """
        Check if a match is likely a false positive
        
        Args:
            matched_text: The text that was matched
            pii_type: Type of PII detected
            context: Surrounding text context
            
        Returns:
            True if likely false positive, False otherwise
        """
        context_lower = context.lower()
        matched_lower = matched_text.lower()
        
        # Check against exclusion patterns
        for pattern in self.exclusion_patterns:
            if re.search(pattern, context_lower, re.IGNORECASE):
                return True
        
        # Check against false positive words
        if matched_lower.strip() in self.false_positive_words:
            return True
        
        # Type-specific checks
        if pii_type == 'phone_us':
            # Check if it's in a technical context (version numbers, etc.)
            if any(tech_word in context_lower for tech_word in ['version', 'release', 'build', 'update', 'patch']):
                return True
            # Check if it's in a technical configuration context
            if any(tech_word in context_lower for tech_word in ['server', 'database', 'system', 'network', 'config']):
                return True
        
        elif pii_type in ['name', 'person']:
            # Check if it's a business/technical term
            if any(business_word in context_lower for business_word in ['company', 'corporation', 'business', 'system', 'server', 'database']):
                return True
            # Check if it's a geographic location
            if any(geo_word in context_lower for geo_word in ['city', 'state', 'country', 'address', 'location']):
                return True
        
        elif pii_type == 'date_of_birth':
            # Check if it's clearly a date of birth context
            if not any(dob_word in context_lower for dob_word in ['birth', 'born', 'age', 'dob', 'date of birth']):
                return True
        
        return False

    def get_improved_patterns(self) -> Dict[str, str]:
        """Get the improved regex patterns"""
        return self.improved_patterns.copy()

    def filter_false_positives(self, detections: List[Dict], full_text: str) -> List[Dict]:
        """
        Filter out false positive detections
        
        Args:
            detections: List of PII detections
            full_text: Full text content
            
        Returns:
            Filtered list of detections
        """
        filtered = []
        
        for detection in detections:
            # Get context around the detection
            start = max(0, detection.get('start', 0) - 100)
            end = min(len(full_text), detection.get('end', 0) + 100)
            context = full_text[start:end]
            
            # Check if it's a false positive
            if not self.is_likely_false_positive(
                detection.get('text', ''), 
                detection.get('type', ''), 
                context
            ):
                filtered.append(detection)
            else:
                logger.debug(f"Filtered false positive: {detection.get('text', '')} ({detection.get('type', '')})")
        
        return filtered


def apply_quick_fixes_to_existing_code():
    """
    Instructions for applying quick fixes to existing masking code
    """
    print("=== QUICK FIXES FOR RANDOM MASKING ===")
    print()
    print("1. REPLACE OVERLY BROAD PATTERNS:")
    print("   OLD: r'\\b\\d{8,12}\\b'  # Matches any 8-12 digit number")
    print("   NEW: r'\\b(?:Account|Acct|Acc)[\\s#:]*\\d{8,16}\\b'  # Only account numbers")
    print()
    print("2. ADD CONTEXT CHECKING:")
    print("   Before masking, check surrounding text for technical terms")
    print("   Skip masking if context suggests it's not PII")
    print()
    print("3. IMPROVE NAME DETECTION:")
    print("   OLD: r'\\b[A-Z][a-z]+\\s+[A-Z][a-z]+\\b'  # Any two capitalized words")
    print("   NEW: Only detect names in specific contexts (reported by, contact, etc.)")
    print()
    print("4. ADD EXCLUSION PATTERNS:")
    print("   Skip masking if text matches common business/technical terms")
    print()
    print("5. USE THE IMPROVED PATTERNS:")
    print("   Replace your current patterns with the ones in improved_pdf_masker.py")


def create_patch_for_existing_file(file_path: str):
    """
    Create a patch file with the fixes for an existing masking file
    """
    print(f"=== PATCH FOR {file_path} ===")
    print()
    print("Replace these patterns in your existing code:")
    print()
    
    fixes = {
        "Phone pattern": {
            "old": r"r'\\b\\(\\?\\d{3}\\)\\?[-.\\s]\\?\\d{3}[-.\\s]\\?\\d{4}'",
            "new": r"r'\\b(?:\\+1[-.\\s]?)?\\(?([2-9][0-9]{2})\\)?[-.\\s]?([0-9]{3})[-.\\s]?([0-9]{4})\\b'"
        },
        "Bank account pattern": {
            "old": r"r'\\b\\d{8,12}\\b'",
            "new": r"r'\\b(?:Account|Acct|Acc)[\\s#:]*\\d{8,16}\\b'"
        },
        "Name pattern": {
            "old": r"r'\\b[A-Z][a-z]+\\s+[A-Z][a-z]+\\b'",
            "new": r"Only use in specific contexts like 'reported by', 'contact', etc."
        },
        "Date pattern": {
            "old": r"r'\\b\\d{1,2}[/-]\\d{1,2}[/-]\\d{2,4}\\b'",
            "new": r"r'\\b(?:0[1-9]|1[0-2])[-/](?:0[1-9]|[12][0-9]|3[01])[-/](?:19[0-9][0-9]|20[0-2][0-9])\\b'"
        }
    }
    
    for pattern_name, fix in fixes.items():
        print(f"{pattern_name}:")
        print(f"  OLD: {fix['old']}")
        print(f"  NEW: {fix['new']}")
        print()


if __name__ == "__main__":
    apply_quick_fixes_to_existing_code()
    print()
    create_patch_for_existing_file("working_pdf_masker.py")
