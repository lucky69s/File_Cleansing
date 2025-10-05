"""
Improved PDF Masker - Addresses Random Masking Issues
Fixes false positive masking by using more specific patterns and better context awareness
"""

import fitz  # PyMuPDF
import re
import logging
from typing import Dict, List, Any, Tuple
import io
from PIL import Image
import pytesseract

logger = logging.getLogger(__name__)

class ImprovedPDFMasker:
    def __init__(self):
        """Initialize the improved PDF masker with better pattern specificity"""
        
        # More specific and context-aware PII patterns
        self.pii_patterns = {
            # Email - very specific pattern
            'email': r'\b[A-Za-z0-9]([A-Za-z0-9._%-]*[A-Za-z0-9])?@[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,}\b',
            
            # Phone numbers - more specific patterns
            'phone_us': r'\b(?:\+1[-.\s]?)?\(?([2-9][0-9]{2})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',
            'phone_international': r'\+\d{1,3}[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,9}',
            
            # SSN - very specific format
            'ssn': r'\b(?!000|666|9\d{2})\d{3}[-.]?(?!00)\d{2}[-.]?(?!0000)\d{4}\b',
            
            # Credit card - more specific validation
            'credit_card': r'\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|3[0-9]{13}|6(?:011|5[0-9]{2})[0-9]{12})\b',
            
            # Aadhaar - specific Indian format
            'aadhaar': r'\b(?!0000|1111|2222|3333|4444|5555|6666|7777|8888|9999)\d{4}[-.\s]?\d{4}[-.\s]?\d{4}\b',
            
            # IP addresses - more specific
            'ip_address': r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b',
            
            # Dates - more specific patterns
            'date_of_birth': r'\b(?:0[1-9]|1[0-2])[-\/](?:0[1-9]|[12][0-9]|3[01])[-\/](?:19[0-9][0-9]|20[0-2][0-9])\b',
            
            # Driver's license - state-specific patterns
            'drivers_license': r'\b[A-Z]\d{7,8}\b',
            
            # Passport - more specific
            'passport': r'\b[A-Z]{1,2}\d{6,9}\b',
        }
        
        # Context-aware name patterns (only in specific contexts)
        self.contextual_name_patterns = {
            'contact_name': r'\b(?:Contact|Call|Email|Reach)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'reported_by': r'\b(?:reported|said|told|mentioned)\s+by\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'employee_name': r'\b(?:employee|staff|worker)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'belongs_to': r'\b(?:belongs\s+to|owned\s+by)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            'title_name': r'\b(?:Mr|Mrs|Ms|Dr|Prof)\.?\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
        }
        
        # Patterns to exclude (false positive indicators)
        self.exclusion_patterns = [
            # Technical terms that might match name patterns
            r'\b(?:Data|System|Network|Server|Database|Application|Software|Hardware)\s+(?:Center|Management|Administration|Configuration|Integration)\b',
            
            # Geographic locations
            r'\b(?:New|Los|San|Las|Fort|Saint|Mount)\s+(?:York|Angeles|Francisco|Vegas|Worth|Louis|Vernon)\b',
            
            # Business terms
            r'\b(?:Business|Corporate|Enterprise|Company|Corporation|Organization)\s+(?:Solutions|Systems|Services|Management|Development)\b',
            
            # Version numbers and technical identifiers
            r'\b(?:Version|Release|Build|Update|Patch)\s+\d+\.\d+(?:\.\d+)?\b',
            
            # Common business departments
            r'\b(?:IT|HR|Finance|Marketing|Sales|Operations|Legal|Admin|Support|Development|Engineering|Quality|Assurance|Testing|DevOps|Frontend|Backend|UI|UX|Design)\b',
        ]
        
        # Common false positive words/phrases
        self.false_positive_words = {
            'ssn', 'social security', 'credit card', 'date of birth', 'dob',
            'driver license', 'passport', 'id number', 'account number',
            'version', 'release', 'build', 'update', 'patch',
            'data center', 'system admin', 'network config', 'server status'
        }

    def mask_pdf_intelligently(self, input_pdf: str, output_pdf: str) -> Dict[str, Any]:
        """
        Intelligently mask PDF with reduced false positives
        
        Args:
            input_pdf: Path to input PDF
            output_pdf: Path to output masked PDF
            
        Returns:
            Processing results with detailed masking information
        """
        logger.info(f"Intelligently masking PDF: {input_pdf}")
        
        try:
            doc = fitz.open(input_pdf)
            total_masked_items = 0
            masking_details = {
                'pages_processed': 0,
                'items_masked_by_type': {},
                'false_positives_avoided': 0,
                'context_checks_performed': 0
            }
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                logger.info(f"Processing page {page_num + 1}")
                
                # Get page text
                page_text = page.get_text()
                
                if len(page_text.strip()) > 50:
                    # Text-based PDF
                    masked_count, page_details = self._mask_text_based_page_intelligently(page, page_text)
                else:
                    # Image-based PDF
                    masked_count, page_details = self._mask_image_based_page_intelligently(page)
                
                total_masked_items += masked_count
                masking_details['pages_processed'] += 1
                masking_details['items_masked_by_type'].update(page_details.get('items_by_type', {}))
                masking_details['false_positives_avoided'] += page_details.get('false_positives_avoided', 0)
                masking_details['context_checks_performed'] += page_details.get('context_checks', 0)
                
                logger.info(f"Page {page_num + 1}: Masked {masked_count} items, avoided {page_details.get('false_positives_avoided', 0)} false positives")
            
            # Save masked PDF
            doc.save(output_pdf)
            doc.close()
            
            logger.info(f"Intelligently masked PDF saved: {output_pdf}")
            
            return {
                'success': True,
                'output_path': output_pdf,
                'total_items_masked': total_masked_items,
                'masking_details': masking_details,
                'message': f'PDF successfully masked with {total_masked_items} items, avoiding {masking_details["false_positives_avoided"]} false positives'
            }
            
        except Exception as e:
            logger.error(f"Intelligent masking failed: {e}")
            return {'success': False, 'error': str(e)}

    def _mask_text_based_page_intelligently(self, page, page_text: str) -> Tuple[int, Dict]:
        """Mask PII in text-based PDF with intelligent filtering"""
        masked_count = 0
        page_details = {
            'items_by_type': {},
            'false_positives_avoided': 0,
            'context_checks': 0
        }
        
        # Get text instances for coordinate mapping
        text_instances = page.get_text("dict")
        
        # Method 1: Mask specific PII patterns with context checking
        for pii_type, pattern in self.pii_patterns.items():
            matches = re.finditer(pattern, page_text, re.IGNORECASE)
            for match in matches:
                matched_text = match.group()
                
                # Context check to avoid false positives
                if self._is_likely_false_positive(matched_text, pii_type, page_text, match.start(), match.end()):
                    page_details['false_positives_avoided'] += 1
                    continue
                
                # Mask the item
                if self._mask_text_instance(page, text_instances, matched_text):
                    masked_count += 1
                    page_details['items_by_type'][pii_type] = page_details['items_by_type'].get(pii_type, 0) + 1
                    logger.debug(f"Masked {pii_type}: {matched_text}")
                
                page_details['context_checks'] += 1
        
        # Method 2: Mask contextual names (only in specific contexts)
        for pattern_name, pattern in self.contextual_name_patterns.items():
            matches = re.finditer(pattern, page_text, re.IGNORECASE)
            for match in matches:
                if match.groups():
                    name_text = match.group(1)
                    
                    # Additional context check for names
                    if self._is_name_likely_false_positive(name_text, page_text, match.start(), match.end()):
                        page_details['false_positives_avoided'] += 1
                        continue
                    
                    # Mask the name
                    if self._mask_text_instance(page, text_instances, name_text):
                        masked_count += 1
                        page_details['items_by_type']['name'] = page_details['items_by_type'].get('name', 0) + 1
                        logger.debug(f"Masked contextual name: {name_text}")
                
                page_details['context_checks'] += 1
        
        # Apply redactions
        page.apply_redactions()
        
        return masked_count, page_details

    def _mask_image_based_page_intelligently(self, page) -> Tuple[int, Dict]:
        """Mask PII in image-based PDF using OCR with intelligent filtering"""
        try:
            # Convert page to high-resolution image
            mat = fitz.Matrix(3.0, 3.0)
            pix = page.get_pixmap(matrix=mat)
            img_data = pix.tobytes('png')
            img = Image.open(io.BytesIO(img_data))
            
            # Get OCR data with coordinates
            ocr_data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            
            # Extract text from OCR
            full_text = ' '.join(ocr_data['text'])
            
            masked_count = 0
            page_details = {
                'items_by_type': {},
                'false_positives_avoided': 0,
                'context_checks': 0
            }
            
            # Mask PII patterns with OCR coordinate mapping
            for pii_type, pattern in self.pii_patterns.items():
                matches = re.finditer(pattern, full_text, re.IGNORECASE)
                for match in matches:
                    matched_text = match.group()
                    
                    # Context check
                    if self._is_likely_false_positive(matched_text, pii_type, full_text, match.start(), match.end()):
                        page_details['false_positives_avoided'] += 1
                        continue
                    
                    # Find OCR coordinates and mask
                    if self._mask_ocr_instance(page, ocr_data, matched_text, img.width, img.height):
                        masked_count += 1
                        page_details['items_by_type'][pii_type] = page_details['items_by_type'].get(pii_type, 0) + 1
                        logger.debug(f"Masked OCR {pii_type}: {matched_text}")
                    
                    page_details['context_checks'] += 1
            
            # Apply redactions
            page.apply_redactions()
            
            return masked_count, page_details
            
        except Exception as e:
            logger.error(f"Failed to mask image-based PDF: {e}")
            return 0, {'items_by_type': {}, 'false_positives_avoided': 0, 'context_checks': 0}

    def _is_likely_false_positive(self, matched_text: str, pii_type: str, full_text: str, start: int, end: int) -> bool:
        """Check if a match is likely a false positive"""
        
        # Get context around the match
        context_start = max(0, start - 100)
        context_end = min(len(full_text), end + 100)
        context = full_text[context_start:context_end].lower()
        
        # Check against exclusion patterns
        for exclusion_pattern in self.exclusion_patterns:
            if re.search(exclusion_pattern, context, re.IGNORECASE):
                return True
        
        # Type-specific false positive checks
        if pii_type == 'phone_us':
            # Check if it's a version number or IP-like pattern
            if re.search(r'\b(?:version|release|build|update|patch|ip|address)\b', context):
                return True
            # Check if it's in a technical context
            if any(tech_word in context for tech_word in ['server', 'database', 'system', 'network', 'config']):
                return True
        
        elif pii_type in ['name', 'person']:
            # Check if it's a business/technical term
            if any(business_word in context for business_word in ['company', 'corporation', 'business', 'system', 'server', 'database']):
                return True
            # Check if it's a geographic location
            if any(geo_word in context for geo_word in ['city', 'state', 'country', 'address', 'location']):
                return True
        
        elif pii_type == 'ip_address':
            # Check if it's in a technical context (which is usually OK for IPs)
            if any(tech_word in context for tech_word in ['server', 'database', 'system', 'network', 'config']):
                return False  # IPs in technical context are usually legitimate
        
        elif pii_type == 'date_of_birth':
            # Check if it's clearly a date of birth context
            if not any(dob_word in context for dob_word in ['birth', 'born', 'age', 'dob', 'date of birth']):
                return True
        
        return False

    def _is_name_likely_false_positive(self, name_text: str, full_text: str, start: int, end: int) -> bool:
        """Check if a name match is likely a false positive"""
        
        # Get context
        context_start = max(0, start - 50)
        context_end = min(len(full_text), end + 50)
        context = full_text[context_start:context_end].lower()
        
        # Check if it's a common business term
        business_terms = ['company', 'corporation', 'business', 'enterprise', 'solutions', 'systems', 'services']
        if any(term in context for term in business_terms):
            return True
        
        # Check if it's a geographic location
        geo_terms = ['city', 'state', 'country', 'address', 'location', 'region']
        if any(term in context for term in geo_terms):
            return True
        
        # Check if it's a technical term
        tech_terms = ['server', 'database', 'system', 'network', 'application', 'software']
        if any(term in context for term in tech_terms):
            return True
        
        # Check if it's a department name
        departments = ['it', 'hr', 'finance', 'marketing', 'sales', 'operations', 'legal', 'admin']
        if name_text.lower().strip() in departments:
            return True
        
        return False

    def _mask_text_instance(self, page, text_instances: Dict, text_to_mask: str) -> bool:
        """Mask a specific text instance using coordinate mapping"""
        try:
            # Find text spans containing this text
            for block in text_instances.get("blocks", []):
                if "lines" in block:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            span_text = span["text"]
                            
                            if text_to_mask.lower() in span_text.lower():
                                # Get bounding box
                                bbox = span["bbox"]
                                
                                # Create redaction rectangle
                                rect = fitz.Rect(bbox[0], bbox[1], bbox[2], bbox[3])
                                
                                # Only mask if rectangle is reasonable size
                                if (rect.width < page.rect.width * 0.8 and 
                                    rect.height < page.rect.height * 0.8):
                                    page.add_redact_annot(rect, fill=(0, 0, 0))
                                    return True
            return False
        except Exception as e:
            logger.error(f"Failed to mask text instance: {e}")
            return False

    def _mask_ocr_instance(self, page, ocr_data: Dict, text_to_mask: str, img_width: int, img_height: int) -> bool:
        """Mask a specific OCR text instance"""
        try:
            # Find OCR words that match this text
            for i, word in enumerate(ocr_data['text']):
                if text_to_mask.lower() in word.lower():
                    # Get coordinates
                    x = ocr_data['left'][i]
                    y = ocr_data['top'][i]
                    w = ocr_data['width'][i]
                    h = ocr_data['height'][i]
                    
                    # Scale coordinates back to PDF coordinates
                    scale_x = page.rect.width / img_width
                    scale_y = page.rect.height / img_height
                    
                    pdf_x = x * scale_x
                    pdf_y = y * scale_y
                    pdf_w = w * scale_x
                    pdf_h = h * scale_y
                    
                    # Create redaction rectangle
                    rect = fitz.Rect(pdf_x, pdf_y, pdf_x + pdf_w, pdf_y + pdf_h)
                    
                    # Only mask if rectangle is reasonable size
                    if (rect.width < page.rect.width * 0.8 and 
                        rect.height < page.rect.height * 0.8):
                        page.add_redact_annot(rect, fill=(0, 0, 0))
                        return True
            return False
        except Exception as e:
            logger.error(f"Failed to mask OCR instance: {e}")
            return False

    def debug_masking_decisions(self, input_pdf: str) -> Dict[str, Any]:
        """
        Debug tool to show what would be masked and why
        
        Args:
            input_pdf: Path to input PDF
            
        Returns:
            Detailed analysis of masking decisions
        """
        logger.info(f"Debugging masking decisions for: {input_pdf}")
        
        try:
            doc = fitz.open(input_pdf)
            debug_results = {
                'pages': [],
                'total_potential_matches': 0,
                'total_false_positives_avoided': 0,
                'total_context_checks': 0
            }
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                page_text = page.get_text()
                
                page_debug = {
                    'page_number': page_num + 1,
                    'text_length': len(page_text),
                    'potential_matches': [],
                    'false_positives_avoided': 0,
                    'context_checks': 0
                }
                
                # Check each pattern
                for pii_type, pattern in self.pii_patterns.items():
                    matches = re.finditer(pattern, page_text, re.IGNORECASE)
                    for match in matches:
                        matched_text = match.group()
                        is_false_positive = self._is_likely_false_positive(
                            matched_text, pii_type, page_text, match.start(), match.end()
                        )
                        
                        page_debug['potential_matches'].append({
                            'type': pii_type,
                            'text': matched_text,
                            'position': f"{match.start()}-{match.end()}",
                            'is_false_positive': is_false_positive,
                            'context': page_text[max(0, match.start()-50):min(len(page_text), match.end()+50)]
                        })
                        
                        if is_false_positive:
                            page_debug['false_positives_avoided'] += 1
                        
                        page_debug['context_checks'] += 1
                
                # Check contextual name patterns
                for pattern_name, pattern in self.contextual_name_patterns.items():
                    matches = re.finditer(pattern, page_text, re.IGNORECASE)
                    for match in matches:
                        if match.groups():
                            name_text = match.group(1)
                            is_false_positive = self._is_name_likely_false_positive(
                                name_text, page_text, match.start(), match.end()
                            )
                            
                            page_debug['potential_matches'].append({
                                'type': 'contextual_name',
                                'text': name_text,
                                'position': f"{match.start()}-{match.end()}",
                                'is_false_positive': is_false_positive,
                                'context': page_text[max(0, match.start()-50):min(len(page_text), match.end()+50)]
                            })
                            
                            if is_false_positive:
                                page_debug['false_positives_avoided'] += 1
                            
                            page_debug['context_checks'] += 1
                
                debug_results['pages'].append(page_debug)
                debug_results['total_potential_matches'] += len(page_debug['potential_matches'])
                debug_results['total_false_positives_avoided'] += page_debug['false_positives_avoided']
                debug_results['total_context_checks'] += page_debug['context_checks']
            
            doc.close()
            return debug_results
            
        except Exception as e:
            logger.error(f"Debug analysis failed: {e}")
            return {'error': str(e)}


def main():
    """Test the improved PDF masker"""
    masker = ImprovedPDFMasker()
    
    # Example usage
    input_pdf = "demo_pii_document.pdf"  # Replace with your PDF
    output_pdf = "demo_pii_document_improved_masked.pdf"
    
    # Debug first to see what would be masked
    debug_results = masker.debug_masking_decisions(input_pdf)
    print("Debug Results:")
    print(f"Total potential matches: {debug_results.get('total_potential_matches', 0)}")
    print(f"False positives avoided: {debug_results.get('total_false_positives_avoided', 0)}")
    
    # Then mask the PDF
    result = masker.mask_pdf_intelligently(input_pdf, output_pdf)
    print(f"\nMasking Result: {result}")


if __name__ == "__main__":
    main()
