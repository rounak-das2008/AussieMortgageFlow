# Mortgage Document Automation System

## Overview

This is a production-grade mortgage document automation system specifically designed for Australian home loans. The system provides OCR processing, comprehensive validation, and dual-portal interfaces for borrowers and assessors. It automates the processing and validation of mortgage loan documents according to Australian banking standards, including the 100-point ID verification system, employment-based document checklists, and Australian banking compliance requirements.

The system supports different employment types (salaried, self-employed, contract/casual) with customized document requirements for each. It includes AI-powered document authenticity verification, automated field extraction using Google Cloud Document AI with Tesseract OCR fallback, and comprehensive validation checks for Australian banking compliance.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application with responsive design
- **User Interface**: Dual-portal system with separate interfaces for borrowers and assessors
- **Session Management**: Streamlit session state for maintaining application data and user progress
- **Styling**: Custom CSS for Australian banking theme with professional styling

### Backend Architecture
- **Configuration Management**: Centralized settings system with environment variable support
- **Service Layer**: Modular service architecture with separate services for storage, document processing, and database operations
- **Validation Engine**: Comprehensive document validation system with multiple validation rules
- **Document Processing Pipeline**: Automated processing workflow from upload to validation

### Data Storage Solutions
- **Primary Database**: Google Cloud Firestore for storing application data, extracted document fields, and validation results
- **File Storage**: Google Cloud Storage for secure document storage with encryption
- **Fallback Storage**: SQLite support for development environments when Firestore is unavailable
- **Audit Logging**: Firestore collection for tracking all user actions and system events

### Authentication and Authorization
- **GCP Authentication**: Application Default Credentials (ADC) for service authentication
- **Access Control**: Role-based access with separate borrower and assessor portals
- **Security**: HTTPS for all communications, GCP default encryption for files at rest
- **Session Security**: Environment variable-based session management

### Document Processing Architecture
- **Primary OCR**: Google Cloud Document AI for high-accuracy text and field extraction
- **Fallback OCR**: Tesseract OCR service for offline processing when Document AI is unavailable
- **Format Support**: PDF and image document processing with automatic format detection
- **Field Extraction**: Intelligent field mapping based on Australian document standards

### Validation Framework
- **Australian 100-Point ID System**: Automated point calculation and verification
- **Employment-Based Validation**: Custom validation rules for different employment types
- **Document Authenticity**: AI-powered legitimacy checking for fraud detection
- **Business Rules**: Australian banking compliance validation including ABN verification, payslip recency, and name matching

## External Dependencies

### Google Cloud Platform Services
- **Cloud Storage**: Document file storage and management
- **Document AI**: Primary OCR and document processing service
- **Firestore**: NoSQL database for application and document data
- **Identity and Access Management (IAM)**: Service authentication and authorization

### OCR and Document Processing
- **Tesseract OCR**: Fallback OCR engine via pytesseract library
- **pdf2image**: PDF to image conversion for OCR processing
- **PIL (Python Imaging Library)**: Image processing and manipulation

### Data Processing and Validation
- **fuzzywuzzy**: Fuzzy string matching for name validation across documents
- **pandas**: Data manipulation and analysis for application processing
- **python-dotenv**: Environment variable management

### Australian Government APIs
- **ABN Lookup API**: Optional integration for Australian Business Number validation
- **Australian Document Standards**: Compliance with government ID verification requirements

### Development and Testing
- **pytest**: Testing framework for unit and integration tests
- **Streamlit**: Web application framework for user interface
- **UUID**: Unique identifier generation for applications and documents

### Security and Compliance
- **Google OAuth2**: Service account authentication
- **HTTPS**: Secure communication protocols
- **Environment Variables**: Secure configuration management