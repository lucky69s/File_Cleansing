#!/usr/bin/env python3
"""
Test Script for Logo Detection Algorithm - Demonstrates the complete processing flow
"""

import os
import logging
import cv2
import numpy as np
import fitz  # PyMuPDF
from PIL import Image
import json
import io
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

# Import our custom components
from src.core.logo_detector import ContourBasedLogoDetector, MultiMethodLogoDetector, LogoDetection

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class LogoDetectionTester:
    """Test class for logo detection algorithm"""
    
    def __init__(self):
        """Initialize the tester"""
        self.contour_detector = ContourBasedLogoDetector()
        self.multi_detector = MultiMethodLogoDetector(
            enable_contour=True,
            enable_yolo=False,
            enable_template=False,
            enable_features=False
        )
        
        logger.info("Logo Detection Tester initialized")
    
    def test_contour_detection(self, image_path: str) -> Dict:
        """
        Test contour-based logo detection on an image
        
        Args:
            image_path: Path to test image
            
        Returns:
            Test results
        """
        logger.info(f"Testing contour detection on: {image_path}")
        
        try:
            # Load image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not load image: {image_path}")
            
            # Run detection
            detections = self.contour_detector.detect(image)
            
            # Create visualization
            visualization = self._create_visualization(image, detections)
            
            # Save results
            results = {
                'image_path': image_path,
                'image_shape': image.shape,
                'detections': [
                    {
                        'bbox': detection.bbox,
                        'confidence': detection.confidence,
                        'method': detection.method,
                        'area': detection.area,
                        'center': detection.center
                    } for detection in detections
                ],
                'total_detections': len(detections),
                'detector_info': self.contour_detector.get_model_info()
            }
            
            logger.info(f"Found {len(detections)} logos using contour detection")
            return results, visualization
            
        except Exception as e:
            logger.error(f"Contour detection test failed: {e}")
            return {'error': str(e)}, None
    
    def test_pdf_processing(self, pdf_path: str) -> Dict:
        """
        Test complete PDF processing pipeline
        
        Args:
            pdf_path: Path to test PDF
            
        Returns:
            Processing results
        """
        logger.info(f"Testing PDF processing on: {pdf_path}")
        
        try:
            # Open PDF
            pdf_document = fitz.open(pdf_path)
            
            results = {
                'pdf_path': pdf_path,
                'page_count': len(pdf_document),
                'pages': {}
            }
            
            # Process each page
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                
                try:
                    # Render page to image with 2x zoom
                    mat = fitz.Matrix(2.0, 2.0)
                    pix = page.get_pixmap(matrix=mat)
                    img_data = pix.tobytes("png")
                    
                    # Convert to OpenCV format
                    pil_image = Image.open(io.BytesIO(img_data))
                    cv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
                    
                    # Detect logos
                    detections = self.contour_detector.detect(cv_image)
                    
                    # Scale coordinates back to original page size
                    scaled_detections = []
                    for detection in detections:
                        x1, y1, x2, y2 = detection.bbox
                        scaled_bbox = (x1 // 2, y1 // 2, x2 // 2, y2 // 2)
                        
                        scaled_detection = LogoDetection(
                            bbox=scaled_bbox,
                            confidence=detection.confidence,
                            class_name=detection.class_name,
                            method=detection.method,
                            area=detection.area // 4,
                            center=(scaled_bbox[0] + (scaled_bbox[2] - scaled_bbox[0]) // 2,
                                   scaled_bbox[1] + (scaled_bbox[3] - scaled_bbox[1]) // 2)
                        )
                        scaled_detections.append(scaled_detection)
                    
                    results['pages'][f'page_{page_num}'] = {
                        'page_number': page_num,
                        'dimensions': (page.rect.width, page.rect.height),
                        'detections': [
                            {
                                'bbox': d.bbox,
                                'confidence': d.confidence,
                                'method': d.method,
                                'area': d.area,
                                'center': d.center
                            } for d in scaled_detections
                        ],
                        'detection_count': len(scaled_detections)
                    }
                    
                    logger.info(f"Page {page_num}: Found {len(scaled_detections)} logos")
                    
                except Exception as e:
                    logger.error(f"Failed to process page {page_num}: {e}")
                    results['pages'][f'page_{page_num}'] = {
                        'page_number': page_num,
                        'error': str(e),
                        'detection_count': 0
                    }
            
            pdf_document.close()
            
            # Calculate totals
            total_logos = sum(page_data.get('detection_count', 0) 
                            for page_data in results['pages'].values())
            results['total_logos'] = total_logos
            
            logger.info(f"PDF processing completed: {total_logos} total logos found")
            return results
            
        except Exception as e:
            logger.error(f"PDF processing test failed: {e}")
            return {'error': str(e)}
    
    def test_algorithm_parameters(self, image_path: str) -> Dict:
        """
        Test different algorithm parameters
        
        Args:
            image_path: Path to test image
            
        Returns:
            Parameter test results
        """
        logger.info(f"Testing algorithm parameters on: {image_path}")
        
        try:
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not load image: {image_path}")
            
            # Test different parameter combinations
            test_configs = [
                {
                    'name': 'default',
                    'params': {}
                },
                {
                    'name': 'strict_area',
                    'params': {'area_min': 2000, 'area_max': 50000}
                },
                {
                    'name': 'loose_area',
                    'params': {'area_min': 500, 'area_max': 200000}
                },
                {
                    'name': 'strict_aspect',
                    'params': {'aspect_ratio_min': 0.8, 'aspect_ratio_max': 1.2}
                },
                {
                    'name': 'strict_colors',
                    'params': {'max_unique_colors': 25}
                },
                {
                    'name': 'high_resolution',
                    'params': {'zoom_factor': 3.0}
                },
                {
                    'name': 'sensitive_edges',
                    'params': {'canny_low': 30, 'canny_high': 100}
                }
            ]
            
            results = {
                'image_path': image_path,
                'image_shape': image.shape,
                'test_configs': {}
            }
            
            for config in test_configs:
                try:
                    # Create detector with specific parameters
                    detector = ContourBasedLogoDetector(**config['params'])
                    
                    # Run detection
                    detections = detector.detect(image)
                    
                    results['test_configs'][config['name']] = {
                        'parameters': config['params'],
                        'detection_count': len(detections),
                        'detections': [
                            {
                                'bbox': d.bbox,
                                'confidence': d.confidence,
                                'area': d.area
                            } for d in detections
                        ],
                        'detector_info': detector.get_model_info()
                    }
                    
                    logger.info(f"Config '{config['name']}': Found {len(detections)} logos")
                    
                except Exception as e:
                    logger.error(f"Config '{config['name']}' failed: {e}")
                    results['test_configs'][config['name']] = {
                        'parameters': config['params'],
                        'error': str(e)
                    }
            
            return results
            
        except Exception as e:
            logger.error(f"Parameter testing failed: {e}")
            return {'error': str(e)}
    
    def _create_visualization(self, image: np.ndarray, detections: List[LogoDetection]) -> np.ndarray:
        """
        Create visualization of detections
        
        Args:
            image: Original image
            detections: List of logo detections
            
        Returns:
            Image with detection boxes and labels
        """
        vis_image = image.copy()
        
        for i, detection in enumerate(detections):
            x1, y1, x2, y2 = detection.bbox
            
            # Draw bounding box
            cv2.rectangle(vis_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Add label
            label = f"LOGO_{i+1}: {detection.confidence:.2f}"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
            
            # Draw label background
            cv2.rectangle(vis_image, (x1, y1 - label_size[1] - 10), 
                         (x1 + label_size[0], y1), (0, 255, 0), -1)
            
            # Draw label text
            cv2.putText(vis_image, label, (x1, y1 - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        
        return vis_image
    
    def run_comprehensive_test(self, test_files: List[str], output_dir: str = "test_output"):
        """
        Run comprehensive tests on multiple files
        
        Args:
            test_files: List of file paths to test
            output_dir: Output directory for results
        """
        logger.info(f"Running comprehensive test on {len(test_files)} files")
        
        os.makedirs(output_dir, exist_ok=True)
        
        all_results = {
            'test_timestamp': datetime.now().isoformat(),
            'test_files': test_files,
            'results': {}
        }
        
        for file_path in test_files:
            try:
                file_ext = Path(file_path).suffix.lower()
                
                if file_ext == '.pdf':
                    # Test PDF processing
                    results = self.test_pdf_processing(file_path)
                    all_results['results'][file_path] = {
                        'type': 'pdf',
                        'results': results
                    }
                    
                elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp']:
                    # Test image processing
                    results, visualization = self.test_contour_detection(file_path)
                    all_results['results'][file_path] = {
                        'type': 'image',
                        'results': results
                    }
                    
                    # Save visualization
                    if visualization is not None:
                        vis_path = os.path.join(output_dir, f"{Path(file_path).stem}_visualization.jpg")
                        cv2.imwrite(vis_path, visualization)
                        all_results['results'][file_path]['visualization_path'] = vis_path
                    
                    # Test parameters
                    param_results = self.test_algorithm_parameters(file_path)
                    all_results['results'][file_path]['parameter_test'] = param_results
                
                else:
                    logger.warning(f"Unsupported file type: {file_ext}")
                    all_results['results'][file_path] = {
                        'type': 'unsupported',
                        'error': f"Unsupported file type: {file_ext}"
                    }
                
            except Exception as e:
                logger.error(f"Test failed for {file_path}: {e}")
                all_results['results'][file_path] = {
                    'type': 'error',
                    'error': str(e)
                }
        
        # Save comprehensive results
        results_path = os.path.join(output_dir, "comprehensive_test_results.json")
        with open(results_path, 'w') as f:
            json.dump(all_results, f, indent=2)
        
        logger.info(f"Comprehensive test completed. Results saved to: {results_path}")
        return all_results


def main():
    """Main function to run tests"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Logo Detection Algorithm Tester')
    parser.add_argument('--test-file', help='Single file to test')
    parser.add_argument('--test-dir', help='Directory containing test files')
    parser.add_argument('--output-dir', default='test_output', help='Output directory for results')
    parser.add_argument('--create-sample', action='store_true', help='Create sample test images')
    
    args = parser.parse_args()
    
    # Initialize tester
    tester = LogoDetectionTester()
    
    if args.create_sample:
        # Create sample test images
        create_sample_images(args.output_dir)
        logger.info("Sample images created")
        return
    
    # Determine test files
    test_files = []
    
    if args.test_file:
        test_files.append(args.test_file)
    elif args.test_dir:
        if os.path.exists(args.test_dir):
            for file_path in os.listdir(args.test_dir):
                full_path = os.path.join(args.test_dir, file_path)
                if os.path.isfile(full_path):
                    test_files.append(full_path)
        else:
            logger.error(f"Test directory not found: {args.test_dir}")
            return
    else:
        # Use default test files if they exist
        default_files = [
            'demo_pii_document.pdf',
            'masked_MERGER AGREEMENT .pdf'
        ]
        
        for file_path in default_files:
            if os.path.exists(file_path):
                test_files.append(file_path)
        
        if not test_files:
            logger.warning("No test files found. Use --create-sample to create sample images or specify --test-file or --test-dir")
            return
    
    # Run comprehensive test
    results = tester.run_comprehensive_test(test_files, args.output_dir)
    
    # Print summary
    print(f"\n=== Test Summary ===")
    print(f"Files tested: {len(test_files)}")
    print(f"Results saved to: {args.output_dir}")
    
    total_logos = 0
    for file_path, file_results in results['results'].items():
        if file_results['type'] in ['pdf', 'image'] and 'results' in file_results:
            if file_results['type'] == 'pdf':
                logos = file_results['results'].get('total_logos', 0)
            else:
                logos = file_results['results'].get('total_detections', 0)
            total_logos += logos
            print(f"{os.path.basename(file_path)}: {logos} logos")
    
    print(f"Total logos detected: {total_logos}")


def create_sample_images(output_dir: str):
    """Create sample test images with various shapes"""
    os.makedirs(output_dir, exist_ok=True)
    
    # Create images with different shapes that might be detected as logos
    shapes = [
        ('rectangle', (100, 100, 200, 150)),
        ('square', (300, 100, 400, 200)),
        ('circle', (500, 100, 600, 200)),
        ('triangle', (700, 100, 800, 200)),
        ('complex_shape', (100, 300, 250, 400))
    ]
    
    for shape_name, (x1, y1, x2, y2) in shapes:
        # Create blank image
        img = np.ones((500, 900, 3), dtype=np.uint8) * 255
        
        if shape_name == 'rectangle':
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 0, 255), -1)
        elif shape_name == 'square':
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), -1)
        elif shape_name == 'circle':
            center = ((x1 + x2) // 2, (y1 + y2) // 2)
            radius = (x2 - x1) // 2
            cv2.circle(img, center, radius, (255, 0, 0), -1)
        elif shape_name == 'triangle':
            pts = np.array([[x1, y2], [(x1 + x2) // 2, y1], [x2, y2]], np.int32)
            cv2.fillPoly(img, [pts], (128, 0, 128))
        elif shape_name == 'complex_shape':
            # Create a more complex shape
            cv2.rectangle(img, (x1, y1), (x2, y2), (255, 165, 0), -1)
            cv2.circle(img, ((x1 + x2) // 2, (y1 + y2) // 2), 30, (255, 255, 255), -1)
        
        # Add some text
        cv2.putText(img, f"Sample {shape_name}", (x1, y1 - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        
        # Save image
        output_path = os.path.join(output_dir, f"sample_{shape_name}.jpg")
        cv2.imwrite(output_path, img)
        logger.info(f"Created sample image: {output_path}")


if __name__ == "__main__":
    main()
