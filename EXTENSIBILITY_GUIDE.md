# Extensible Pipeline Architecture Guide

## Overview

The File Processing Pipeline is designed with extensibility in mind, allowing easy integration of new detection models, processors, and verification methods. This guide explains how to extend the pipeline with new components.

## 1. Architecture Overview

The pipeline follows a modular architecture with clear interfaces:

```
Pipeline Core
├── FileProcessor (Abstract Base)
├── OCRProcessor (Abstract Base)
├── LogoDetector (Abstract Base)
├── PIIDetector (Abstract Base)
├── Redactor (Abstract Base)
├── AuditLogger
└── ReportGenerator
```

## 2. Adding New Detection Models

### 2.1 Adding a New Logo Detection Model

#### Step 1: Create the Detection Class

```python
# src/core/detectors/custom_logo_detector.py
from typing import List, Dict, Any
import cv2
import numpy as np
from ..logo_detector import LogoDetectorBase, LogoDetection

class CustomLogoDetector(LogoDetectorBase):
    """Custom logo detector implementation"""
    
    def __init__(self, model_path: str, confidence_threshold: float = 0.5):
        """
        Initialize custom logo detector
        
        Args:
            model_path: Path to custom model
            confidence_threshold: Minimum confidence for detections
        """
        self.model_path = model_path
        self.confidence_threshold = confidence_threshold
        self.model = None
        
        self._load_model()
    
    def _load_model(self):
        """Load custom model"""
        try:
            # Load your custom model here
            # Example: self.model = torch.load(self.model_path)
            # Example: self.model = tf.keras.models.load_model(self.model_path)
            pass
        except Exception as e:
            logger.error(f"Failed to load custom model: {e}")
            self.model = None
    
    def detect(self, image: np.ndarray) -> List[LogoDetection]:
        """Detect logos using custom model"""
        if self.model is None:
            return []
        
        try:
            # Implement your detection logic here
            detections = []
            
            # Example detection process:
            # 1. Preprocess image
            processed_image = self._preprocess_image(image)
            
            # 2. Run inference
            predictions = self.model.predict(processed_image)
            
            # 3. Post-process results
            for prediction in predictions:
                if prediction['confidence'] >= self.confidence_threshold:
                    detection = LogoDetection(
                        bbox=prediction['bbox'],
                        confidence=prediction['confidence'],
                        class_name=prediction['class'],
                        method='custom_model',
                        area=self._calculate_area(prediction['bbox']),
                        center=self._calculate_center(prediction['bbox'])
                    )
                    detections.append(detection)
            
            return detections
            
        except Exception as e:
            logger.error(f"Custom detection failed: {e}")
            return []
    
    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for custom model"""
        # Implement preprocessing logic
        return image
    
    def _calculate_area(self, bbox: tuple) -> int:
        """Calculate area of bounding box"""
        x1, y1, x2, y2 = bbox
        return (x2 - x1) * (y2 - y1)
    
    def _calculate_center(self, bbox: tuple) -> tuple:
        """Calculate center of bounding box"""
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) // 2, (y1 + y2) // 2)
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information"""
        return {
            'model_path': self.model_path,
            'confidence_threshold': self.confidence_threshold,
            'status': 'loaded' if self.model is not None else 'not_loaded',
            'model_type': 'custom'
        }
```

#### Step 2: Register the Detector

```python
# src/core/logo_detector.py
from .detectors.custom_logo_detector import CustomLogoDetector

class MultiMethodLogoDetector:
    def __init__(self, 
                 yolo_model_path: str = 'yolov8n.pt',
                 template_paths: List[str] = None,
                 custom_model_path: str = None,  # New parameter
                 enable_yolo: bool = True,
                 enable_template: bool = True,
                 enable_custom: bool = False):  # New parameter
        """
        Initialize multi-method logo detector
        """
        self.detectors = []
        
        # Existing detectors...
        
        # Add custom detector
        if enable_custom and custom_model_path:
            try:
                custom_detector = CustomLogoDetector(custom_model_path)
                self.detectors.append(custom_detector)
                logger.info("Custom logo detector enabled")
            except Exception as e:
                logger.error(f"Failed to initialize custom detector: {e}")
```

#### Step 3: Update Configuration

```python
# src/core/pipeline.py
class FileProcessingPipeline:
    def __init__(self, 
                 gemini_api_key: str = None,
                 yolo_model_path: str = 'yolov8n.pt',
                 template_paths: List[str] = None,
                 custom_model_path: str = None,  # New parameter
                 audit_db_path: str = 'audit.db',
                 enable_verification: bool = True,
                 enable_parallel_processing: bool = True,
                 max_workers: int = 4):
        """
        Initialize the comprehensive processing pipeline
        """
        # ... existing initialization ...
        
        # Initialize logo detector with custom model
        self.logo_detector = MultiMethodLogoDetector(
            yolo_model_path=yolo_model_path,
            template_paths=template_paths,
            custom_model_path=custom_model_path,  # Pass custom model path
            enable_yolo=True,
            enable_template=bool(template_paths),
            enable_custom=bool(custom_model_path),  # Enable if path provided
            enable_features=False
        )
```

### 2.2 Adding a New PII Detection Model

#### Step 1: Create the PII Detection Class

```python
# src/core/detectors/custom_pii_detector.py
from typing import List, Dict, Any
import torch
from transformers import AutoTokenizer, AutoModelForTokenClassification
from ..pii_detector import PIIDetectorBase, PIIDetection

class CustomPIIDetector(PIIDetectorBase):
    """Custom PII detector using fine-tuned BERT"""
    
    def __init__(self, model_name: str = "bert-base-uncased", 
                 fine_tuned_path: str = None,
                 confidence_threshold: float = 0.7):
        """
        Initialize custom PII detector
        
        Args:
            model_name: Base model name
            fine_tuned_path: Path to fine-tuned model
            confidence_threshold: Minimum confidence for detections
        """
        self.model_name = model_name
        self.fine_tuned_path = fine_tuned_path
        self.confidence_threshold = confidence_threshold
        
        self.tokenizer = None
        self.model = None
        
        self._load_model()
    
    def _load_model(self):
        """Load custom PII detection model"""
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            
            if self.fine_tuned_path:
                self.model = AutoModelForTokenClassification.from_pretrained(self.fine_tuned_path)
            else:
                self.model = AutoModelForTokenClassification.from_pretrained(
                    self.model_name,
                    num_labels=len(self._get_pii_labels())
                )
            
            logger.info("Custom PII detector loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load custom PII model: {e}")
            self.model = None
    
    def detect(self, text: str) -> List[PIIDetection]:
        """Detect PII using custom model"""
        if self.model is None:
            return []
        
        try:
            # Tokenize input
            tokens = self.tokenizer(text, return_tensors="pt", truncation=True, padding=True)
            
            # Get predictions
            with torch.no_grad():
                outputs = self.model(**tokens)
                predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
            
            # Extract entities
            detections = self._extract_entities(text, tokens, predictions)
            
            return detections
            
        except Exception as e:
            logger.error(f"Custom PII detection failed: {e}")
            return []
    
    def _extract_entities(self, text: str, tokens: dict, predictions: torch.Tensor) -> List[PIIDetection]:
        """Extract PII entities from predictions"""
        detections = []
        
        # Convert token predictions to character-level predictions
        input_ids = tokens['input_ids'][0]
        token_predictions = predictions[0]
        
        # Map tokens back to original text
        token_to_char_map = self.tokenizer.get_token_to_char_mapping(text)
        
        current_entity = None
        current_start = None
        
        for i, (token_id, prediction) in enumerate(zip(input_ids, token_predictions)):
            token = self.tokenizer.convert_ids_to_tokens(token_id)
            
            if token in ['[CLS]', '[SEP]', '[PAD]']:
                continue
            
            # Get predicted label and confidence
            predicted_label_id = torch.argmax(prediction).item()
            confidence = torch.max(prediction).item()
            
            if confidence < self.confidence_threshold:
                continue
            
            label = self._get_label_name(predicted_label_id)
            
            if label.startswith('B-'):  # Beginning of entity
                # Save previous entity if exists
                if current_entity:
                    detections.append(current_entity)
                
                # Start new entity
                entity_type = label[2:]  # Remove 'B-' prefix
                current_entity = PIIDetection(
                    text="",
                    pii_type=entity_type,
                    confidence=confidence,
                    start_pos=token_to_char_map.get(i, 0),
                    end_pos=token_to_char_map.get(i, 0),
                    method='custom_bert'
                )
                current_start = token_to_char_map.get(i, 0)
                
            elif label.startswith('I-') and current_entity:  # Inside entity
                # Continue current entity
                current_entity.end_pos = token_to_char_map.get(i, 0) + len(token)
                
            else:  # Outside entity
                if current_entity:
                    detections.append(current_entity)
                    current_entity = None
        
        # Add final entity if exists
        if current_entity:
            detections.append(current_entity)
        
        return detections
    
    def _get_pii_labels(self) -> List[str]:
        """Get PII label names"""
        return [
            'O',  # Outside
            'B-EMAIL', 'I-EMAIL',
            'B-PHONE', 'I-PHONE',
            'B-NAME', 'I-NAME',
            'B-SSN', 'I-SSN',
            'B-ADDRESS', 'I-ADDRESS',
            'B-CREDIT_CARD', 'I-CREDIT_CARD'
        ]
    
    def _get_label_name(self, label_id: int) -> str:
        """Get label name from ID"""
        labels = self._get_pii_labels()
        return labels[label_id] if label_id < len(labels) else 'O'
```

#### Step 2: Integrate with Enhanced PII Detector

```python
# src/core/pii_detector.py
from .detectors.custom_pii_detector import CustomPIIDetector

class EnhancedPIIDetector:
    def __init__(self, 
                 gemini_api_key: str = None,
                 enable_verification: bool = True,
                 verification_threshold: float = 0.7,
                 custom_model_path: str = None):  # New parameter
        """
        Initialize enhanced PII detector
        """
        self.regex_detector = RegexPIIDetector()
        self.custom_detector = None  # Initialize custom detector
        
        # Initialize custom detector if path provided
        if custom_model_path:
            try:
                self.custom_detector = CustomPIIDetector(fine_tuned_path=custom_model_path)
                logger.info("Custom PII detector enabled")
            except Exception as e:
                logger.error(f"Failed to initialize custom PII detector: {e}")
        
        self.gemini_verifier = GeminiVerifier(gemini_api_key) if gemini_api_key else None
        self.enable_verification = enable_verification and self.gemini_verifier is not None
        self.verification_threshold = verification_threshold
    
    def detect_and_verify(self, text: str, batch_verify: bool = True) -> List[PIIDetection]:
        """Detect PII using multiple methods and verify"""
        all_detections = []
        
        # Regex detection
        regex_detections = self.regex_detector.detect(text)
        all_detections.extend(regex_detections)
        
        # Custom model detection
        if self.custom_detector:
            custom_detections = self.custom_detector.detect(text)
            all_detections.extend(custom_detections)
        
        # Remove duplicates and merge overlapping detections
        all_detections = self._merge_detections(all_detections)
        
        # Verify detections if enabled
        if self.enable_verification:
            if batch_verify:
                verified_detections = self.gemini_verifier.batch_verify_pii(text, all_detections)
            else:
                verified_detections = []
                for detection in all_detections:
                    is_valid, verification_confidence = self.gemini_verifier.verify_pii_detection(text, detection)
                    detection.verified = True
                    detection.verification_confidence = verification_confidence
                    
                    if is_valid and verification_confidence >= self.verification_threshold:
                        verified_detections.append(detection)
        else:
            verified_detections = all_detections
        
        return verified_detections
```

### 2.3 Adding a New OCR Engine

#### Step 1: Create OCR Processor

```python
# src/core/processors/custom_ocr_processor.py
from typing import Dict, Any, Union
import cv2
import numpy as np
from ..ocr_processor import OCRProcessor

class CustomOCRProcessor(OCRProcessor):
    """Custom OCR processor using different engine"""
    
    def __init__(self, engine: str = 'paddle', **kwargs):
        """
        Initialize custom OCR processor
        
        Args:
            engine: OCR engine to use ('paddle', 'easyocr', 'tesseract')
        """
        self.engine = engine
        self.ocr_engine = None
        
        super().__init__(**kwargs)
        self._initialize_engine()
    
    def _initialize_engine(self):
        """Initialize OCR engine"""
        try:
            if self.engine == 'paddle':
                from paddleocr import PaddleOCR
                self.ocr_engine = PaddleOCR(use_angle_cls=True, lang='en')
            elif self.engine == 'easyocr':
                import easyocr
                self.ocr_engine = easyocr.Reader(['en'])
            elif self.engine == 'tesseract':
                import pytesseract
                self.ocr_engine = pytesseract
            else:
                raise ValueError(f"Unsupported OCR engine: {self.engine}")
            
            logger.info(f"Custom OCR engine '{self.engine}' initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize OCR engine: {e}")
            self.ocr_engine = None
    
    def process_image(self, image_data: Union[np.ndarray, bytes, str], 
                     return_image: bool = False) -> Dict[str, Any]:
        """Process image with custom OCR engine"""
        if self.ocr_engine is None:
            return super().process_image(image_data, return_image)
        
        try:
            # Convert input to numpy array
            img = self._prepare_image(image_data)
            
            # Process with custom engine
            if self.engine == 'paddle':
                result = self.ocr_engine.ocr(img, cls=True)
                text, confidence = self._parse_paddle_result(result)
            elif self.engine == 'easyocr':
                result = self.ocr_engine.readtext(img)
                text, confidence = self._parse_easyocr_result(result)
            elif self.engine == 'tesseract':
                text = self.ocr_engine.image_to_string(img, lang='eng')
                confidence = 0.8  # Default confidence for tesseract
            else:
                raise ValueError(f"Unsupported engine: {self.engine}")
            
            result = {
                'text': text,
                'confidence': confidence,
                'method': f'custom_{self.engine}',
                'processing_time': 0,  # Could be measured
                'word_count': len(text.split()),
                'character_count': len(text)
            }
            
            if return_image:
                result['image'] = img
            
            return result
            
        except Exception as e:
            logger.error(f"Custom OCR processing failed: {e}")
            return super().process_image(image_data, return_image)
    
    def _parse_paddle_result(self, result) -> tuple:
        """Parse PaddleOCR result"""
        text = ""
        confidences = []
        
        if result and result[0]:
            for line in result[0]:
                if line and len(line) >= 2:
                    text += line[1][0] + " "
                    confidences.append(line[1][1])
        
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        return text.strip(), avg_confidence
    
    def _parse_easyocr_result(self, result) -> tuple:
        """Parse EasyOCR result"""
        text = ""
        confidences = []
        
        for (bbox, text_item, confidence) in result:
            if confidence > 0.5:  # Confidence threshold
                text += text_item + " "
                confidences.append(confidence)
        
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        return text.strip(), avg_confidence
```

## 3. Adding New File Processors

### 3.1 Custom File Processor

```python
# src/core/processors/custom_file_processor.py
from typing import Dict, Any
from ..file_processor import FileProcessor

class CustomFileProcessor(FileProcessor):
    """Custom file processor for specific file types"""
    
    def __init__(self, custom_config: Dict[str, Any] = None):
        """
        Initialize custom file processor
        
        Args:
            custom_config: Custom configuration parameters
        """
        self.custom_config = custom_config or {}
    
    def process(self, file_path: str, **kwargs) -> Dict[str, Any]:
        """Process custom file type"""
        logger.info(f"Processing custom file: {file_path}")
        
        try:
            # Implement custom processing logic
            results = {
                'file_type': 'custom',
                'custom_data': {},
                'processing_timestamp': datetime.now().isoformat()
            }
            
            # Add custom processing steps here
            # Example: Parse specific file format, extract metadata, etc.
            
            return results
            
        except Exception as e:
            logger.error(f"Custom file processing failed: {e}")
            return {'error': str(e), 'file_type': 'custom'}
    
    def get_supported_extensions(self) -> List[str]:
        """Get supported file extensions"""
        return ['.custom', '.special']
```

### 3.2 Register Custom Processor

```python
# src/core/file_processor.py
from .processors.custom_file_processor import CustomFileProcessor

class FileProcessorFactory:
    def __init__(self):
        self.processors = {
            # Existing processors...
            '.custom': CustomFileProcessor,
            '.special': CustomFileProcessor
        }
    
    def create_processor(self, file_path: str, **kwargs) -> Optional[FileProcessor]:
        """Create appropriate processor for file"""
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext in self.processors:
            processor_class = self.processors[file_ext]
            return processor_class(**kwargs)
        
        logger.warning(f"No processor available for file type: {file_ext}")
        return None
```

## 4. Adding New Verification Methods

### 4.1 Custom Verification Engine

```python
# src/core/verifiers/custom_verifier.py
from typing import Tuple, List
from ..pii_detector import PIIDetection

class CustomVerifier:
    """Custom verification engine"""
    
    def __init__(self, verification_config: Dict[str, Any] = None):
        """
        Initialize custom verifier
        
        Args:
            verification_config: Custom verification configuration
        """
        self.config = verification_config or {}
    
    def verify_pii_detection(self, text: str, detection: PIIDetection, 
                           context_window: int = 100) -> Tuple[bool, float]:
        """Verify PII detection using custom logic"""
        
        # Implement custom verification logic
        # Example: Rule-based verification, ML model verification, etc.
        
        verification_score = self._calculate_verification_score(text, detection)
        is_valid = verification_score > self.config.get('threshold', 0.7)
        
        return is_valid, verification_score
    
    def _calculate_verification_score(self, text: str, detection: PIIDetection) -> float:
        """Calculate verification score"""
        score = 0.0
        
        # Add custom scoring logic here
        # Example: Pattern matching, context analysis, etc.
        
        return min(score, 1.0)
    
    def batch_verify_pii(self, text: str, detections: List[PIIDetection], 
                        max_workers: int = 3) -> List[PIIDetection]:
        """Batch verify multiple PII detections"""
        verified_detections = []
        
        for detection in detections:
            is_valid, verification_confidence = self.verify_pii_detection(text, detection)
            detection.verified = True
            detection.verification_confidence = verification_confidence
            
            if is_valid:
                verified_detections.append(detection)
        
        return verified_detections
```

### 4.2 Integrate Custom Verifier

```python
# src/core/pii_detector.py
from .verifiers.custom_verifier import CustomVerifier

class EnhancedPIIDetector:
    def __init__(self, 
                 gemini_api_key: str = None,
                 enable_verification: bool = True,
                 verification_threshold: float = 0.7,
                 custom_verifier_config: Dict[str, Any] = None):
        """
        Initialize enhanced PII detector with custom verifier
        """
        self.regex_detector = RegexPIIDetector()
        self.gemini_verifier = GeminiVerifier(gemini_api_key) if gemini_api_key else None
        self.custom_verifier = CustomVerifier(custom_verifier_config) if custom_verifier_config else None
        
        self.enable_verification = enable_verification
        self.verification_threshold = verification_threshold
    
    def detect_and_verify(self, text: str, batch_verify: bool = True) -> List[PIIDetection]:
        """Detect PII and verify using multiple methods"""
        # Initial detection
        detections = self.regex_detector.detect(text)
        
        # Verification
        if self.enable_verification:
            if self.custom_verifier:
                # Use custom verifier
                verified_detections = self.custom_verifier.batch_verify_pii(text, detections)
            elif self.gemini_verifier:
                # Use Gemini verifier
                verified_detections = self.gemini_verifier.batch_verify_pii(text, detections)
            else:
                verified_detections = detections
        else:
            verified_detections = detections
        
        return verified_detections
```

## 5. Configuration Management

### 5.1 Configuration Schema

```python
# src/core/config.py
from dataclasses import dataclass
from typing import Dict, Any, List, Optional

@dataclass
class PipelineConfig:
    """Pipeline configuration schema"""
    
    # Core settings
    gemini_api_key: Optional[str] = None
    audit_db_path: str = 'audit.db'
    max_workers: int = 4
    enable_verification: bool = True
    
    # Model paths
    yolo_model_path: str = 'yolov8n.pt'
    template_paths: List[str] = None
    custom_model_path: Optional[str] = None
    
    # Detection settings
    pii_detection: Dict[str, Any] = None
    logo_detection: Dict[str, Any] = None
    ocr_settings: Dict[str, Any] = None
    
    # Verification settings
    verification_config: Dict[str, Any] = None
    
    # Custom extensions
    custom_detectors: Dict[str, Dict[str, Any]] = None
    custom_processors: Dict[str, Dict[str, Any]] = None
    custom_verifiers: Dict[str, Dict[str, Any]] = None
    
    def __post_init__(self):
        """Initialize default values"""
        if self.pii_detection is None:
            self.pii_detection = {
                'confidence_threshold': 0.7,
                'enable_regex': True,
                'enable_custom_model': False
            }
        
        if self.logo_detection is None:
            self.logo_detection = {
                'confidence_threshold': 0.5,
                'enable_yolo': True,
                'enable_template': False,
                'enable_custom': False
            }
        
        if self.ocr_settings is None:
            self.ocr_settings = {
                'engine': 'tesseract',
                'enable_preprocessing': True,
                'languages': ['eng']
            }
        
        if self.verification_config is None:
            self.verification_config = {
                'method': 'gemini',
                'threshold': 0.7,
                'batch_size': 10
            }
```

### 5.2 Configuration Loader

```python
# src/core/config.py
import json
import yaml
from pathlib import Path

class ConfigLoader:
    """Configuration loader for pipeline settings"""
    
    @staticmethod
    def load_from_file(config_path: str) -> PipelineConfig:
        """Load configuration from file"""
        config_path = Path(config_path)
        
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(config_path, 'r') as f:
            if config_path.suffix.lower() == '.json':
                config_data = json.load(f)
            elif config_path.suffix.lower() in ['.yml', '.yaml']:
                config_data = yaml.safe_load(f)
            else:
                raise ValueError(f"Unsupported configuration format: {config_path.suffix}")
        
        return PipelineConfig(**config_data)
    
    @staticmethod
    def load_from_env() -> PipelineConfig:
        """Load configuration from environment variables"""
        import os
        
        return PipelineConfig(
            gemini_api_key=os.getenv('GEMINI_API_KEY'),
            audit_db_path=os.getenv('AUDIT_DB_PATH', 'audit.db'),
            max_workers=int(os.getenv('MAX_WORKERS', '4')),
            enable_verification=os.getenv('ENABLE_VERIFICATION', 'true').lower() == 'true',
            yolo_model_path=os.getenv('YOLO_MODEL_PATH', 'yolov8n.pt'),
            custom_model_path=os.getenv('CUSTOM_MODEL_PATH')
        )
    
    @staticmethod
    def save_to_file(config: PipelineConfig, config_path: str):
        """Save configuration to file"""
        config_path = Path(config_path)
        
        config_data = {
            'gemini_api_key': config.gemini_api_key,
            'audit_db_path': config.audit_db_path,
            'max_workers': config.max_workers,
            'enable_verification': config.enable_verification,
            'yolo_model_path': config.yolo_model_path,
            'template_paths': config.template_paths,
            'custom_model_path': config.custom_model_path,
            'pii_detection': config.pii_detection,
            'logo_detection': config.logo_detection,
            'ocr_settings': config.ocr_settings,
            'verification_config': config.verification_config,
            'custom_detectors': config.custom_detectors,
            'custom_processors': config.custom_processors,
            'custom_verifiers': config.custom_verifiers
        }
        
        with open(config_path, 'w') as f:
            if config_path.suffix.lower() == '.json':
                json.dump(config_data, f, indent=2)
            elif config_path.suffix.lower() in ['.yml', '.yaml']:
                yaml.dump(config_data, f, default_flow_style=False)
```

## 6. Plugin System

### 6.1 Plugin Interface

```python
# src/core/plugins/base.py
from abc import ABC, abstractmethod
from typing import Dict, Any, List

class Plugin(ABC):
    """Base plugin interface"""
    
    @abstractmethod
    def get_name(self) -> str:
        """Get plugin name"""
        pass
    
    @abstractmethod
    def get_version(self) -> str:
        """Get plugin version"""
        pass
    
    @abstractmethod
    def initialize(self, config: Dict[str, Any]) -> bool:
        """Initialize plugin"""
        pass
    
    @abstractmethod
    def process(self, data: Any) -> Any:
        """Process data"""
        pass
    
    @abstractmethod
    def cleanup(self):
        """Cleanup plugin resources"""
        pass

class DetectionPlugin(Plugin):
    """Plugin for custom detection methods"""
    
    @abstractmethod
    def detect(self, input_data: Any) -> List[Dict[str, Any]]:
        """Perform detection"""
        pass

class ProcessingPlugin(Plugin):
    """Plugin for custom processing methods"""
    
    @abstractmethod
    def process_file(self, file_path: str) -> Dict[str, Any]:
        """Process file"""
        pass
```

### 6.2 Plugin Manager

```python
# src/core/plugins/manager.py
from typing import Dict, List, Type
import importlib
import inspect
from .base import Plugin, DetectionPlugin, ProcessingPlugin

class PluginManager:
    """Manages plugins for the pipeline"""
    
    def __init__(self):
        self.plugins: Dict[str, Plugin] = {}
        self.detection_plugins: List[DetectionPlugin] = []
        self.processing_plugins: List[ProcessingPlugin] = []
    
    def load_plugin(self, plugin_path: str, config: Dict[str, Any] = None):
        """Load plugin from path"""
        try:
            # Import plugin module
            module = importlib.import_module(plugin_path)
            
            # Find plugin classes
            for name, obj in inspect.getmembers(module):
                if (inspect.isclass(obj) and 
                    issubclass(obj, Plugin) and 
                    obj != Plugin):
                    
                    # Instantiate plugin
                    plugin = obj()
                    
                    # Initialize plugin
                    if plugin.initialize(config or {}):
                        self.plugins[plugin.get_name()] = plugin
                        
                        # Categorize plugin
                        if isinstance(plugin, DetectionPlugin):
                            self.detection_plugins.append(plugin)
                        elif isinstance(plugin, ProcessingPlugin):
                            self.processing_plugins.append(plugin)
                        
                        logger.info(f"Plugin loaded: {plugin.get_name()} v{plugin.get_version()}")
                    else:
                        logger.error(f"Failed to initialize plugin: {plugin.get_name()}")
        
        except Exception as e:
            logger.error(f"Failed to load plugin from {plugin_path}: {e}")
    
    def unload_plugin(self, plugin_name: str):
        """Unload plugin"""
        if plugin_name in self.plugins:
            plugin = self.plugins[plugin_name]
            plugin.cleanup()
            
            # Remove from categories
            if isinstance(plugin, DetectionPlugin):
                self.detection_plugins.remove(plugin)
            elif isinstance(plugin, ProcessingPlugin):
                self.processing_plugins.remove(plugin)
            
            del self.plugins[plugin_name]
            logger.info(f"Plugin unloaded: {plugin_name}")
    
    def get_detection_plugins(self) -> List[DetectionPlugin]:
        """Get all detection plugins"""
        return self.detection_plugins
    
    def get_processing_plugins(self) -> List[ProcessingPlugin]:
        """Get all processing plugins"""
        return self.processing_plugins
```

## 7. Testing Extensions

### 7.1 Unit Tests for Custom Components

```python
# tests/test_custom_detector.py
import unittest
import numpy as np
from src.core.detectors.custom_logo_detector import CustomLogoDetector

class TestCustomLogoDetector(unittest.TestCase):
    """Test custom logo detector"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.detector = CustomLogoDetector(
            model_path="test_model.pt",
            confidence_threshold=0.5
        )
        
        # Create test image
        self.test_image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    
    def test_detector_initialization(self):
        """Test detector initialization"""
        self.assertIsNotNone(self.detector)
        self.assertEqual(self.detector.confidence_threshold, 0.5)
    
    def test_detection_with_valid_image(self):
        """Test detection with valid image"""
        detections = self.detector.detect(self.test_image)
        
        # Assertions
        self.assertIsInstance(detections, list)
        # Add more specific assertions based on expected behavior
    
    def test_detection_with_invalid_image(self):
        """Test detection with invalid image"""
        invalid_image = None
        
        with self.assertRaises(Exception):
            self.detector.detect(invalid_image)
    
    def test_model_info(self):
        """Test model info retrieval"""
        info = self.detector.get_model_info()
        
        self.assertIsInstance(info, dict)
        self.assertIn('model_path', info)
        self.assertIn('confidence_threshold', info)
        self.assertIn('status', info)
```

### 7.2 Integration Tests

```python
# tests/test_pipeline_integration.py
import unittest
import tempfile
import os
from src.core.pipeline import FileProcessingPipeline

class TestPipelineIntegration(unittest.TestCase):
    """Test pipeline integration with custom components"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        
        # Initialize pipeline with custom components
        self.pipeline = FileProcessingPipeline(
            custom_model_path="test_model.pt",
            audit_db_path=os.path.join(self.temp_dir, "test_audit.db")
        )
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_custom_detector_integration(self):
        """Test integration of custom detector"""
        # Create test file
        test_file = os.path.join(self.temp_dir, "test.txt")
        with open(test_file, 'w') as f:
            f.write("Test content with potential PII: john.doe@example.com")
        
        # Process file
        results = self.pipeline.process_single_file(test_file)
        
        # Assertions
        self.assertIn('file_info', results)
        self.assertIn('pii_detections', results)
        # Add more specific assertions
    
    def test_custom_processor_integration(self):
        """Test integration of custom processor"""
        # Test custom file processing
        pass
```

## 8. Documentation and Examples

### 8.1 Example Plugin

```python
# examples/plugins/example_detector.py
from src.core.plugins.base import DetectionPlugin
from typing import Dict, Any, List

class ExampleDetector(DetectionPlugin):
    """Example custom detector plugin"""
    
    def get_name(self) -> str:
        return "example_detector"
    
    def get_version(self) -> str:
        return "1.0.0"
    
    def initialize(self, config: Dict[str, Any]) -> bool:
        """Initialize the detector"""
        self.config = config
        self.threshold = config.get('threshold', 0.5)
        return True
    
    def detect(self, input_data: Any) -> List[Dict[str, Any]]:
        """Perform detection"""
        # Implement detection logic
        detections = []
        
        # Example detection logic
        if hasattr(input_data, 'text'):
            text = input_data.text
            if 'example' in text.lower():
                detections.append({
                    'type': 'example',
                    'confidence': 0.8,
                    'text': 'example',
                    'start': text.lower().find('example'),
                    'end': text.lower().find('example') + 7
                })
        
        return detections
    
    def process(self, data: Any) -> Any:
        """Process data (required by base class)"""
        return self.detect(data)
    
    def cleanup(self):
        """Cleanup resources"""
        pass
```

### 8.2 Configuration Example

```yaml
# config/pipeline_config.yaml
gemini_api_key: "your_gemini_api_key"
audit_db_path: "audit.db"
max_workers: 4
enable_verification: true

# Model paths
yolo_model_path: "models/yolov8n.pt"
custom_model_path: "models/custom_pii_model.pt"

# Detection settings
pii_detection:
  confidence_threshold: 0.7
  enable_regex: true
  enable_custom_model: true

logo_detection:
  confidence_threshold: 0.5
  enable_yolo: true
  enable_template: false
  enable_custom: true

# OCR settings
ocr_settings:
  engine: "paddle"
  enable_preprocessing: true
  languages: ["eng"]

# Verification settings
verification_config:
  method: "gemini"
  threshold: 0.7
  batch_size: 10

# Custom extensions
custom_detectors:
  custom_logo:
    model_path: "models/custom_logo_model.pt"
    confidence_threshold: 0.6
  
  custom_pii:
    model_path: "models/custom_pii_model.pt"
    confidence_threshold: 0.8

# Plugins
plugins:
  - "examples.plugins.example_detector"
  - "examples.plugins.custom_processor"
```

This extensibility guide provides a comprehensive framework for adding new detection models, processors, and verification methods to the File Processing Pipeline. The modular architecture ensures that new components can be easily integrated without modifying the core pipeline code.
