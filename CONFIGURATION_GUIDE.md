# Configuration Guide

## Quick Setup

The application is now configured to work with default Google Cloud credentials. If you're getting permission errors, follow these steps:

### Option 1: Use Default Credentials (Recommended)
1. Make sure you're authenticated with Google Cloud:
   ```bash
   gcloud auth application-default login
   ```

2. Run the application - it will use your default project and credentials.

### Option 2: Set Environment Variables
If you want to use specific project settings, create a `.env` file with:

```bash
# Google Cloud Platform Configuration
# Leave blank to use default credentials
GCP_PROJECT=
GCP_PROJECT_ID=
GCS_BUCKET=
GCS_BUCKET_NAME=

# Document AI Configuration (optional)
DOC_AI_PROCESSOR_ID=
DOC_AI_LOCATION=us
DOC_AI_PROJECT=
DOC_AI_PROCESSORS_JSON={}

# Vertex AI Configuration (optional)
VERTEX_AI_LOCATION=us-central1

# Firestore Configuration
FIRESTORE_COLLECTION=mortgage_applications

# Validation Thresholds
PAYSLIP_RECENCY_MONTHS=3
OCR_CONFIDENCE_THRESHOLD=0.7
NAME_MATCH_THRESHOLD=85

# Optional APIs
ABN_LOOKUP_API_KEY=

# Session
SESSION_SECRET=default-secret-key
```

### Option 3: Service Account (For Production)
1. Create a service account in Google Cloud Console
2. Download the JSON key file
3. Set the environment variable:
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="path/to/your/service-account-key.json"
   ```

## What's Fixed

### Firestore Issues
- ✅ Application now tries default credentials first
- ✅ Falls back gracefully when specific project permissions fail
- ✅ Shows demo data when Firestore is unavailable
- ✅ Clear error messages with troubleshooting hints

### Storage Issues
- ✅ GCS service handles missing bucket configuration
- ✅ Files are processed in memory when storage is unavailable
- ✅ Clear warnings when services are disabled

### General Improvements
- ✅ Better error handling throughout the application
- ✅ Graceful degradation when services are unavailable
- ✅ Demo mode for testing without full GCP setup

## Running the Application

1. **With Default Credentials** (easiest):
   ```bash
   streamlit run app.py
   ```

2. **With Environment Variables**:
   ```bash
   # Set your environment variables
   export GCP_PROJECT="your-project-id"
   export GCS_BUCKET="your-bucket-name"
   
   # Run the application
   streamlit run app.py
   ```

3. **With Service Account**:
   ```bash
   # Set service account path
   export GOOGLE_APPLICATION_CREDENTIALS="path/to/key.json"
   
   # Run the application
   streamlit run app.py
   ```

## Troubleshooting

### "Permission denied" errors:
- The application will now show demo data instead of crashing
- Check your Google Cloud authentication: `gcloud auth list`
- Re-authenticate if needed: `gcloud auth application-default login`

### "Storage not available" warnings:
- Files will still be processed in memory
- OCR and AI features will work normally
- Only file storage/download features will be disabled

### "Vertex AI not available" warnings:
- Document classification and summarization will be disabled
- All other features will work normally
- Set up Vertex AI if you want AI features

## Features That Work Without Full Setup

- ✅ Document upload and processing
- ✅ Document classification (manual)
- ✅ OCR text extraction
- ✅ Document validation
- ✅ ID verification scoring
- ✅ Application management
- ✅ Demo data for testing

## Features That Require GCP Setup

- 🔄 Cloud storage (files processed in memory instead)
- 🤖 AI-powered document classification
- 🤖 AI document summarization
- 🤖 AI assessment notes
- 📊 Persistent application storage

The application is now much more resilient and will work even with limited GCP access!
