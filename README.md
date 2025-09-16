# Mortgage Document Automation System

A production-grade mortgage document automation system for Australian home loans with OCR processing, validation engine, and dual-portal interface.

## 🏗️ System Overview

This system automates the processing and validation of mortgage loan documents according to Australian banking standards. It features:

- **Dual-Portal Interface**: Separate interfaces for borrowers and assessors
- **Australian 100-Point ID Verification**: Automated calculation and validation
- **Employment-Based Document Checklists**: Customized requirements for different employment types
- **Document Processing**: Google Cloud Document AI with Tesseract OCR fallback
- **Validation Engine**: Comprehensive checks for Australian banking compliance
- **Legitimacy Assessment**: AI-powered document authenticity verification

## 🏛️ Australian Banking Compliance

### 100-Point ID Verification System
- **Primary Documents (70 points)**: Australian Passport, Birth Certificate, Citizenship Certificate
- **Primary Documents (40 points)**: Driver's License, Government Photo ID
- **Secondary Documents**: Medicare Card (40pts), Utility Bills (25pts), etc.
- **Automatic Calculation**: Real-time point calculation and requirement validation

### Employment-Based Requirements
- **Salaried/PAYG**: Payslips, bank statements, employment verification
- **Self-Employed**: Tax returns, ABN registration, financial statements
- **Contract/Casual**: Contract agreements, payment history, client verification

### Document Types Supported
- Identity documents (passport, license, Medicare card)
- Income verification (payslips, tax returns, ATO notices)
- Asset documentation (bank statements, savings, investments)
- Liability records (credit cards, loans, HECS debt)
- Property documents (contract of sale, valuations)

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Google Cloud Platform account with:
  - Cloud Storage bucket
  - Document AI processor (optional)
  - Firestore database
- Application Default Credentials (ADC) configured

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd mortgage-document-automation
