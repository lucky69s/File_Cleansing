#!/usr/bin/env python3
"""
Gemini Integration Test Suite
Tests the integration between existing backend and Gemini Insight Layer

This module provides:
1. Integration testing with existing processed data
2. Performance benchmarking
3. Validation of analysis results
4. End-to-end workflow testing
"""

import os
import json
import logging
import time
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path
import sys

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from enhanced_insight_analyzer import EnhancedInsightAnalyzer, AnalysisConfig
from advanced_report_generator import AdvancedReportGenerator, ReportConfig
from security_analysis_prompts import get_prompt_by_type

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IntegrationTestSuite:
    """
    Comprehensive integration test suite for Gemini Integration Layer
    
    Tests:
    - Data processing integration
    - Analysis accuracy and completeness
    - Report generation functionality
    - Performance benchmarks
    - Error handling and fallbacks
    """
    
    def __init__(self, test_data_dir: str = None):
        """
        Initialize the integration test suite
        
        Args:
            test_data_dir: Directory containing test data files
        """
        self.test_data_dir = Path(test_data_dir) if test_data_dir else Path(__file__).parent
        self.results_dir = Path(__file__).parent / "integration_test_results"
        self.results_dir.mkdir(exist_ok=True)
        
        # Initialize components
        self.analyzer = None
        self.report_generator = None
        
        logger.info(f"Integration Test Suite initialized. Test data dir: {self.test_data_dir}")
    
    def setup_components(self, gemini_api_key: str = None):
        """Setup analyzer and report generator components"""
        try:
            # Initialize analyzer
            config = AnalysisConfig(
                analysis_type='comprehensive',
                model_name='gemini-1.5-pro',
                max_retries=3,
                temperature=0.1
            )
            self.analyzer = EnhancedInsightAnalyzer(
                api_key=gemini_api_key,
                config=config
            )
            
            # Initialize report generator
            report_config = ReportConfig(
                output_dir=str(self.results_dir / "reports"),
                company_name="Integration Test Company",
                analyst_name="AI Security Analyst",
                confidentiality_level="TEST DATA"
            )
            self.report_generator = AdvancedReportGenerator(report_config)
            
            logger.info("Components initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup components: {e}")
            return False
    
    def test_with_existing_data(self) -> Dict[str, Any]:
        """
        Test integration with existing processed data files
        
        Returns:
            Test results dictionary
        """
        logger.info("Starting integration test with existing data")
        
        test_results = {
            'test_timestamp': datetime.now().isoformat(),
            'tests_performed': [],
            'success_count': 0,
            'failure_count': 0,
            'performance_metrics': {},
            'sample_results': []
        }
        
        # Find existing processed data files
        processed_files = self._find_processed_data_files()
        
        if not processed_files:
            logger.warning("No processed data files found for testing")
            test_results['error'] = "No processed data files found"
            return test_results
        
        logger.info(f"Found {len(processed_files)} processed data files for testing")
        
        # Test each file
        for file_path in processed_files[:3]:  # Limit to first 3 files for testing
            try:
                result = self._test_single_file(file_path)
                test_results['tests_performed'].append(result)
                
                if result['success']:
                    test_results['success_count'] += 1
                    test_results['sample_results'].append(result)
                else:
                    test_results['failure_count'] += 1
                    
            except Exception as e:
                logger.error(f"Test failed for {file_path}: {e}")
                test_results['failure_count'] += 1
                test_results['tests_performed'].append({
                    'file_path': str(file_path),
                    'success': False,
                    'error': str(e)
                })
        
        # Calculate performance metrics
        test_results['performance_metrics'] = self._calculate_performance_metrics(test_results['tests_performed'])
        
        # Save test results
        self._save_test_results(test_results)
        
        logger.info(f"Integration test completed. Success: {test_results['success_count']}, Failures: {test_results['failure_count']}")
        return test_results
    
    def _find_processed_data_files(self) -> List[Path]:
        """Find existing processed data files"""
        processed_files = []
        
        # Look for JSON files with processing reports
        patterns = [
            "*processing_report.json",
            "*analysis.json",
            "*results.json"
        ]
        
        for pattern in patterns:
            files = list(self.test_data_dir.rglob(pattern))
            processed_files.extend(files)
        
        # Also check specific directories
        specific_dirs = [
            "demo_output",
            "web_output", 
            "test_output",
            "demo_run_output",
            "masking_demo_output"
        ]
        
        for dir_name in specific_dirs:
            dir_path = self.test_data_dir / dir_name
            if dir_path.exists():
                json_files = list(dir_path.glob("*.json"))
                processed_files.extend(json_files)
        
        return list(set(processed_files))  # Remove duplicates
    
    def _test_single_file(self, file_path: Path) -> Dict[str, Any]:
        """Test analysis on a single processed data file"""
        logger.info(f"Testing file: {file_path}")
        
        start_time = time.time()
        
        try:
            # Load processed data
            with open(file_path, 'r', encoding='utf-8') as f:
                processed_data = json.load(f)
            
            # Perform analysis
            analysis_result = self.analyzer.analyze_single_dataset(processed_data)
            
            # Generate reports
            reports = self.report_generator.generate_all_formats(
                analysis_result, 
                f"test_report_{file_path.stem}"
            )
            
            # Validate results
            validation_result = self._validate_analysis_result(analysis_result)
            
            processing_time = time.time() - start_time
            
            return {
                'file_path': str(file_path),
                'success': True,
                'processing_time': processing_time,
                'analysis_result': analysis_result,
                'reports_generated': reports,
                'validation': validation_result,
                'data_summary': self._summarize_test_data(processed_data)
            }
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"Test failed for {file_path}: {e}")
            
            return {
                'file_path': str(file_path),
                'success': False,
                'processing_time': processing_time,
                'error': str(e)
            }
    
    def _validate_analysis_result(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Validate analysis result structure and content"""
        validation = {
            'structure_valid': True,
            'missing_fields': [],
            'content_quality': 'good',
            'issues': []
        }
        
        # Check required fields
        required_fields = [
            'report_title', 'executive_summary', 'data_overview',
            'threat_findings', 'compliance_insights', 'behavioral_patterns',
            'recommendations', 'confidence_scores'
        ]
        
        for field in required_fields:
            if field not in analysis_result:
                validation['missing_fields'].append(field)
                validation['structure_valid'] = False
        
        # Check content quality
        if analysis_result.get('executive_summary', '').strip() == '':
            validation['issues'].append('Empty executive summary')
            validation['content_quality'] = 'poor'
        
        if len(analysis_result.get('recommendations', [])) == 0:
            validation['issues'].append('No recommendations provided')
            validation['content_quality'] = 'poor'
        
        # Check confidence scores
        confidence_scores = analysis_result.get('confidence_scores', {})
        if not confidence_scores:
            validation['issues'].append('No confidence scores provided')
            validation['content_quality'] = 'poor'
        
        return validation
    
    def _summarize_test_data(self, processed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize test data for reporting"""
        summary = {
            'file_type': 'unknown',
            'pii_count': 0,
            'security_findings': 0,
            'content_length': 0
        }
        
        # Extract file info
        if 'file_info' in processed_data:
            file_info = processed_data['file_info']
            summary['file_type'] = file_info.get('file_type', 'unknown')
        
        # Count PII detections
        if 'pii_detections' in processed_data:
            summary['pii_count'] = len(processed_data['pii_detections'])
        elif 'processing_summary' in processed_data:
            summary['pii_count'] = processed_data['processing_summary'].get('total_pii_detected', 0)
        
        # Count security findings
        if 'security_findings' in processed_data:
            summary['security_findings'] = len(processed_data['security_findings'])
        elif 'processing_summary' in processed_data:
            summary['security_findings'] = processed_data['processing_summary'].get('total_security_findings', 0)
        
        # Calculate content length
        if 'content_extraction' in processed_data:
            content = processed_data['content_extraction']
            if isinstance(content, dict) and 'page_texts' in content:
                combined_text = " ".join(content['page_texts'].values())
                summary['content_length'] = len(combined_text)
        
        return summary
    
    def _calculate_performance_metrics(self, test_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate performance metrics from test results"""
        successful_tests = [t for t in test_results if t.get('success', False)]
        
        if not successful_tests:
            return {'error': 'No successful tests to analyze'}
        
        processing_times = [t.get('processing_time', 0) for t in successful_tests]
        
        return {
            'total_tests': len(test_results),
            'successful_tests': len(successful_tests),
            'success_rate': len(successful_tests) / len(test_results) if test_results else 0,
            'average_processing_time': sum(processing_times) / len(processing_times),
            'min_processing_time': min(processing_times),
            'max_processing_time': max(processing_times),
            'total_processing_time': sum(processing_times)
        }
    
    def _save_test_results(self, test_results: Dict[str, Any]):
        """Save test results to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = self.results_dir / f"integration_test_results_{timestamp}.json"
        
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(test_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Test results saved to: {results_file}")
    
    def test_analysis_types(self) -> Dict[str, Any]:
        """Test different analysis types"""
        logger.info("Testing different analysis types")
        
        # Use a sample processed data file
        sample_file = self._find_sample_data_file()
        if not sample_file:
            return {'error': 'No sample data file found for analysis type testing'}
        
        with open(sample_file, 'r', encoding='utf-8') as f:
            sample_data = json.load(f)
        
        analysis_types = ['comprehensive', 'threat_focused', 'compliance_focused']
        results = {}
        
        for analysis_type in analysis_types:
            try:
                logger.info(f"Testing analysis type: {analysis_type}")
                result = self.analyzer.analyze_single_dataset(sample_data, analysis_type)
                results[analysis_type] = {
                    'success': True,
                    'result': result,
                    'findings_count': len(result.get('threat_findings', [])),
                    'compliance_count': len(result.get('compliance_insights', [])),
                    'recommendations_count': len(result.get('recommendations', []))
                }
            except Exception as e:
                logger.error(f"Analysis type {analysis_type} failed: {e}")
                results[analysis_type] = {
                    'success': False,
                    'error': str(e)
                }
        
        return results
    
    def _find_sample_data_file(self) -> Optional[Path]:
        """Find a sample data file for testing"""
        processed_files = self._find_processed_data_files()
        return processed_files[0] if processed_files else None
    
    def benchmark_performance(self, iterations: int = 5) -> Dict[str, Any]:
        """Benchmark performance with multiple iterations"""
        logger.info(f"Starting performance benchmark with {iterations} iterations")
        
        sample_file = self._find_sample_data_file()
        if not sample_file:
            return {'error': 'No sample data file found for benchmarking'}
        
        with open(sample_file, 'r', encoding='utf-8') as f:
            sample_data = json.load(f)
        
        benchmark_results = {
            'iterations': iterations,
            'processing_times': [],
            'analysis_results': [],
            'average_time': 0,
            'min_time': 0,
            'max_time': 0
        }
        
        for i in range(iterations):
            try:
                start_time = time.time()
                result = self.analyzer.analyze_single_dataset(sample_data)
                processing_time = time.time() - start_time
                
                benchmark_results['processing_times'].append(processing_time)
                benchmark_results['analysis_results'].append({
                    'iteration': i + 1,
                    'success': True,
                    'findings_count': len(result.get('threat_findings', [])),
                    'processing_time': processing_time
                })
                
                logger.info(f"Benchmark iteration {i + 1}: {processing_time:.2f}s")
                
            except Exception as e:
                logger.error(f"Benchmark iteration {i + 1} failed: {e}")
                benchmark_results['analysis_results'].append({
                    'iteration': i + 1,
                    'success': False,
                    'error': str(e)
                })
        
        # Calculate statistics
        if benchmark_results['processing_times']:
            benchmark_results['average_time'] = sum(benchmark_results['processing_times']) / len(benchmark_results['processing_times'])
            benchmark_results['min_time'] = min(benchmark_results['processing_times'])
            benchmark_results['max_time'] = max(benchmark_results['processing_times'])
        
        # Save benchmark results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        benchmark_file = self.results_dir / f"performance_benchmark_{timestamp}.json"
        
        with open(benchmark_file, 'w', encoding='utf-8') as f:
            json.dump(benchmark_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Benchmark completed. Average time: {benchmark_results['average_time']:.2f}s")
        return benchmark_results

def main():
    """Run the integration test suite"""
    print("🔧 Gemini Integration Layer - Test Suite")
    print("=" * 50)
    
    # Initialize test suite
    test_suite = IntegrationTestSuite()
    
    # Setup components
    gemini_api_key = os.getenv('GEMINI_API_KEY')
    if not gemini_api_key:
        print("⚠️  Warning: GEMINI_API_KEY not set. Tests will use fallback mode.")
    
    if not test_suite.setup_components(gemini_api_key):
        print("❌ Failed to setup components. Exiting.")
        return
    
    print("✅ Components initialized successfully")
    
    # Run integration tests
    print("\n🧪 Running integration tests...")
    integration_results = test_suite.test_with_existing_data()
    
    print(f"✅ Integration tests completed:")
    print(f"   - Success: {integration_results['success_count']}")
    print(f"   - Failures: {integration_results['failure_count']}")
    
    if integration_results.get('performance_metrics'):
        metrics = integration_results['performance_metrics']
        print(f"   - Average processing time: {metrics.get('average_processing_time', 0):.2f}s")
        print(f"   - Success rate: {metrics.get('success_rate', 0):.1%}")
    
    # Test different analysis types
    print("\n🔍 Testing different analysis types...")
    analysis_results = test_suite.test_analysis_types()
    
    for analysis_type, result in analysis_results.items():
        if result.get('success'):
            print(f"   ✅ {analysis_type}: {result.get('findings_count', 0)} findings")
        else:
            print(f"   ❌ {analysis_type}: {result.get('error', 'Unknown error')}")
    
    # Run performance benchmark
    print("\n⚡ Running performance benchmark...")
    benchmark_results = test_suite.benchmark_performance(iterations=3)
    
    if 'error' not in benchmark_results:
        print(f"✅ Benchmark completed:")
        print(f"   - Average time: {benchmark_results['average_time']:.2f}s")
        print(f"   - Min time: {benchmark_results['min_time']:.2f}s")
        print(f"   - Max time: {benchmark_results['max_time']:.2f}s")
    
    print(f"\n📊 Test results saved to: {test_suite.results_dir}")
    print("🎉 Integration test suite completed!")

if __name__ == "__main__":
    main()
