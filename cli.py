#!/usr/bin/env python3
"""
Command Line Interface for File Cleansing System
Production-ready CLI with comprehensive options
"""

import argparse
import sys
import os
import json
from pathlib import Path
from typing import List, Optional
import logging

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.pipeline import FileCleansingPipeline, CleansingConfig, create_pipeline
from src.audit_logger import create_audit_logger

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def setup_argument_parser() -> argparse.ArgumentParser:
    """Setup command line argument parser"""
    parser = argparse.ArgumentParser(
        description='Enterprise File Cleansing and PII Detection System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process a single file
  python cli.py process document.pdf --output cleaned_document.pdf
  
  # Process multiple files with custom config
  python cli.py process *.pdf --output-dir ./cleaned --confidence 0.8
  
  # Process with Gemini AI
  python cli.py process file.pdf --gemini --api-key YOUR_API_KEY
  
  # Generate compliance report
  python cli.py report --type gdpr --start-date 2024-01-01 --end-date 2024-12-31
  
  # View processing stats
  python cli.py stats --days 30
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Process command
    process_parser = subparsers.add_parser('process', help='Process files for PII detection and redaction')
    process_parser.add_argument('files', nargs='+', help='Files to process')
    process_parser.add_argument('--output', '-o', help='Output file path (for single file)')
    process_parser.add_argument('--output-dir', '-d', help='Output directory (for multiple files)')
    process_parser.add_argument('--confidence', type=float, default=0.7, help='Detection confidence threshold (0.0-1.0)')
    process_parser.add_argument('--method', choices=['black_mask', 'white_mask', 'blur', 'inpaint'], 
                               default='black_mask', help='Redaction method')
    process_parser.add_argument('--irreversible', action='store_true', help='Make redactions irreversible')
    process_parser.add_argument('--gemini', action='store_true', help='Use Google Gemini AI')
    process_parser.add_argument('--api-key', help='Google Gemini API key')
    process_parser.add_argument('--no-ml', action='store_true', help='Disable ML-based detection')
    process_parser.add_argument('--no-context', action='store_true', help='Disable context-aware detection')
    process_parser.add_argument('--no-audit', action='store_true', help='Disable audit logging')
    process_parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    # Report command
    report_parser = subparsers.add_parser('report', help='Generate compliance reports')
    report_parser.add_argument('--type', choices=['gdpr', 'sox', 'general'], default='general', 
                              help='Report type')
    report_parser.add_argument('--start-date', help='Start date (YYYY-MM-DD)')
    report_parser.add_argument('--end-date', help='End date (YYYY-MM-DD)')
    report_parser.add_argument('--output', '-o', help='Output file path')
    report_parser.add_argument('--format', choices=['json', 'csv'], default='json', help='Output format')
    
    # Stats command
    stats_parser = subparsers.add_parser('stats', help='View processing statistics')
    stats_parser.add_argument('--days', type=int, default=30, help='Number of days to include')
    stats_parser.add_argument('--output', '-o', help='Output file path')
    
    # Audit command
    audit_parser = subparsers.add_parser('audit', help='Audit and compliance operations')
    audit_parser.add_argument('--export', action='store_true', help='Export audit logs')
    audit_parser.add_argument('--cleanup', type=int, help='Cleanup logs older than N days')
    audit_parser.add_argument('--events', action='store_true', help='Show security events')
    audit_parser.add_argument('--severity', choices=['low', 'medium', 'high', 'critical'], 
                             help='Filter by severity')
    
    # Config command
    config_parser = subparsers.add_parser('config', help='Configuration management')
    config_parser.add_argument('--show', action='store_true', help='Show current configuration')
    config_parser.add_argument('--set', nargs=2, metavar=('KEY', 'VALUE'), help='Set configuration value')
    config_parser.add_argument('--file', help='Load configuration from file')
    
    return parser

def create_config_from_args(args) -> CleansingConfig:
    """Create configuration from command line arguments"""
    return CleansingConfig(
        use_regex=True,
        use_context=not args.no_context,
        use_ml=not args.no_ml,
        use_gemini=args.gemini,
        gemini_api_key=args.api_key,
        confidence_threshold=args.confidence,
        redaction_method=args.method,
        irreversible=args.irreversible,
        enable_audit_logging=not args.no_audit,
        audit_db_path='audit.db'
    )

def process_files_command(args):
    """Handle process files command"""
    logger.info("🔄 Starting file processing...")
    
    # Validate files
    valid_files = []
    for file_path in args.files:
        if os.path.exists(file_path):
            valid_files.append(file_path)
        else:
            logger.warning(f"⚠️ File not found: {file_path}")
    
    if not valid_files:
        logger.error("❌ No valid files to process")
        return 1
    
    # Create configuration
    config = create_config_from_args(args)
    
    # Create pipeline
    pipeline = create_pipeline(config)
    
    # Process files
    try:
        results = pipeline.process_files(
            valid_files, 
            args.output_dir,
            user_id='cli_user',
            ip_address='127.0.0.1',
            user_agent='CLI'
        )
        
        # Display results
        successful = sum(1 for r in results if r.success)
        total_pii = sum(len(r.pii_detections or []) for r in results)
        total_redactions = sum(r.redaction_count for r in results)
        
        print(f"\n📊 Processing Summary:")
        print(f"   Files processed: {successful}/{len(results)}")
        print(f"   PII detections: {total_pii}")
        print(f"   Redactions applied: {total_redactions}")
        
        if args.verbose:
            print(f"\n📄 Detailed Results:")
            for i, result in enumerate(results, 1):
                status = "✅" if result.success else "❌"
                print(f"   {i}. {status} {os.path.basename(result.original_file)}")
                if result.success:
                    print(f"      PII detected: {len(result.pii_detections or [])}")
                    print(f"      Redactions: {result.redaction_count}")
                    print(f"      Processing time: {result.processing_time:.2f}s")
                    if result.processed_file:
                        print(f"      Output: {result.processed_file}")
                else:
                    print(f"      Error: {result.error_message}")
        
        return 0 if successful == len(results) else 1
        
    except Exception as e:
        logger.error(f"❌ Processing failed: {e}")
        return 1

def report_command(args):
    """Handle report generation command"""
    logger.info("📊 Generating compliance report...")
    
    try:
        pipeline = create_pipeline()
        report = pipeline.generate_compliance_report(
            args.type, args.start_date, args.end_date
        )
        
        if not report:
            logger.error("❌ No data available for report generation")
            return 1
        
        # Output report
        if args.output:
            with open(args.output, 'w') as f:
                if args.format == 'json':
                    json.dump(report, f, indent=2)
                else:
                    # CSV format (simplified)
                    f.write(f"Report Type,{args.type}\n")
                    f.write(f"Period,{args.start_date} to {args.end_date}\n")
                    f.write(f"Generated,{report.get('generated_at', 'N/A')}\n")
            
            print(f"✅ Report saved to: {args.output}")
        else:
            print(json.dumps(report, indent=2))
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ Report generation failed: {e}")
        return 1

def stats_command(args):
    """Handle statistics command"""
    logger.info("📈 Retrieving processing statistics...")
    
    try:
        pipeline = create_pipeline()
        stats = pipeline.get_processing_stats()
        
        if not stats:
            logger.error("❌ No statistics available")
            return 1
        
        # Display stats
        print(f"\n📊 Processing Statistics (Last {args.days} days):")
        
        if 'daily_stats' in stats and stats['daily_stats']:
            total_files = sum(day.get('files_processed', 0) for day in stats['daily_stats'])
            total_pii = sum(day.get('total_pii_detected', 0) for day in stats['daily_stats'])
            avg_time = sum(day.get('avg_processing_time', 0) for day in stats['daily_stats']) / len(stats['daily_stats'])
            
            print(f"   Total files processed: {total_files}")
            print(f"   Total PII detected: {total_pii}")
            print(f"   Average processing time: {avg_time:.2f}s")
        
        if 'detection_stats' in stats:
            det_stats = stats['detection_stats']
            print(f"\n🔍 Detection Statistics:")
            print(f"   Total detections: {det_stats.get('total_detections', 0)}")
            print(f"   High confidence: {det_stats.get('high_confidence', 0)}")
            print(f"   Medium confidence: {det_stats.get('medium_confidence', 0)}")
            print(f"   Low confidence: {det_stats.get('low_confidence', 0)}")
            print(f"   False positives filtered: {det_stats.get('false_positives_filtered', 0)}")
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(stats, f, indent=2)
            print(f"\n✅ Statistics saved to: {args.output}")
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ Statistics retrieval failed: {e}")
        return 1

def audit_command(args):
    """Handle audit operations"""
    logger.info("🔍 Performing audit operations...")
    
    try:
        audit_logger = create_audit_logger()
        
        if args.export:
            output_file = audit_logger.export_audit_logs()
            if output_file:
                print(f"✅ Audit logs exported to: {output_file}")
            else:
                print("❌ Export failed")
                return 1
        
        if args.cleanup:
            deleted_count = audit_logger.cleanup_old_logs(args.cleanup)
            print(f"✅ Cleaned up {deleted_count} old audit logs")
        
        if args.events:
            events = audit_logger.get_security_events(args.severity)
            print(f"\n🚨 Security Events:")
            for event in events[:10]:  # Show first 10
                severity_emoji = {'low': '🟢', 'medium': '🟡', 'high': '🟠', 'critical': '🔴'}.get(event.get('severity', 'low'), '⚪')
                print(f"   {severity_emoji} {event.get('event_type', 'Unknown')} - {event.get('description', 'No description')}")
                print(f"      Time: {event.get('timestamp', 'Unknown')}")
                print(f"      Resolved: {'Yes' if event.get('resolved') else 'No'}")
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ Audit operation failed: {e}")
        return 1

def config_command(args):
    """Handle configuration management"""
    logger.info("⚙️ Managing configuration...")
    
    try:
        if args.show:
            config = CleansingConfig()
            print("\n📋 Current Configuration:")
            print(f"   Regex detection: {config.use_regex}")
            print(f"   Context detection: {config.use_context}")
            print(f"   ML detection: {config.use_ml}")
            print(f"   Gemini AI: {config.use_gemini}")
            print(f"   Confidence threshold: {config.confidence_threshold}")
            print(f"   Redaction method: {config.redaction_method}")
            print(f"   Irreversible redaction: {config.irreversible}")
            print(f"   Audit logging: {config.enable_audit_logging}")
        
        if args.set:
            key, value = args.set
            print(f"Setting {key} = {value}")
            # This would update a config file in a real implementation
        
        if args.file:
            print(f"Loading configuration from: {args.file}")
            # This would load config from file in a real implementation
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ Configuration operation failed: {e}")
        return 1

def main():
    """Main CLI entry point"""
    parser = setup_argument_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Set logging level
    if hasattr(args, 'verbose') and args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Route to appropriate command handler
    command_handlers = {
        'process': process_files_command,
        'report': report_command,
        'stats': stats_command,
        'audit': audit_command,
        'config': config_command
    }
    
    handler = command_handlers.get(args.command)
    if handler:
        return handler(args)
    else:
        logger.error(f"Unknown command: {args.command}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
