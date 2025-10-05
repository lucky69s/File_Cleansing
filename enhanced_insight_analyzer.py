#!/usr/bin/env python3
"""
Enhanced Insight Analyzer
Advanced class for processing structured data and generating security insights

This module provides the main InsightAnalyzer class that:
1. Processes structured data from the existing backend
2. Integrates with Gemini AI for analysis
3. Generates comprehensive security insight reports
4. Supports multiple analysis types and custom requirements
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime
from pathlib import Path
import google.generativeai as genai
from dataclasses import dataclass, asdict
import re
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from security_analysis_prompts import SecurityAnalysisPrompts, get_prompt_by_type

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class AnalysisConfig:
    """Configuration for analysis parameters"""
    analysis_type: str = 'comprehensive'
    model_name: str = 'gemini-2.0-flash-exp'
    max_retries: int = 3
    timeout_seconds: int = 60
    temperature: float = 0.1
    custom_context: Optional[Dict[str, Any]] = None
    output_formats: List[str] = None
    
    def __post_init__(self):
        if self.output_formats is None:
            self.output_formats = ['json', 'markdown']

@dataclass
class ProcessingMetrics:
    """Metrics for processing performance"""
    start_time: datetime
    end_time: Optional[datetime] = None
    processing_duration: Optional[float] = None
    tokens_used: Optional[int] = None
    api_calls_made: int = 0
    retry_count: int = 0
    success: bool = False
    error_message: Optional[str] = None

class EnhancedInsightAnalyzer:
    """
    Enhanced Insight Analyzer for processing structured security data
    
    Features:
    - Multiple analysis types (comprehensive, threat-focused, compliance-focused)
    - Custom analysis requirements
    - Batch processing capabilities
    - Performance metrics and monitoring
    - Error handling and retry logic
    - Integration with existing backend data structures
    """
    
    def __init__(self, 
                 api_key: str = None, 
                 config: AnalysisConfig = None,
                 enable_caching: bool = True,
                 cache_dir: str = None):
        """
        Initialize the Enhanced Insight Analyzer
        
        Args:
            api_key: Google Gemini API key
            config: Analysis configuration
            enable_caching: Enable response caching
            cache_dir: Directory for cache storage
        """
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        self.config = config or AnalysisConfig()
        self.enable_caching = enable_caching
        self.cache_dir = Path(cache_dir) if cache_dir else Path(__file__).parent / "analysis_cache"
        
        # Initialize components
        self.model = None
        self.prompts = SecurityAnalysisPrompts()
        self.metrics = ProcessingMetrics(start_time=datetime.now())
        self._lock = threading.Lock()
        
        # Setup cache directory
        if self.enable_caching:
            self.cache_dir.mkdir(exist_ok=True)
        
        # Initialize Gemini model
        if self.api_key:
            self._initialize_model()
        else:
            logger.warning("No Gemini API key provided. Analysis capabilities will be limited.")
    
    def _initialize_model(self):
        """Initialize Gemini model with configuration"""
        try:
            genai.configure(api_key=self.api_key)
            
            # Try different model names in order of preference
            model_names = [
                'gemini-2.0-flash-exp',
                'gemini-1.5-flash',
                'gemini-1.5-pro',
                'gemini-1.0-pro',
                'models/gemini-1.5-flash',
                'models/gemini-1.5-pro'
            ]
            
            for model_name in model_names:
                try:
                    self.model = genai.GenerativeModel(
                        model_name,
                        generation_config=genai.types.GenerationConfig(
                            temperature=self.config.temperature,
                            max_output_tokens=8192,
                        )
                    )
                    logger.info(f"Gemini model initialized: {model_name}")
                    break
                except Exception as e:
                    logger.debug(f"Failed to load {model_name}: {e}")
                    continue
            
            if self.model is None:
                logger.error("Failed to initialize any Gemini model")
                
        except Exception as e:
            logger.error(f"Failed to configure Gemini: {e}")
            self.model = None
    
    def analyze_single_dataset(self, 
                             processed_data: Dict[str, Any],
                             analysis_type: str = None,
                             custom_context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Analyze a single dataset with specified analysis type
        
        Args:
            processed_data: Processed data from existing backend
            analysis_type: Type of analysis to perform
            custom_context: Additional context for analysis
            
        Returns:
            Analysis results dictionary
        """
        analysis_type = analysis_type or self.config.analysis_type
        
        if not self.model:
            logger.error("Gemini model not available. Cannot perform analysis.")
            return self._create_fallback_analysis(processed_data)
        
        try:
            # Prepare data summary
            data_summary = self._prepare_comprehensive_data_summary(processed_data)
            
            # Check cache first
            cache_key = self._generate_cache_key(data_summary, analysis_type, custom_context)
            cached_result = self._get_cached_result(cache_key)
            if cached_result:
                logger.info("Using cached analysis result")
                return cached_result
            
            # Generate analysis
            analysis_result = self._perform_analysis(
                data_summary, analysis_type, custom_context
            )
            
            # Cache result
            if self.enable_caching:
                self._cache_result(cache_key, analysis_result)
            
            # Update metrics
            self.metrics.api_calls_made += 1
            self.metrics.success = True
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            self.metrics.error_message = str(e)
            return self._create_fallback_analysis(processed_data)
    
    def analyze_batch_datasets(self, 
                             datasets: List[Dict[str, Any]],
                             analysis_type: str = None,
                             max_workers: int = 3) -> List[Dict[str, Any]]:
        """
        Analyze multiple datasets in parallel
        
        Args:
            datasets: List of processed datasets
            analysis_type: Type of analysis to perform
            max_workers: Maximum number of parallel workers
            
        Returns:
            List of analysis results
        """
        analysis_type = analysis_type or self.config.analysis_type
        results = []
        
        logger.info(f"Starting batch analysis of {len(datasets)} datasets")
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all analysis tasks
            future_to_dataset = {
                executor.submit(self.analyze_single_dataset, dataset, analysis_type): dataset
                for dataset in datasets
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_dataset):
                dataset = future_to_dataset[future]
                try:
                    result = future.result()
                    results.append(result)
                    logger.info(f"Completed analysis for dataset: {dataset.get('file_info', {}).get('filename', 'Unknown')}")
                except Exception as e:
                    logger.error(f"Batch analysis failed for dataset: {e}")
                    results.append(self._create_fallback_analysis(dataset))
        
        logger.info(f"Batch analysis completed. {len(results)} results generated.")
        return results
    
    def _perform_analysis(self, 
                         data_summary: str, 
                         analysis_type: str,
                         custom_context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Perform the actual analysis with Gemini"""
        retry_count = 0
        
        while retry_count < self.config.max_retries:
            try:
                # Get appropriate prompt
                prompt = get_prompt_by_type(analysis_type, data_summary, custom_context)
                
                # Generate content with Gemini
                logger.info(f"Generating {analysis_type} analysis with Gemini...")
                response = self.model.generate_content(prompt)
                
                if not response.text:
                    raise ValueError("Empty response from Gemini")
                
                # Parse response
                analysis_result = self._parse_gemini_response(response.text)
                
                # Validate result structure
                self._validate_analysis_result(analysis_result)
                
                return analysis_result
                
            except Exception as e:
                retry_count += 1
                self.metrics.retry_count = retry_count
                
                if retry_count >= self.config.max_retries:
                    logger.error(f"Analysis failed after {self.config.max_retries} retries: {e}")
                    raise e
                
                logger.warning(f"Analysis attempt {retry_count} failed: {e}. Retrying...")
                continue
    
    def _prepare_comprehensive_data_summary(self, processed_data: Dict[str, Any]) -> str:
        """Prepare a comprehensive data summary for analysis"""
        summary_parts = []
        
        # File Information
        if 'file_info' in processed_data:
            file_info = processed_data['file_info']
            summary_parts.extend([
                f"FILE INFORMATION:",
                f"- Filename: {file_info.get('filename', 'Unknown')}",
                f"- File Type: {file_info.get('file_type', 'Unknown')}",
                f"- File Size: {file_info.get('file_size', 0)} bytes",
                f"- Processing Time: {file_info.get('processing_time', 0):.2f} seconds",
                ""
            ])
        
        # Processing Summary
        if 'processing_summary' in processed_data:
            proc_summary = processed_data['processing_summary']
            summary_parts.extend([
                f"PROCESSING SUMMARY:",
                f"- Total PII Detected: {proc_summary.get('total_pii_detected', 0)}",
                f"- Total Logos Detected: {proc_summary.get('total_logos_detected', 0)}",
                f"- Total Security Findings: {proc_summary.get('total_security_findings', 0)}",
                f"- Verification Accuracy: {proc_summary.get('verification_accuracy', 0):.2%}",
                f"- Redaction Applied: {proc_summary.get('redaction_applied', False)}",
                ""
            ])
        
        # Content Analysis
        if 'content_extraction' in processed_data:
            content = processed_data['content_extraction']
            if isinstance(content, dict) and 'page_texts' in content:
                page_texts = content['page_texts']
                combined_text = " ".join(page_texts.values())
                
                summary_parts.extend([
                    f"CONTENT ANALYSIS:",
                    f"- Total Pages: {len(page_texts)}",
                    f"- Total Characters: {len(combined_text)}",
                    f"- Content Preview: {combined_text[:2000]}...",
                    ""
                ])
        
        # PII Detections
        if 'pii_detections' in processed_data:
            pii_detections = processed_data['pii_detections']
            if pii_detections:
                pii_summary = self._summarize_pii_detections(pii_detections)
                summary_parts.extend([
                    f"PII DETECTIONS:",
                    pii_summary,
                    ""
                ])
        
        # Security Findings
        if 'security_findings' in processed_data:
            security_findings = processed_data['security_findings']
            if security_findings:
                security_summary = self._summarize_security_findings(security_findings)
                summary_parts.extend([
                    f"SECURITY FINDINGS:",
                    security_summary,
                    ""
                ])
        
        # Logo Detections
        if 'logo_detections' in processed_data:
            logo_detections = processed_data['logo_detections']
            if logo_detections:
                logo_summary = self._summarize_logo_detections(logo_detections)
                summary_parts.extend([
                    f"LOGO DETECTIONS:",
                    logo_summary,
                    ""
                ])
        
        # Redaction Regions
        if 'redaction_regions' in processed_data:
            redaction_regions = processed_data['redaction_regions']
            if redaction_regions:
                summary_parts.extend([
                    f"REDACTION REGIONS:",
                    f"- Total Regions: {len(redaction_regions)}",
                    f"- Redaction Method: Applied successfully",
                    ""
                ])
        
        # Verification Results
        if 'verification_results' in processed_data:
            verification = processed_data['verification_results']
            summary_parts.extend([
                f"VERIFICATION RESULTS:",
                f"- Accuracy: {verification.get('accuracy', 0):.2%}",
                f"- Verified Items: {verification.get('verified_count', 0)}",
                f"- False Positives: {verification.get('false_positives', 0)}",
                f"- False Negatives: {verification.get('false_negatives', 0)}",
                ""
            ])
        
        # Metadata
        summary_parts.extend([
            f"ANALYSIS METADATA:",
            f"- Analysis Timestamp: {datetime.now().isoformat()}",
            f"- Data Source: Processed Security Data",
            f"- Analysis Type: Security Intelligence",
            ""
        ])
        
        return "\n".join(summary_parts)
    
    def _summarize_pii_detections(self, pii_detections: List[Dict[str, Any]]) -> str:
        """Summarize PII detections for analysis"""
        pii_types = {}
        confidence_scores = []
        
        for detection in pii_detections:
            pii_type = detection.get('type', 'unknown')
            pii_types[pii_type] = pii_types.get(pii_type, 0) + 1
            
            confidence = detection.get('confidence', 0)
            confidence_scores.append(confidence)
        
        avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
        
        summary_lines = [
            f"- Total PII Items: {len(pii_detections)}",
            f"- PII Types: {dict(pii_types)}",
            f"- Average Confidence: {avg_confidence:.2%}",
            f"- High Confidence (>80%): {sum(1 for c in confidence_scores if c > 0.8)}",
            f"- Medium Confidence (50-80%): {sum(1 for c in confidence_scores if 0.5 <= c <= 0.8)}",
            f"- Low Confidence (<50%): {sum(1 for c in confidence_scores if c < 0.5)}"
        ]
        
        return "\n".join(summary_lines)
    
    def _summarize_security_findings(self, security_findings: List[Dict[str, Any]]) -> str:
        """Summarize security findings for analysis"""
        if not security_findings:
            return "- No security findings detected"
        
        severity_counts = {}
        finding_types = {}
        
        for finding in security_findings:
            severity = finding.get('severity', 'unknown')
            finding_type = finding.get('type', 'unknown')
            
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            finding_types[finding_type] = finding_types.get(finding_type, 0) + 1
        
        summary_lines = [
            f"- Total Findings: {len(security_findings)}",
            f"- Severity Distribution: {dict(severity_counts)}",
            f"- Finding Types: {dict(finding_types)}"
        ]
        
        return "\n".join(summary_lines)
    
    def _summarize_logo_detections(self, logo_detections: List[Dict[str, Any]]) -> str:
        """Summarize logo detections for analysis"""
        if not logo_detections:
            return "- No logos detected"
        
        logo_types = {}
        confidence_scores = []
        
        for detection in logo_detections:
            logo_type = detection.get('type', 'unknown')
            logo_types[logo_type] = logo_types.get(logo_type, 0) + 1
            
            confidence = detection.get('confidence', 0)
            confidence_scores.append(confidence)
        
        avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
        
        summary_lines = [
            f"- Total Logos: {len(logo_detections)}",
            f"- Logo Types: {dict(logo_types)}",
            f"- Average Confidence: {avg_confidence:.2%}"
        ]
        
        return "\n".join(summary_lines)
    
    def _parse_gemini_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Gemini response and extract JSON"""
        try:
            # Clean the response text
            cleaned_text = response_text.strip()
            
            # Remove any markdown formatting
            if cleaned_text.startswith('```json'):
                cleaned_text = cleaned_text[7:]
            if cleaned_text.endswith('```'):
                cleaned_text = cleaned_text[:-3]
            
            # Parse JSON
            analysis_result = json.loads(cleaned_text)
            return analysis_result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response as JSON: {e}")
            logger.error(f"Response text: {response_text[:500]}...")
            
            # Try to extract JSON from the response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass
            
            # Return fallback structure
            return self._create_fallback_analysis()
    
    def _validate_analysis_result(self, result: Dict[str, Any]) -> bool:
        """Validate that analysis result has required structure"""
        required_fields = [
            'report_title', 'executive_summary', 'data_overview',
            'threat_findings', 'compliance_insights', 'behavioral_patterns',
            'recommendations', 'confidence_scores'
        ]
        
        for field in required_fields:
            if field not in result:
                logger.warning(f"Missing required field in analysis result: {field}")
                return False
        
        return True
    
    def _generate_cache_key(self, 
                           data_summary: str, 
                           analysis_type: str,
                           custom_context: Dict[str, Any] = None) -> str:
        """Generate cache key for analysis result"""
        import hashlib
        
        cache_data = {
            'data_summary': data_summary,
            'analysis_type': analysis_type,
            'custom_context': custom_context or {},
            'model_name': self.config.model_name
        }
        
        cache_string = json.dumps(cache_data, sort_keys=True)
        return hashlib.md5(cache_string.encode()).hexdigest()
    
    def _get_cached_result(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Get cached analysis result"""
        if not self.enable_caching:
            return None
        
        cache_file = self.cache_dir / f"{cache_key}.json"
        
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to read cache file: {e}")
        
        return None
    
    def _cache_result(self, cache_key: str, result: Dict[str, Any]):
        """Cache analysis result"""
        if not self.enable_caching:
            return
        
        cache_file = self.cache_dir / f"{cache_key}.json"
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.warning(f"Failed to cache result: {e}")
    
    def _create_fallback_analysis(self, processed_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Create fallback analysis when Gemini is unavailable"""
        logger.warning("Creating fallback analysis due to Gemini unavailability")
        
        data_source = "Unknown"
        if processed_data and 'file_info' in processed_data:
            data_source = processed_data['file_info'].get('filename', 'Unknown')
        
        return {
            "report_title": "Fallback Security Analysis Report",
            "executive_summary": "Analysis completed using fallback methods due to Gemini API unavailability. Manual review recommended for comprehensive analysis.",
            "data_overview": f"Processed data from {data_source} contains basic security information that requires manual analysis.",
            "threat_findings": [],
            "compliance_insights": [],
            "behavioral_patterns": [],
            "recommendations": [
                "Enable Gemini API for enhanced AI-powered analysis",
                "Conduct manual review of processed data",
                "Implement additional security monitoring",
                "Review and update security policies"
            ],
            "confidence_scores": {
                "overall": "30%",
                "threat_analysis": "20%",
                "compliance": "25%",
                "behavioral_analysis": "15%"
            }
        }
    
    def get_processing_metrics(self) -> Dict[str, Any]:
        """Get processing metrics"""
        self.metrics.end_time = datetime.now()
        self.metrics.processing_duration = (self.metrics.end_time - self.metrics.start_time).total_seconds()
        
        return asdict(self.metrics)
    
    def clear_cache(self):
        """Clear analysis cache"""
        if self.cache_dir.exists():
            import shutil
            shutil.rmtree(self.cache_dir)
            self.cache_dir.mkdir(exist_ok=True)
            logger.info("Analysis cache cleared")

def main():
    """Example usage of the Enhanced Insight Analyzer"""
    # Initialize analyzer
    config = AnalysisConfig(
        analysis_type='comprehensive',
        model_name='gemini-1.5-pro',
        max_retries=3,
        temperature=0.1
    )
    
    analyzer = EnhancedInsightAnalyzer(config=config)
    
    # Example processed data
    sample_data = {
        "file_info": {
            "filename": "security_audit_logs.pdf",
            "file_type": ".pdf",
            "file_size": 2048000,
            "processing_time": 15.5
        },
        "processing_summary": {
            "total_pii_detected": 25,
            "total_logos_detected": 3,
            "total_security_findings": 12,
            "verification_accuracy": 0.92,
            "redaction_applied": True
        },
        "content_extraction": {
            "page_texts": {
                "0": "Security audit logs showing multiple failed login attempts from suspicious IP addresses...",
                "1": "Access control violations detected in user management system..."
            }
        },
        "pii_detections": [
            {"type": "email", "text": "admin@company.com", "confidence": 0.95},
            {"type": "phone", "text": "555-123-4567", "confidence": 0.88},
            {"type": "ssn", "text": "123-45-6789", "confidence": 0.92}
        ],
        "security_findings": [
            {"type": "failed_login", "severity": "high", "count": 45},
            {"type": "privilege_escalation", "severity": "medium", "count": 3},
            {"type": "data_access_violation", "severity": "high", "count": 8}
        ]
    }
    
    # Perform analysis
    result = analyzer.analyze_single_dataset(sample_data, 'comprehensive')
    
    # Get metrics
    metrics = analyzer.get_processing_metrics()
    
    print("Analysis completed successfully!")
    print(f"Report Title: {result['report_title']}")
    print(f"Processing Duration: {metrics['processing_duration']:.2f} seconds")
    print(f"API Calls Made: {metrics['api_calls_made']}")
    print(f"Success: {metrics['success']}")

if __name__ == "__main__":
    main()
