#!/usr/bin/env python3
"""
Gemini Integration Layer - Main Integration Script
Demonstrates how to integrate the Gemini Insight Layer with existing backend

This script shows:
1. How to use existing processed data with Gemini analysis
2. Complete workflow from data processing to insight reports
3. Integration with comprehensive_file_processor.py
4. Real-world usage examples
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path
import sys

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

# Import existing backend components
try:
    from comprehensive_file_processor import ComprehensiveFileProcessor
    BACKEND_AVAILABLE = True
except ImportError:
    BACKEND_AVAILABLE = False
    logging.warning("ComprehensiveFileProcessor not available")

# Import Gemini Integration Layer components
from enhanced_insight_analyzer import EnhancedInsightAnalyzer, AnalysisConfig
from advanced_report_generator import AdvancedReportGenerator, ReportConfig
from security_analysis_prompts import get_prompt_by_type

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GeminiIntegrationWorkflow:
    """
    Complete workflow integrating existing backend with Gemini Insight Layer
    
    Workflow:
    1. Process files with existing backend
    2. Analyze processed data with Gemini
    3. Generate comprehensive insight reports
    4. Provide actionable recommendations
    """
    
    def __init__(self, gemini_api_key: str = None):
        """
        Initialize the integration workflow
        
        Args:
            gemini_api_key: Google Gemini API key
        """
        self.gemini_api_key = gemini_api_key or os.getenv('GEMINI_API_KEY')
        
        # Initialize components
        self.file_processor = None
        self.insight_analyzer = None
        self.report_generator = None
        
        self._initialize_components()
        
        logger.info("Gemini Integration Workflow initialized")
    
    def _initialize_components(self):
        """Initialize all required components"""
        try:
            # Initialize existing file processor
            if BACKEND_AVAILABLE:
                self.file_processor = ComprehensiveFileProcessor(
                    gemini_api_key=self.gemini_api_key
                )
                logger.info("Existing file processor initialized")
            else:
                logger.warning("Existing file processor not available")
            
            # Initialize Gemini Insight Analyzer
            config = AnalysisConfig(
                analysis_type='comprehensive',
                model_name='gemini-1.5-pro',
                max_retries=3,
                temperature=0.1
            )
            self.insight_analyzer = EnhancedInsightAnalyzer(
                api_key=self.gemini_api_key,
                config=config
            )
            
            # Initialize Report Generator
            report_config = ReportConfig(
                output_dir="gemini_insight_reports",
                company_name="Security Analysis Company",
                analyst_name="AI Security Analyst",
                confidentiality_level="CONFIDENTIAL"
            )
            self.report_generator = AdvancedReportGenerator(report_config)
            
            logger.info("All components initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize components: {e}")
            raise
    
    def process_and_analyze_file(self, 
                               file_path: str,
                               analysis_type: str = 'comprehensive',
                               generate_reports: bool = True) -> Dict[str, Any]:
        """
        Complete workflow: process file and generate insights
        
        Args:
            file_path: Path to file to process
            analysis_type: Type of analysis to perform
            generate_reports: Whether to generate reports
            
        Returns:
            Complete workflow results
        """
        logger.info(f"Starting complete workflow for file: {file_path}")
        
        workflow_results = {
            'file_path': file_path,
            'workflow_timestamp': datetime.now().isoformat(),
            'steps_completed': [],
            'success': False,
            'error': None
        }
        
        try:
            # Step 1: Process file with existing backend
            if self.file_processor:
                logger.info("Step 1: Processing file with existing backend")
                processed_data = self.file_processor.process_single_file(
                    file_path, 
                    Path(file_path).stem,
                    "temp_processing_output"
                )
                workflow_results['steps_completed'].append('file_processing')
                workflow_results['processed_data'] = processed_data
            else:
                # Use existing processed data if available
                logger.info("Step 1: Using existing processed data")
                processed_data = self._load_existing_processed_data(file_path)
                if not processed_data:
                    raise ValueError("No existing processed data found and file processor not available")
                workflow_results['steps_completed'].append('data_loading')
                workflow_results['processed_data'] = processed_data
            
            # Step 2: Analyze with Gemini
            logger.info("Step 2: Analyzing data with Gemini")
            analysis_result = self.insight_analyzer.analyze_single_dataset(
                processed_data, 
                analysis_type
            )
            workflow_results['steps_completed'].append('gemini_analysis')
            workflow_results['analysis_result'] = analysis_result
            
            # Step 3: Generate reports
            if generate_reports:
                logger.info("Step 3: Generating insight reports")
                reports = self.report_generator.generate_all_formats(
                    analysis_result,
                    f"insight_report_{Path(file_path).stem}"
                )
                workflow_results['steps_completed'].append('report_generation')
                workflow_results['reports'] = reports
            
            workflow_results['success'] = True
            logger.info("Complete workflow finished successfully")
            
        except Exception as e:
            logger.error(f"Workflow failed: {e}")
            workflow_results['error'] = str(e)
            workflow_results['success'] = False
        
        return workflow_results
    
    def _load_existing_processed_data(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Load existing processed data for the file"""
        file_name = Path(file_path).stem
        
        # Look for existing processing reports
        search_patterns = [
            f"{file_name}_processing_report.json",
            f"{file_name}_analysis.json",
            f"{file_name}_results.json"
        ]
        
        # Search in common output directories
        search_dirs = [
            Path(__file__).parent,
            Path(__file__).parent / "demo_output",
            Path(__file__).parent / "web_output",
            Path(__file__).parent / "test_output"
        ]
        
        for search_dir in search_dirs:
            if search_dir.exists():
                for pattern in search_patterns:
                    potential_file = search_dir / pattern
                    if potential_file.exists():
                        try:
                            with open(potential_file, 'r', encoding='utf-8') as f:
                                return json.load(f)
                        except Exception as e:
                            logger.warning(f"Failed to load {potential_file}: {e}")
        
        return None
    
    def analyze_existing_processed_data(self, 
                                      processed_data_path: str,
                                      analysis_type: str = 'comprehensive') -> Dict[str, Any]:
        """
        Analyze existing processed data file
        
        Args:
            processed_data_path: Path to existing processed data JSON file
            analysis_type: Type of analysis to perform
            
        Returns:
            Analysis results
        """
        logger.info(f"Analyzing existing processed data: {processed_data_path}")
        
        try:
            # Load processed data
            with open(processed_data_path, 'r', encoding='utf-8') as f:
                processed_data = json.load(f)
            
            # Analyze with Gemini
            analysis_result = self.insight_analyzer.analyze_single_dataset(
                processed_data, 
                analysis_type
            )
            
            # Generate reports
            reports = self.report_generator.generate_all_formats(
                analysis_result,
                f"analysis_{Path(processed_data_path).stem}"
            )
            
            return {
                'success': True,
                'processed_data': processed_data,
                'analysis_result': analysis_result,
                'reports': reports,
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'analysis_timestamp': datetime.now().isoformat()
            }
    
    def batch_analyze_processed_files(self, 
                                   processed_data_dir: str,
                                   analysis_type: str = 'comprehensive') -> Dict[str, Any]:
        """
        Batch analyze multiple processed data files
        
        Args:
            processed_data_dir: Directory containing processed data files
            analysis_type: Type of analysis to perform
            
        Returns:
            Batch analysis results
        """
        logger.info(f"Starting batch analysis of processed files in: {processed_data_dir}")
        
        data_dir = Path(processed_data_dir)
        if not data_dir.exists():
            return {'error': f"Directory not found: {processed_data_dir}"}
        
        # Find JSON files
        json_files = list(data_dir.glob("*.json"))
        if not json_files:
            return {'error': f"No JSON files found in: {processed_data_dir}"}
        
        batch_results = {
            'analysis_timestamp': datetime.now().isoformat(),
            'total_files': len(json_files),
            'successful_analyses': 0,
            'failed_analyses': 0,
            'results': []
        }
        
        for json_file in json_files:
            try:
                logger.info(f"Analyzing: {json_file.name}")
                result = self.analyze_existing_processed_data(str(json_file), analysis_type)
                
                batch_results['results'].append({
                    'file': json_file.name,
                    'success': result['success'],
                    'analysis_result': result.get('analysis_result'),
                    'reports': result.get('reports', {}),
                    'error': result.get('error')
                })
                
                if result['success']:
                    batch_results['successful_analyses'] += 1
                else:
                    batch_results['failed_analyses'] += 1
                    
            except Exception as e:
                logger.error(f"Failed to analyze {json_file.name}: {e}")
                batch_results['results'].append({
                    'file': json_file.name,
                    'success': False,
                    'error': str(e)
                })
                batch_results['failed_analyses'] += 1
        
        logger.info(f"Batch analysis completed. Success: {batch_results['successful_analyses']}, Failed: {batch_results['failed_analyses']}")
        return batch_results
    
    def demonstrate_analysis_types(self, sample_data_path: str) -> Dict[str, Any]:
        """
        Demonstrate different analysis types on sample data
        
        Args:
            sample_data_path: Path to sample processed data
            
        Returns:
            Results for all analysis types
        """
        logger.info("Demonstrating different analysis types")
        
        try:
            with open(sample_data_path, 'r', encoding='utf-8') as f:
                sample_data = json.load(f)
        except Exception as e:
            return {'error': f"Failed to load sample data: {e}"}
        
        analysis_types = ['comprehensive', 'threat_focused', 'compliance_focused']
        results = {}
        
        for analysis_type in analysis_types:
            try:
                logger.info(f"Running {analysis_type} analysis")
                analysis_result = self.insight_analyzer.analyze_single_dataset(
                    sample_data, 
                    analysis_type
                )
                
                # Generate reports for this analysis type
                reports = self.report_generator.generate_all_formats(
                    analysis_result,
                    f"{analysis_type}_analysis_sample"
                )
                
                results[analysis_type] = {
                    'success': True,
                    'analysis_result': analysis_result,
                    'reports': reports,
                    'summary': {
                        'threat_findings': len(analysis_result.get('threat_findings', [])),
                        'compliance_insights': len(analysis_result.get('compliance_insights', [])),
                        'behavioral_patterns': len(analysis_result.get('behavioral_patterns', [])),
                        'recommendations': len(analysis_result.get('recommendations', [])),
                        'confidence': analysis_result.get('confidence_scores', {}).get('overall', 'N/A')
                    }
                }
                
            except Exception as e:
                logger.error(f"{analysis_type} analysis failed: {e}")
                results[analysis_type] = {
                    'success': False,
                    'error': str(e)
                }
        
        return results

def main():
    """Main demonstration script"""
    print("🚀 Gemini Integration Layer - Main Integration Script")
    print("=" * 60)
    
    # Check for Gemini API key
    gemini_api_key = os.getenv('GEMINI_API_KEY')
    if not gemini_api_key:
        print("⚠️  Warning: GEMINI_API_KEY not set.")
        print("   Set your API key: export GEMINI_API_KEY='your_api_key_here'")
        print("   Analysis will use fallback mode.")
    
    # Initialize workflow
    try:
        workflow = GeminiIntegrationWorkflow(gemini_api_key)
        print("✅ Gemini Integration Workflow initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize workflow: {e}")
        return
    
    # Find sample processed data files
    sample_files = []
    search_dirs = [
        Path(__file__).parent / "demo_output",
        Path(__file__).parent / "web_output",
        Path(__file__).parent
    ]
    
    for search_dir in search_dirs:
        if search_dir.exists():
            json_files = list(search_dir.glob("*processing_report.json"))
            sample_files.extend(json_files[:2])  # Limit to 2 files per directory
    
    if not sample_files:
        print("❌ No sample processed data files found.")
        print("   Please ensure you have processed data files in demo_output/ or web_output/")
        return
    
    print(f"📁 Found {len(sample_files)} sample files for analysis")
    
    # Demonstrate analysis on first sample file
    sample_file = sample_files[0]
    print(f"\n🔍 Analyzing sample file: {sample_file.name}")
    
    try:
        result = workflow.analyze_existing_processed_data(str(sample_file))
        
        if result['success']:
            print("✅ Analysis completed successfully!")
            
            analysis_result = result['analysis_result']
            print(f"   📊 Report Title: {analysis_result.get('report_title', 'N/A')}")
            print(f"   🎯 Threat Findings: {len(analysis_result.get('threat_findings', []))}")
            print(f"   📋 Compliance Insights: {len(analysis_result.get('compliance_insights', []))}")
            print(f"   🔄 Behavioral Patterns: {len(analysis_result.get('behavioral_patterns', []))}")
            print(f"   💡 Recommendations: {len(analysis_result.get('recommendations', []))}")
            
            confidence = analysis_result.get('confidence_scores', {}).get('overall', 'N/A')
            print(f"   🎯 Overall Confidence: {confidence}")
            
            # Show generated reports
            reports = result.get('reports', {})
            if reports:
                print(f"\n📄 Generated Reports:")
                for format_type, file_path in reports.items():
                    print(f"   - {format_type.upper()}: {file_path}")
        else:
            print(f"❌ Analysis failed: {result.get('error', 'Unknown error')}")
    
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
    
    # Demonstrate different analysis types
    print(f"\n🔬 Demonstrating different analysis types...")
    
    try:
        analysis_demo = workflow.demonstrate_analysis_types(str(sample_file))
        
        for analysis_type, result in analysis_demo.items():
            if result.get('success'):
                summary = result.get('summary', {})
                print(f"   ✅ {analysis_type}:")
                print(f"      - Findings: {summary.get('threat_findings', 0)}")
                print(f"      - Compliance: {summary.get('compliance_insights', 0)}")
                print(f"      - Patterns: {summary.get('behavioral_patterns', 0)}")
                print(f"      - Confidence: {summary.get('confidence', 'N/A')}")
            else:
                print(f"   ❌ {analysis_type}: {result.get('error', 'Unknown error')}")
    
    except Exception as e:
        print(f"❌ Analysis type demonstration failed: {e}")
    
    # Show integration with existing backend
    if BACKEND_AVAILABLE:
        print(f"\n🔧 Testing integration with existing backend...")
        
        # Look for sample files to process
        sample_input_files = []
        for ext in ['.pdf', '.jpg', '.png', '.pptx', '.xlsx']:
            files = list(Path(__file__).parent.glob(f"demo_pii_document{ext}"))
            sample_input_files.extend(files)
        
        if sample_input_files:
            sample_input = sample_input_files[0]
            print(f"   📁 Processing sample file: {sample_input.name}")
            
            try:
                workflow_result = workflow.process_and_analyze_file(str(sample_input))
                
                if workflow_result['success']:
                    print("   ✅ Complete workflow successful!")
                    print(f"      - Steps completed: {', '.join(workflow_result['steps_completed'])}")
                    
                    analysis_result = workflow_result.get('analysis_result', {})
                    print(f"      - Analysis confidence: {analysis_result.get('confidence_scores', {}).get('overall', 'N/A')}")
                else:
                    print(f"   ❌ Workflow failed: {workflow_result.get('error', 'Unknown error')}")
            
            except Exception as e:
                print(f"   ❌ Workflow test failed: {e}")
        else:
            print("   ⚠️  No sample input files found for backend integration test")
    
    print(f"\n🎉 Gemini Integration Layer demonstration completed!")
    print(f"📊 Check the 'gemini_insight_reports' directory for generated reports")
    print(f"🔗 Integration ready for production use!")

if __name__ == "__main__":
    main()
