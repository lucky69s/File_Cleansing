#!/usr/bin/env python3
"""
Command Line Interface for File Processing Pipeline
"""

import argparse
import sys
import os
import json
import logging
from typing import List, Optional
from pathlib import Path
import time

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.core.pipeline import FileProcessingPipeline
from src.core.audit_logger import AuditLogger
from src.core.reporting import ReportGenerator, ReportConfig

logger = logging.getLogger(__name__)


class CLIProcessor:
    """Command line interface for the file processing pipeline"""
    
    def __init__(self):
        """Initialize CLI processor"""
        self.pipeline = None
        self.audit_logger = None
        self.report_generator = None
    
    def setup_logging(self, verbose: bool = False):
        """Setup logging configuration"""
        level = logging.DEBUG if verbose else logging.INFO
        logging.basicConfig(
            level=level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(sys.stdout),
                logging.FileHandler('pipeline.log')
            ]
        )
    
    def initialize_pipeline(self, 
                          gemini_api_key: str = None,
                          yolo_model_path: str = 'yolov8n.pt',
                          template_paths: List[str] = None,
                          audit_db_path: str = 'audit.db',
                          enable_verification: bool = True,
                          max_workers: int = 4):
        """Initialize the processing pipeline"""
        try:
            self.pipeline = FileProcessingPipeline(
                gemini_api_key=gemini_api_key,
                yolo_model_path=yolo_model_path,
                template_paths=template_paths,
                audit_db_path=audit_db_path,
                enable_verification=enable_verification,
                enable_parallel_processing=True,
                max_workers=max_workers
            )
            
            self.audit_logger = AuditLogger(db_path=audit_db_path)
            self.report_generator = ReportGenerator()
            
            logger.info("Pipeline initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize pipeline: {e}")
            return False
    
    def process_single_file(self, 
                           file_path: str,
                           output_dir: str = None,
                           verbose: bool = False) -> bool:
        """Process a single file"""
        if not self.pipeline:
            logger.error("Pipeline not initialized")
            return False
        
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return False
        
        logger.info(f"Processing file: {file_path}")
        
        try:
            start_time = time.time()
            
            results = self.pipeline.process_single_file(
                file_path=file_path,
                output_dir=output_dir
            )
            
            processing_time = time.time() - start_time
            
            if 'error' in results:
                logger.error(f"Processing failed: {results['error']}")
                return False
            
            # Display results
            self._display_processing_results(results, verbose)
            
            logger.info(f"Processing completed in {processing_time:.2f} seconds")
            return True
            
        except Exception as e:
            logger.error(f"Processing failed: {e}")
            return False
    
    def process_batch_files(self, 
                           file_paths: List[str],
                           output_dir: str = None,
                           verbose: bool = False) -> bool:
        """Process multiple files in batch"""
        if not self.pipeline:
            logger.error("Pipeline not initialized")
            return False
        
        # Validate file paths
        valid_files = []
        for file_path in file_paths:
            if os.path.exists(file_path):
                valid_files.append(file_path)
            else:
                logger.warning(f"File not found: {file_path}")
        
        if not valid_files:
            logger.error("No valid files to process")
            return False
        
        logger.info(f"Processing {len(valid_files)} files in batch")
        
        try:
            start_time = time.time()
            
            def progress_callback(completed, total, current_file):
                progress = (completed / total) * 100
                print(f"\rProgress: {completed}/{total} ({progress:.1f}%) - {os.path.basename(current_file)}", end='', flush=True)
            
            results = self.pipeline.process_batch_files(
                file_paths=valid_files,
                output_dir=output_dir,
                progress_callback=progress_callback
            )
            
            processing_time = time.time() - start_time
            
            # Display batch results
            self._display_batch_results(results, verbose)
            
            logger.info(f"Batch processing completed in {processing_time:.2f} seconds")
            return True
            
        except Exception as e:
            logger.error(f"Batch processing failed: {e}")
            return False
    
    def generate_report(self, 
                       report_type: str = 'processing',
                       start_date: str = None,
                       end_date: str = None,
                       output_format: str = 'json',
                       output_file: str = None) -> bool:
        """Generate processing report"""
        if not self.pipeline:
            logger.error("Pipeline not initialized")
            return False
        
        logger.info(f"Generating {report_type} report")
        
        try:
            report = self.pipeline.generate_comprehensive_report(
                start_date=start_date,
                end_date=end_date,
                report_type=report_type
            )
            
            if output_file:
                # Save report to specified file
                with open(output_file, 'w') as f:
                    json.dump(report, f, indent=2)
                logger.info(f"Report saved to: {output_file}")
            else:
                # Display report summary
                self._display_report_summary(report)
            
            return True
            
        except Exception as e:
            logger.error(f"Report generation failed: {e}")
            return False
    
    def show_pipeline_status(self) -> bool:
        """Show pipeline status and component health"""
        if not self.pipeline:
            logger.error("Pipeline not initialized")
            return False
        
        try:
            status = self.pipeline.get_pipeline_status()
            self._display_pipeline_status(status)
            return True
            
        except Exception as e:
            logger.error(f"Failed to get pipeline status: {e}")
            return False
    
    def _display_processing_results(self, results: dict, verbose: bool = False):
        """Display processing results"""
        print("\n" + "="*60)
        print("PROCESSING RESULTS")
        print("="*60)
        
        # File info
        file_info = results.get('file_info', {})
        print(f"File: {file_info.get('filename', 'Unknown')}")
        print(f"Type: {file_info.get('file_type', 'Unknown')}")
        print(f"Size: {file_info.get('file_size', 0):,} bytes")
        print(f"Processing Time: {file_info.get('processing_time', 0):.2f} seconds")
        
        # Processing summary
        summary = results.get('processing_summary', {})
        print(f"\nDetection Results:")
        print(f"  PII Items Detected: {summary.get('total_pii_detected', 0)}")
        print(f"  Logos Detected: {summary.get('total_logos_detected', 0)}")
        print(f"  Security Findings: {summary.get('total_security_findings', 0)}")
        print(f"  Verification Accuracy: {summary.get('verification_accuracy', 0):.1%}")
        print(f"  Redaction Applied: {'Yes' if summary.get('redaction_applied', False) else 'No'}")
        
        # Output files
        output_files = results.get('output_files', {})
        if output_files:
            print(f"\nOutput Files:")
            for file_type, file_path in output_files.items():
                print(f"  {file_type}: {file_path}")
        
        if verbose:
            # Detailed results
            print(f"\nDetailed Results:")
            
            # PII detections
            pii_detections = results.get('pii_detections', [])
            if pii_detections:
                print(f"\nPII Detections:")
                for detection in pii_detections:
                    print(f"  - {detection.get('text', 'Unknown')} ({detection.get('pii_type', 'unknown')}) - Confidence: {detection.get('confidence', 0):.2f}")
            
            # Logo detections
            logo_detections = results.get('logo_detections', [])
            if logo_detections:
                print(f"\nLogo Detections:")
                for detection in logo_detections:
                    print(f"  - {detection.get('class_name', 'Unknown')} - Confidence: {detection.get('confidence', 0):.2f}")
            
            # Security findings
            security_findings = results.get('security_findings', [])
            if security_findings:
                print(f"\nSecurity Findings:")
                for finding in security_findings:
                    print(f"  - {finding.get('category', 'Unknown')}: {finding.get('match', 'Unknown')}")
    
    def _display_batch_results(self, results: dict, verbose: bool = False):
        """Display batch processing results"""
        print("\n" + "="*60)
        print("BATCH PROCESSING RESULTS")
        print("="*60)
        
        batch_info = results.get('batch_info', {})
        summary = results.get('summary', {})
        
        print(f"Total Files: {batch_info.get('total_files', 0)}")
        print(f"Successful: {summary.get('successful', 0)}")
        print(f"Failed: {summary.get('failed', 0)}")
        print(f"Success Rate: {summary.get('success_rate', 0):.1f}%")
        print(f"Total Processing Time: {batch_info.get('total_processing_time', 0):.2f} seconds")
        
        print(f"\nDetection Summary:")
        print(f"  Total PII Detected: {summary.get('total_pii_detected', 0)}")
        print(f"  Total Logos Detected: {summary.get('total_logos_detected', 0)}")
        print(f"  Total Security Findings: {summary.get('total_security_findings', 0)}")
        
        if verbose:
            # Individual file results
            files_processed = results.get('files_processed', {})
            print(f"\nIndividual File Results:")
            for file_path, file_result in files_processed.items():
                filename = os.path.basename(file_path)
                if 'error' in file_result:
                    print(f"  {filename}: FAILED - {file_result['error']}")
                else:
                    file_info = file_result.get('file_info', {})
                    processing_summary = file_result.get('processing_summary', {})
                    print(f"  {filename}: SUCCESS - {processing_summary.get('total_pii_detected', 0)} PII, {processing_summary.get('total_logos_detected', 0)} logos")
        
        # Batch report path
        batch_report_path = results.get('batch_report_path')
        if batch_report_path:
            print(f"\nDetailed batch report saved to: {batch_report_path}")
    
    def _display_report_summary(self, report: dict):
        """Display report summary"""
        print("\n" + "="*60)
        print("REPORT SUMMARY")
        print("="*60)
        
        metadata = report.get('report_metadata', {})
        print(f"Report Type: {metadata.get('report_type', 'Unknown')}")
        print(f"Generated At: {metadata.get('generated_at', 'Unknown')}")
        print(f"Data Period: {metadata.get('data_period', {}).get('start', 'Unknown')} to {metadata.get('data_period', {}).get('end', 'Unknown')}")
        print(f"Total Records: {metadata.get('total_records', 0)}")
        
        # Executive summary
        executive_summary = report.get('executive_summary', {})
        if executive_summary:
            print(f"\nExecutive Summary:")
            print(f"  {executive_summary.get('overview', 'No overview available')}")
            
            highlights = executive_summary.get('highlights', [])
            if highlights:
                print(f"\nKey Highlights:")
                for highlight in highlights:
                    print(f"  • {highlight}")
        
        # Key metrics
        processing_metrics = report.get('processing_metrics', {})
        if processing_metrics:
            print(f"\nKey Metrics:")
            file_processing = processing_metrics.get('file_processing', {})
            if file_processing:
                print(f"  Files Processed: {file_processing.get('total_files', 0)}")
                print(f"  Success Rate: {file_processing.get('success_rate', 0):.1f}%")
            
            detection_metrics = processing_metrics.get('detection_metrics', {})
            if detection_metrics:
                print(f"  PII Detected: {detection_metrics.get('pii_detected', 0)}")
                print(f"  Logos Detected: {detection_metrics.get('logos_detected', 0)}")
                print(f"  Security Findings: {detection_metrics.get('security_findings', 0)}")
        
        # Report path
        report_path = report.get('report_path')
        if report_path:
            print(f"\nFull report saved to: {report_path}")
    
    def _display_pipeline_status(self, status: dict):
        """Display pipeline status"""
        print("\n" + "="*60)
        print("PIPELINE STATUS")
        print("="*60)
        
        print(f"Pipeline Initialized: {'Yes' if status.get('pipeline_initialized', False) else 'No'}")
        
        configuration = status.get('configuration', {})
        print(f"\nConfiguration:")
        print(f"  Gemini API Key: {'Configured' if configuration.get('gemini_api_key_configured', False) else 'Not configured'}")
        print(f"  Verification Enabled: {'Yes' if configuration.get('verification_enabled', False) else 'No'}")
        print(f"  Parallel Processing: {'Yes' if configuration.get('parallel_processing_enabled', False) else 'No'}")
        print(f"  Max Workers: {configuration.get('max_workers', 0)}")
        
        components = status.get('components', {})
        print(f"\nComponent Status:")
        for component_name, component_status in components.items():
            if isinstance(component_status, dict):
                status_text = component_status.get('status', 'Unknown')
                if status_text == 'error':
                    error_msg = component_status.get('error', 'Unknown error')
                    print(f"  {component_name}: ERROR - {error_msg}")
                else:
                    print(f"  {component_name}: {status_text.upper()}")
            else:
                print(f"  {component_name}: {component_status}")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Comprehensive File Processing Pipeline CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process a single file
  python cli.py process --file document.pdf --output-dir ./output --verbose
  
  # Process multiple files
  python cli.py process --files file1.pdf file2.jpg file3.docx --output-dir ./batch_output
  
  # Generate processing report
  python cli.py report --type processing --start-date 2024-01-01 --end-date 2024-01-31
  
  # Show pipeline status
  python cli.py status
  
  # Process with custom configuration
  python cli.py process --file document.pdf --gemini-key YOUR_API_KEY --max-workers 8
        """
    )
    
    # Global options
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose output')
    parser.add_argument('--gemini-key', help='Google Gemini API key')
    parser.add_argument('--yolo-model', default='yolov8n.pt', help='Path to YOLO model')
    parser.add_argument('--template-paths', nargs='*', help='Paths to template images for logo detection')
    parser.add_argument('--audit-db', default='audit.db', help='Path to audit database')
    parser.add_argument('--max-workers', type=int, default=4, help='Maximum number of worker threads')
    parser.add_argument('--no-verification', action='store_true', help='Disable Gemini verification')
    
    # Subcommands
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Process command
    process_parser = subparsers.add_parser('process', help='Process files')
    process_group = process_parser.add_mutually_exclusive_group(required=True)
    process_group.add_argument('--file', help='Single file to process')
    process_group.add_argument('--files', nargs='+', help='Multiple files to process')
    process_parser.add_argument('--output-dir', help='Output directory for processed files')
    
    # Report command
    report_parser = subparsers.add_parser('report', help='Generate reports')
    report_parser.add_argument('--type', choices=['processing', 'security', 'compliance'], 
                             default='processing', help='Type of report to generate')
    report_parser.add_argument('--start-date', help='Start date for report (YYYY-MM-DD)')
    report_parser.add_argument('--end-date', help='End date for report (YYYY-MM-DD)')
    report_parser.add_argument('--output-file', help='Output file for report')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Show pipeline status')
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Initialize CLI processor
    cli = CLIProcessor()
    cli.setup_logging(args.verbose)
    
    # Initialize pipeline
    enable_verification = not args.no_verification
    if not cli.initialize_pipeline(
        gemini_api_key=args.gemini_key,
        yolo_model_path=args.yolo_model,
        template_paths=args.template_paths,
        audit_db_path=args.audit_db,
        enable_verification=enable_verification,
        max_workers=args.max_workers
    ):
        logger.error("Failed to initialize pipeline")
        return 1
    
    # Execute command
    try:
        if args.command == 'process':
            if args.file:
                success = cli.process_single_file(
                    file_path=args.file,
                    output_dir=args.output_dir,
                    verbose=args.verbose
                )
            elif args.files:
                success = cli.process_batch_files(
                    file_paths=args.files,
                    output_dir=args.output_dir,
                    verbose=args.verbose
                )
            else:
                logger.error("No files specified")
                return 1
            
            return 0 if success else 1
        
        elif args.command == 'report':
            success = cli.generate_report(
                report_type=args.type,
                start_date=args.start_date,
                end_date=args.end_date,
                output_file=args.output_file
            )
            return 0 if success else 1
        
        elif args.command == 'status':
            success = cli.show_pipeline_status()
            return 0 if success else 1
        
        else:
            logger.error(f"Unknown command: {args.command}")
            return 1
    
    except KeyboardInterrupt:
        logger.info("Operation cancelled by user")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
