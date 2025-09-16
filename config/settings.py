import os
from typing import Optional

class Settings:
    """Application configuration settings"""
    
    def __init__(self):
        # GCP Configuration
        # Backward-compatible env names with support for your sandbox config
        self.GCP_PROJECT = os.getenv("GCP_PROJECT") or os.getenv("GCP_PROJECT_ID") or None
        self.GCS_BUCKET = os.getenv("GCS_BUCKET") or os.getenv("GCS_BUCKET_NAME") or None

        # Document AI configuration
        # Single processor id (legacy) and optional mapping per document type
        self.DOC_AI_PROCESSOR_ID = os.getenv("DOC_AI_PROCESSOR_ID", "")
        self.DOC_AI_LOCATION = os.getenv("DOC_AI_LOCATION") or os.getenv("GCP_DOCUMENT_AI_LOCATION", "us")
        self.DOC_AI_PROJECT = os.getenv("DOC_AI_PROJECT") or os.getenv("GCP_DOCUMENT_AI_PROJECT_ID", self.GCP_PROJECT)
        # Optional: JSON mapping env var for multiple processors by type
        # Example: {"payslip": "projects/123/locations/us/processors/abc", "bank_statement": "projects/..."}
        import json as _json
        processors_env = os.getenv("DOC_AI_PROCESSORS_JSON", "")
        try:
            self.DOC_AI_PROCESSORS = _json.loads(processors_env) if processors_env else {}
        except Exception:
            self.DOC_AI_PROCESSORS = {}
        
        # Vertex AI Configuration
        self.VERTEX_AI_LOCATION = os.getenv("VERTEX_AI_LOCATION", "us-central1")
        
        self.FIRESTORE_COLLECTION = os.getenv("FIRESTORE_COLLECTION", "mortgage_applications")
        
        # Validation Thresholds
        self.PAYSLIP_RECENCY_MONTHS = int(os.getenv("PAYSLIP_RECENCY_MONTHS", "3"))
        self.OCR_CONFIDENCE_THRESHOLD = float(os.getenv("OCR_CONFIDENCE_THRESHOLD", "0.7"))
        self.NAME_MATCH_THRESHOLD = int(os.getenv("NAME_MATCH_THRESHOLD", "85"))
        
        # Optional APIs
        self.ABN_LOOKUP_API_KEY = os.getenv("ABN_LOOKUP_API_KEY", "")
        
        # Session
        self.SESSION_SECRET = os.getenv("SESSION_SECRET", "default-secret-key")
        
        # Application States
        self.APPLICATION_STATES = [
            "Pending Review",
            "Under Assessment",
            "Requires More Information",
            "Approved",
            "Rejected"
        ]
        
        # Employment Types
        self.EMPLOYMENT_TYPES = [
            "Salaried/PAYG",
            "Self-Employed",
            "Contract/Casual",
            "Other"
        ]
        
    def validate_gcp_config(self) -> bool:
        """Validate GCP configuration"""
        required_vars = [self.GCP_PROJECT, self.GCS_BUCKET]
        return all(var for var in required_vars)
    
    def has_document_ai(self) -> bool:
        """Check if Document AI is configured"""
        return bool(self.DOC_AI_PROCESSOR_ID or self.DOC_AI_PROCESSORS)
