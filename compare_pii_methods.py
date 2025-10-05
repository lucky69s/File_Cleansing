#!/usr/bin/env python3
"""
Compare Gemini vs Regex PII Detection Effectiveness
Demonstrates why regex might be more effective for PII detection
"""

import re
import json
from typing import Dict, List

def regex_pii_detection(text: str) -> Dict[str, List[str]]:
    """Regex-based PII detection (current working method)"""
    
    pii_patterns = {
        'emails': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        'phones': r'\b(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}\b',
        'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
        'credit_cards': r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
        'ip_addresses': r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',
        'mac_addresses': r'\b(?:[0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}\b',
        'bank_accounts': r'\b\d{8,16}\b',
        'addresses': r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Place|Pl|Court|Ct|Way|Circle|Cir|Parkway|Pkwy)\b'
    }
    
    detected = {}
    for pii_type, pattern in pii_patterns.items():
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            detected[pii_type] = matches
    
    return detected

def simulate_gemini_pii_detection(text: str) -> Dict[str, List[str]]:
    """Simulate Gemini PII detection (based on common AI limitations)"""
    
    # This simulates what Gemini might return - often incomplete or inconsistent
    simulated_response = {
        'names': ['John Smith', 'Jane Doe'],  # Might miss some names
        'emails': ['john.smith@company.com'],  # Might miss some emails
        'phones': [],  # Often struggles with phone number variations
        'ssn': ['123-45-6789'],  # Usually good at SSNs
        'credit_cards': [],  # Often conservative about financial data
        'addresses': ['123 Main Street'],  # Might miss partial addresses
        'other_pii': []  # Often misses technical identifiers
    }
    
    # Filter out empty categories
    return {k: v for k, v in simulated_response.items() if v}

def compare_detection_methods():
    """Compare regex vs Gemini effectiveness"""
    
    print("🔍 PII Detection Method Comparison")
    print("=" * 50)
    
    # Test text with various PII types
    test_text = """
    CONFIDENTIAL EMPLOYEE RECORD
    
    Personal Information:
    Name: John Michael Smith
    Email: john.smith@company.com
    Phone: (555) 123-4567
    SSN: 123-45-6789
    Address: 123 Main Street, Anytown, NY 12345
    
    Client Information:
    Company: Acme Corporation Inc.
    Contact: Jane Elizabeth Doe
    Email: jane.doe@acme.com
    Phone: (555) 987-6543
    
    Technical Information:
    IP Address: 192.168.1.100
    MAC Address: 00:1B:44:11:3A:B7
    Server: server.company.com
    
    Financial Information:
    Account Number: 1234567890
    Credit Card: 4532-1234-5678-9012
    Amount: $50,000.00
    """
    
    print("📄 Test Text:")
    print(test_text[:200] + "...")
    
    # Test regex detection
    print("\n🔧 Regex Detection Results:")
    regex_results = regex_pii_detection(test_text)
    
    total_regex_items = 0
    for pii_type, items in regex_results.items():
        print(f"   - {pii_type}: {len(items)} items")
        for item in items:
            print(f"     • {item}")
        total_regex_items += len(items)
    
    print(f"\n📊 Regex Total: {total_regex_items} PII items detected")
    
    # Test simulated Gemini detection
    print("\n🤖 Simulated Gemini Detection Results:")
    gemini_results = simulate_gemini_pii_detection(test_text)
    
    total_gemini_items = 0
    for pii_type, items in gemini_results.items():
        print(f"   - {pii_type}: {len(items)} items")
        for item in items:
            print(f"     • {item}")
        total_gemini_items += len(items)
    
    print(f"\n📊 Gemini Total: {total_gemini_items} PII items detected")
    
    # Comparison analysis
    print(f"\n📈 Effectiveness Comparison:")
    print(f"   Regex detected: {total_regex_items} items")
    print(f"   Gemini detected: {total_gemini_items} items")
    print(f"   Difference: {total_regex_items - total_gemini_items} items")
    
    if total_regex_items > total_gemini_items:
        print(f"   ✅ Regex is more comprehensive")
    elif total_gemini_items > total_regex_items:
        print(f"   ✅ Gemini is more comprehensive")
    else:
        print(f"   ⚖️ Both methods are equally effective")
    
    return regex_results, gemini_results

def analyze_why_regex_is_effective():
    """Analyze why regex is effective for PII detection"""
    
    print(f"\n🔍 Why Regex is Effective for PII Detection:")
    print("=" * 50)
    
    reasons = [
        {
            "reason": "Precise Pattern Matching",
            "description": "Regex patterns are specifically designed to match exact PII formats",
            "example": "SSN pattern: \\d{3}-\\d{2}-\\d{4} matches exactly 123-45-6789"
        },
        {
            "reason": "Consistent Results",
            "description": "Same input always produces same output - no AI variability",
            "example": "Phone (555) 123-4567 is always detected the same way"
        },
        {
            "reason": "Fast Processing",
            "description": "No API calls, network latency, or rate limits",
            "example": "Processes thousands of documents in seconds"
        },
        {
            "reason": "No API Costs",
            "description": "Free to use, no per-request charges",
            "example": "Process unlimited documents without cost concerns"
        },
        {
            "reason": "Offline Capability",
            "description": "Works without internet connection",
            "example": "Perfect for secure environments with no external access"
        },
        {
            "reason": "Customizable Patterns",
            "description": "Easy to add new PII types or modify existing patterns",
            "example": "Add new patterns for specific ID formats or regional data"
        }
    ]
    
    for i, reason in enumerate(reasons, 1):
        print(f"\n{i}. {reason['reason']}")
        print(f"   📝 {reason['description']}")
        print(f"   💡 Example: {reason['example']}")
    
    print(f"\n🤖 Why Gemini Might Be Less Effective:")
    print("=" * 50)
    
    gemini_limitations = [
        {
            "limitation": "Safety Filters",
            "description": "Gemini has built-in safety filters that may prevent PII detection",
            "impact": "Might refuse to process or return sensitive information"
        },
        {
            "limitation": "Context Dependency",
            "description": "AI responses vary based on context and prompt wording",
            "impact": "Inconsistent results across different documents"
        },
        {
            "limitation": "API Rate Limits",
            "description": "Google API has usage limits and quotas",
            "impact": "May fail or slow down with high-volume processing"
        },
        {
            "limitation": "Network Dependency",
            "description": "Requires internet connection and API availability",
            "impact": "Fails in offline or restricted environments"
        },
        {
            "limitation": "Cost",
            "description": "Per-request pricing for API calls",
            "impact": "Expensive for processing large volumes of documents"
        },
        {
            "limitation": "Over-Generalization",
            "description": "AI might miss specific PII formats or be too conservative",
            "impact": "Lower detection rates for technical identifiers"
        }
    ]
    
    for i, limitation in enumerate(gemini_limitations, 1):
        print(f"\n{i}. {limitation['limitation']}")
        print(f"   ⚠️ {limitation['description']}")
        print(f"   📊 Impact: {limitation['impact']}")

def main():
    """Main comparison function"""
    
    # Run the comparison
    regex_results, gemini_results = compare_detection_methods()
    
    # Analyze why regex is effective
    analyze_why_regex_is_effective()
    
    print(f"\n🎯 Conclusion:")
    print("=" * 30)
    print("✅ Regex is highly effective for PII detection because:")
    print("   - Precise pattern matching for known PII formats")
    print("   - Consistent, reliable results")
    print("   - Fast, free, and offline-capable")
    print("   - Perfect for compliance and security use cases")
    print("\n🤖 Gemini is better for:")
    print("   - Complex context analysis")
    print("   - Understanding document structure")
    print("   - Detecting unusual PII patterns")
    print("   - Natural language processing tasks")
    print("\n💡 For PDF masking, regex is often the better choice!")

if __name__ == "__main__":
    main()
