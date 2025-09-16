import os
import streamlit as st
from google.cloud import documentai
from google.oauth2 import service_account
from typing import Dict, List, Optional, Any
import json

class DocumentAIService:
    """Service for Google Cloud Document AI processing"""
    
    def __init__(self, project_id: str, processor_id: str, location: str = "us", processor_project_id: Optional[str] = None, processors_map: Optional[Dict[str, str]] = None):
        self.project_id = project_id
        self.processor_id = processor_id
        self.location = location or "us"
        self.processor_project_id = processor_project_id or project_id
        self.processors_map = processors_map or {}
        self.client = None
        self.processor_name = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Document AI client"""
        try:
            self.client = documentai.DocumentProcessorServiceClient()
            # Allow full resource name or build from parts
            if self.processor_id and self.processor_id.startswith("projects/"):
                self.processor_name = self.processor_id
            elif self.processor_id:
                self.processor_name = self.client.processor_path(
                    self.processor_project_id, self.location, self.processor_id
                )
            else:
                self.processor_name = None
        except Exception as e:
            st.warning(f"Document AI initialization failed: {str(e)}")
            self.client = None
    
    def is_available(self) -> bool:
        """Check if Document AI is available"""
        return self.client is not None
    
    def process_document(self, file_content: bytes, mime_type: str, document_type: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Process document using Document AI
        
        Args:
            file_content: Document content as bytes
            mime_type: MIME type of the document
            document_type: Optional document type to select specific processor
        
        Returns:
            Extracted document data or None if processing fails
        """
        if not self.is_available():
            return None
        
        try:
            if not self.client:
                return None
                
            # Pick processor name
            processor_name = self._resolve_processor_name(document_type)
            if not processor_name:
                return None
                
            # Create document object
            raw_document = documentai.RawDocument(
                content=file_content,
                mime_type=mime_type
            )
            
            # Create process request
            request = documentai.ProcessRequest(
                name=processor_name,
                raw_document=raw_document
            )
            
            # Process document
            result = self.client.process_document(request=request)
            document = result.document
            
            # Extract text and form fields
            extracted_data = {
                'text': document.text,
                'form_fields': self._extract_form_fields(document),
                'entities': self._extract_entities(document),
                'confidence_scores': self._calculate_confidence_scores(document),
                'pages': len(document.pages) if document.pages else 0
            }
            
            return extracted_data
            
        except Exception as e:
            st.error(f"Document AI processing failed: {str(e)}")
            return None

    def _resolve_processor_name(self, document_type: Optional[str]) -> Optional[str]:
        """Resolve the processor name to use, optionally by document type mapping."""
        # If document-type-specific mapping exists and matches, use it
        if document_type:
            key = document_type.strip().lower().replace(' ', '_')
            processor = self.processors_map.get(key)
            if processor:
                if processor.startswith("projects/"):
                    return processor
                # treat as processor id and build path
                return self.client.processor_path(self.processor_project_id, self.location, processor)
        # Fall back to default initialized processor_name
        return self.processor_name
    
    def _extract_form_fields(self, document) -> Dict[str, Any]:
        """Extract form fields from Document AI response"""
        form_fields = {}
        
        for page in document.pages:
            for form_field in page.form_fields:
                field_name = self._get_text(form_field.field_name, document.text)
                field_value = self._get_text(form_field.field_value, document.text)
                confidence = form_field.field_value.confidence if form_field.field_value else 0
                
                form_fields[field_name] = {
                    'value': field_value,
                    'confidence': confidence
                }
        
        return form_fields
    
    def _extract_entities(self, document) -> List[Dict[str, Any]]:
        """Extract entities from Document AI response"""
        entities = []
        
        for entity in document.entities:
            entities.append({
                'type': entity.type_,
                'text': entity.text_anchor.content if entity.text_anchor else '',
                'confidence': entity.confidence,
                'normalized_value': entity.normalized_value.text if entity.normalized_value else ''
            })
        
        return entities
    
    def _calculate_confidence_scores(self, document) -> Dict[str, float]:
        """Calculate overall confidence scores"""
        page_confidences = []
        
        for page in document.pages:
            if hasattr(page, 'form_fields') and page.form_fields:
                field_confidences = [
                    field.field_value.confidence 
                    for field in page.form_fields 
                    if field.field_value and hasattr(field.field_value, 'confidence')
                ]
                if field_confidences:
                    page_confidences.append(sum(field_confidences) / len(field_confidences))
        
        overall_confidence = sum(page_confidences) / len(page_confidences) if page_confidences else 0
        
        return {
            'overall': overall_confidence,
            'page_count': len(page_confidences)
        }
    
    def _get_text(self, text_anchor, full_text: str) -> str:
        """Extract text from text anchor"""
        if not text_anchor or not text_anchor.text_segments:
            return ""
        
        text_segments = []
        for segment in text_anchor.text_segments:
            start_index = segment.start_index if segment.start_index else 0
            end_index = segment.end_index if segment.end_index else len(full_text)
            text_segments.append(full_text[start_index:end_index])
        
        return ''.join(text_segments).strip()
    
    def extract_document_type_fields(self, extracted_data: Dict[str, Any], document_type: str) -> Dict[str, Any]:
        """
        Extract specific fields based on document type
        
        Args:
            extracted_data: Raw extracted data from Document AI
            document_type: Type of document (payslip, passport, etc.)
        
        Returns:
            Structured field data for the document type
        """
        if not extracted_data:
            return {}
        
        # Document type specific field extraction
        field_mappings = {
            'payslip': {
                'employee_name': ['name', 'employee name', 'employee'],
                'pay_period': ['pay period', 'period', 'pay date'],
                'gross_pay': ['gross pay', 'gross', 'total gross'],
                'net_pay': ['net pay', 'net', 'take home'],
                'employer': ['employer', 'company', 'organisation']
            },
            'passport': {
                'full_name': ['name', 'full name', 'surname'],
                'passport_number': ['passport no', 'passport number', 'document no'],
                'date_of_birth': ['date of birth', 'dob', 'born'],
                'expiry_date': ['expiry', 'expires', 'valid until']
            },
            'drivers_license': {
                'full_name': ['name', 'full name'],
                'license_number': ['licence no', 'license number', 'dl no'],
                'date_of_birth': ['date of birth', 'dob'],
                'address': ['address', 'residential address']
            },
            'medicare_card': {
                'full_name': ['name'],
                'medicare_number': ['medicare no', 'card no'],
                'reference_number': ['ref no', 'reference']
            },
            'bank_statement': {
                'account_holder': ['account holder', 'name'],
                'account_number': ['account no', 'account number'],
                'statement_period': ['statement period', 'period'],
                'closing_balance': ['closing balance', 'balance']
            }
        }
        
        if document_type not in field_mappings:
            return extracted_data.get('form_fields', {})
        
        structured_fields = {}
        form_fields = extracted_data.get('form_fields', {})
        
        # Map fields based on document type
        for target_field, possible_names in field_mappings[document_type].items():
            for field_name, field_data in form_fields.items():
                if any(name.lower() in field_name.lower() for name in possible_names):
                    structured_fields[target_field] = field_data
                    break
        
        return structured_fields
