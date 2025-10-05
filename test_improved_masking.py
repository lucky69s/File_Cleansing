"""
Test script for the improved PDF masker
Demonstrates the difference between old and new masking approaches
"""

import os
import logging
from improved_pdf_masker import ImprovedPDFMasker

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_improved_masking():
    """Test the improved masking system"""
    
    masker = ImprovedPDFMasker()
    
    # Test with a sample PDF (replace with your actual PDF)
    test_pdf = "demo_pii_document.pdf"
    
    if not os.path.exists(test_pdf):
        logger.error(f"Test PDF not found: {test_pdf}")
        logger.info("Please place a PDF file named 'demo_pii_document.pdf' in the current directory")
        return
    
    logger.info("=== IMPROVED PDF MASKER TEST ===")
    logger.info(f"Testing with: {test_pdf}")
    
    # Step 1: Debug analysis
    logger.info("\n1. Running debug analysis...")
    debug_results = masker.debug_masking_decisions(test_pdf)
    
    if 'error' in debug_results:
        logger.error(f"Debug analysis failed: {debug_results['error']}")
        return
    
    logger.info(f"Debug Results:")
    logger.info(f"  - Total potential matches found: {debug_results['total_potential_matches']}")
    logger.info(f"  - False positives avoided: {debug_results['total_false_positives_avoided']}")
    logger.info(f"  - Context checks performed: {debug_results['total_context_checks']}")
    
    # Show details for each page
    for page_debug in debug_results['pages']:
        logger.info(f"\nPage {page_debug['page_number']}:")
        logger.info(f"  - Text length: {page_debug['text_length']} characters")
        logger.info(f"  - Potential matches: {len(page_debug['potential_matches'])}")
        logger.info(f"  - False positives avoided: {page_debug['false_positives_avoided']}")
        
        # Show some examples of what would be masked
        legitimate_matches = [m for m in page_debug['potential_matches'] if not m['is_false_positive']]
        false_positives = [m for m in page_debug['potential_matches'] if m['is_false_positive']]
        
        if legitimate_matches:
            logger.info(f"  - Legitimate PII that would be masked:")
            for match in legitimate_matches[:3]:  # Show first 3
                logger.info(f"    * {match['type']}: '{match['text']}'")
        
        if false_positives:
            logger.info(f"  - False positives avoided:")
            for match in false_positives[:3]:  # Show first 3
                logger.info(f"    * {match['type']}: '{match['text']}' (context: '{match['context'][:50]}...')")
    
    # Step 2: Apply intelligent masking
    logger.info("\n2. Applying intelligent masking...")
    output_pdf = "demo_pii_document_intelligently_masked.pdf"
    
    result = masker.mask_pdf_intelligently(test_pdf, output_pdf)
    
    if result['success']:
        logger.info(f"✅ Masking completed successfully!")
        logger.info(f"  - Output file: {result['output_path']}")
        logger.info(f"  - Total items masked: {result['total_items_masked']}")
        logger.info(f"  - False positives avoided: {result['masking_details']['false_positives_avoided']}")
        logger.info(f"  - Context checks performed: {result['masking_details']['context_checks_performed']}")
        
        # Show breakdown by type
        logger.info(f"  - Items masked by type:")
        for pii_type, count in result['masking_details']['items_masked_by_type'].items():
            logger.info(f"    * {pii_type}: {count}")
    else:
        logger.error(f"❌ Masking failed: {result['error']}")

def compare_with_old_system():
    """Compare with the old masking system (if available)"""
    logger.info("\n=== COMPARISON WITH OLD SYSTEM ===")
    
    # This would require running the old masking system for comparison
    # For now, just show the improvements made
    logger.info("Key improvements in the new system:")
    logger.info("1. ✅ More specific regex patterns (e.g., phone numbers exclude version numbers)")
    logger.info("2. ✅ Context-aware filtering (checks surrounding text)")
    logger.info("3. ✅ Exclusion patterns for common false positives")
    logger.info("4. ✅ Better name detection (only in specific contexts)")
    logger.info("5. ✅ Debug tool to show masking decisions")
    logger.info("6. ✅ Detailed logging of what gets masked and why")

if __name__ == "__main__":
    test_improved_masking()
    compare_with_old_system()
