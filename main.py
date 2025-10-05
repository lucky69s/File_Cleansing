#!/usr/bin/env python3
"""
Main entry point for the Comprehensive File Processing Pipeline
"""

import os
import sys
import argparse
import logging
from pathlib import Path

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.core.pipeline import FileProcessingPipeline
from src.cli import CLIProcessor
from src.web_ui import WebUI

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Comprehensive File Processing Pipeline',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run web UI
  python main.py web
  
  # Run CLI
  python main.py cli process --file document.pdf
  
  # Run with custom configuration
  python main.py web --gemini-key YOUR_API_KEY --max-workers 8
        """
    )
    
    parser.add_argument('mode', choices=['web', 'cli'], help='Run mode: web UI or CLI')
    parser.add_argument('--gemini-key', help='Google Gemini API key')
    parser.add_argument('--yolo-model', default='yolov8n.pt', help='Path to YOLO model')
    parser.add_argument('--audit-db', default='audit.db', help='Path to audit database')
    parser.add_argument('--max-workers', type=int, default=4, help='Maximum number of workers')
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose logging')
    
    # Parse arguments
    args, remaining_args = parser.parse_known_args()
    
    # Setup logging
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Set environment variables
    if args.gemini_key:
        os.environ['GEMINI_API_KEY'] = args.gemini_key
    
    try:
        if args.mode == 'web':
            # Run web UI
            logger.info("Starting web UI...")
            
            # Import streamlit and run the web UI
            import streamlit.web.cli as stcli
            import sys
            
            # Set up streamlit arguments
            sys.argv = [
                'streamlit', 'run', 
                os.path.join(os.path.dirname(__file__), 'src', 'web_ui.py'),
                '--server.port', '8501',
                '--server.address', '0.0.0.0'
            ]
            
            # Run streamlit
            stcli.main()
            
        elif args.mode == 'cli':
            # Run CLI
            logger.info("Starting CLI...")
            
            # Pass remaining arguments to CLI
            sys.argv = ['cli'] + remaining_args
            
            # Import and run CLI
            from src.cli import main as cli_main
            cli_main()
    
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
