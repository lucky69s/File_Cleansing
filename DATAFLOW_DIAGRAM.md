# Comprehensive File Cleansing & Analysis System - Dataflow Diagram

## System Overview

This document provides a detailed dataflow diagram for the Comprehensive File Cleansing and Analysis System, designed for Security Consultants to process sensitive documents while maintaining confidentiality.

## High-Level Dataflow Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        A[User Upload] --> B{File Type}
        B --> C[Single File]
        B --> D[ZIP Archive]
        C --> E[PDF/Image/PPTX/XLSX/TXT]
        D --> F[Multiple Files]
    end
    
    subgraph "Processing Engine"
        G[ComprehensiveFileProcessor] --> H[File Type Detection]
        H --> I[Content Extraction]
        I --> J[PII Detection]
        I --> K[Logo Detection]
        I --> L[Security Analysis]
        J --> M[Content Cleansing]
        K --> M
        L --> M
        M --> N[Output Generation]
    end
    
    subgraph "Output Layer"
        N --> O[Cleansed Files]
        N --> P[Analysis Reports]
        N --> Q[Security Summary]
    end
    
    E --> G
    F --> G
```

## Detailed Processing Pipeline

### 1. File Input & Type Detection

```mermaid
flowchart TD
    A[File Upload] --> B{File Extension}
    B -->|.pdf| C[PDF Processor]
    B -->|.jpg/.png/.bmp/.tiff| D[Image Processor]
    B -->|.pptx| E[PowerPoint Processor]
    B -->|.xlsx/.xls| F[Excel Processor]
    B -->|.txt| G[Text Processor]
    B -->|.zip| H[ZIP Archive Processor]
    
    H --> I[Extract Files]
    I --> B
```

### 2. Content Extraction Pipeline

```mermaid
flowchart TD
    subgraph "PDF Processing"
        A1[PDF Document] --> A2{Text Available?}
        A2 -->|Yes| A3[Direct Text Extraction]
        A2 -->|No| A4[OCR Processing]
        A3 --> A5[Combined Text]
        A4 --> A5
        A5 --> A6[Page-by-Page Analysis]
    end
    
    subgraph "Image Processing"
        B1[Image File] --> B2[OCR Text Extraction]
        B2 --> B3[Image Analysis]
    end
    
    subgraph "Office Document Processing"
        C1[Office Document] --> C2[Parse Structure]
        C2 --> C3[Extract Text Content]
        C3 --> C4[Sheet/Slide Analysis]
    end
    
    A6 --> D[Unified Content]
    B3 --> D
    C4 --> D
```

### 3. AI-Powered Analysis Pipeline

```mermaid
flowchart TD
    A[Extracted Content] --> B[Gemini AI Analysis]
    A --> C[YOLO Logo Detection]
    A --> D[Regex Pattern Matching]
    
    subgraph "Gemini AI Processing"
        B --> B1[PII Detection]
        B1 --> B2[Names, Emails, Phones]
        B1 --> B3[Addresses, SSN, Credit Cards]
        B1 --> B4[Client Names & References]
    end
    
    subgraph "Computer Vision"
        C --> C1[Logo Bounding Boxes]
        C1 --> C2[Confidence Scores]
    end
    
    subgraph "Security Pattern Analysis"
        D --> D1[IAM Policies]
        D --> D2[Firewall Rules]
        D --> D3[IDS/IPS Logs]
        D --> D4[Network Config]
    end
    
    B2 --> E[Analysis Results]
    B3 --> E
    B4 --> E
    C2 --> E
    D1 --> E
    D2 --> E
    D3 --> E
    D4 --> E
```

### 4. Content Cleansing & Masking Pipeline

```mermaid
flowchart TD
    A[Analysis Results] --> B[Content Cleansing Engine]
    
    subgraph "PII Masking"
        B --> C1[Text Replacement]
        C1 --> C2[Names → [REDACTED_NAME]]
        C1 --> C3[Emails → [REDACTED_EMAIL]]
        C1 --> C4[Phones → [REDACTED_PHONE]]
        C1 --> C5[Addresses → [REDACTED_ADDRESS]]
    end
    
    subgraph "Logo Masking"
        B --> D1[Coordinate Mapping]
        D1 --> D2[Blur/Pixelate/Black Box]
        D2 --> D3[Visual Masking Applied]
    end
    
    subgraph "Document-Specific Masking"
        B --> E1[PDF Redaction]
        B --> E2[Image Masking]
        B --> E3[Excel Cell Masking]
        B --> E4[PowerPoint Text Masking]
    end
    
    C2 --> F[Cleansed Content]
    C3 --> F
    C4 --> F
    C5 --> F
    D3 --> F
    E1 --> F
    E2 --> F
    E3 --> F
    E4 --> F
```

### 5. Output Generation Pipeline

```mermaid
flowchart TD
    A[Cleansed Content] --> B[Output Generator]
    
    subgraph "File Generation"
        B --> C1[Cleansed PDF]
        B --> C2[Cleansed Text]
        B --> C3[Masked Images]
        B --> C4[Cleansed Excel]
        B --> C5[Cleansed PowerPoint]
    end
    
    subgraph "Report Generation"
        B --> D1[Analysis Report JSON]
        B --> D2[Security Summary]
        B --> D3[Processing Statistics]
    end
    
    subgraph "Web Interface Output"
        C1 --> E1[Download Buttons]
        C2 --> E1
        C3 --> E1
        C4 --> E1
        C5 --> E1
        D1 --> E2[Results Display]
        D2 --> E2
        D3 --> E2
    end
```

## Data Structures & Flow

### Input Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant W as Web Interface
    participant P as Processor
    participant AI as Gemini AI
    participant CV as YOLO Model
    
    U->>W: Upload File/ZIP
    W->>P: Initialize Processor
    P->>AI: Setup Gemini API
    P->>CV: Load YOLO Model
    
    W->>P: Process File
    P->>P: Detect File Type
    P->>P: Extract Content
    P->>AI: Analyze for PII
    P->>CV: Detect Logos
    P->>P: Apply Masking
    P->>P: Generate Outputs
    P->>W: Return Results
    W->>U: Display & Download
```

### Processing Data Structures

```mermaid
classDiagram
    class ProcessingResults {
        +string original_name
        +string file_type
        +string processing_timestamp
        +dict content_extracted
        +dict pii_detected
        +dict logos_detected
        +dict security_elements
        +string cleansed_content
        +dict output_files
    }
    
    class PIIDetection {
        +list names
        +list emails
        +list phones
        +list addresses
        +list ssn
        +list credit_cards
        +list client_names
        +list other_pii
    }
    
    class LogoDetection {
        +list bbox
        +float confidence
        +string class
    }
    
    class SecurityAnalysis {
        +list iam_policies
        +list firewall_rules
        +list ids_ips_logs
        +list network_config
    }
    
    ProcessingResults --> PIIDetection
    ProcessingResults --> LogoDetection
    ProcessingResults --> SecurityAnalysis
```

## Security & Privacy Considerations

### Data Protection Flow

```mermaid
flowchart TD
    A[Sensitive Input] --> B[Local Processing]
    B --> C[No External Storage]
    C --> D[Temporary Files Only]
    D --> E[Automatic Cleanup]
    
    subgraph "Privacy Safeguards"
        F[PII Detection] --> G[Immediate Masking]
        G --> H[No PII in Logs]
        H --> I[Secure Processing]
    end
    
    subgraph "API Security"
        J[Gemini API] --> K[Encrypted Communication]
        K --> L[No Data Retention]
        L --> M[API Key Protection]
    end
    
    B --> F
    B --> J
```

## Performance & Scalability

### Processing Optimization

```mermaid
flowchart TD
    A[File Input] --> B{File Size Check}
    B -->|Small| C[Direct Processing]
    B -->|Large| D[Chunked Processing]
    
    subgraph "Parallel Processing"
        E[Multiple Files] --> F[Concurrent Processing]
        F --> G[Thread Pool]
        G --> H[Resource Management]
    end
    
    subgraph "Memory Management"
        I[Large Files] --> J[Streaming Processing]
        J --> K[Memory Cleanup]
        K --> L[Garbage Collection]
    end
    
    C --> M[Results]
    D --> M
    H --> M
    L --> M
```

## Error Handling & Recovery

### Error Flow Management

```mermaid
flowchart TD
    A[Processing Start] --> B{Error Check}
    B -->|Success| C[Continue Processing]
    B -->|Error| D[Error Handler]
    
    D --> E{Error Type}
    E -->|API Error| F[Fallback to Regex]
    E -->|File Error| G[Skip Problematic File]
    E -->|Memory Error| H[Reduce Processing Load]
    
    F --> I[Continue with Fallback]
    G --> J[Log Error & Continue]
    H --> K[Retry with Reduced Load]
    
    I --> L[Final Results]
    J --> L
    K --> L
    C --> L
```

## Integration Points

### External Dependencies

```mermaid
graph LR
    subgraph "Core System"
        A[ComprehensiveFileProcessor]
        B[Web Interface]
    end
    
    subgraph "AI Services"
        C[Google Gemini API]
        D[YOLO Model]
    end
    
    subgraph "Processing Libraries"
        E[PyMuPDF]
        F[OpenCV]
        G[Tesseract OCR]
        H[Pandas]
        I[Python-PPTX]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    B --> A
```

## Summary

This dataflow diagram illustrates a comprehensive file processing system that:

1. **Handles Multiple Formats**: PDFs, images, Office documents, and text files
2. **Uses AI-Powered Analysis**: Gemini AI for PII detection and YOLO for logo detection
3. **Implements Security-First Design**: Local processing, no data retention, automatic cleanup
4. **Provides Comprehensive Output**: Cleansed files, analysis reports, and security summaries
5. **Ensures Scalability**: Error handling, fallback mechanisms, and resource management

The system is designed to meet the specific requirements of security consultants who need to process sensitive documents while maintaining strict confidentiality and data protection standards.