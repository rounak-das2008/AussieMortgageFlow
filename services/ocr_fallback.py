import streamlit as st
import pytesseract
from PIL import Image
import pdf2image
import io
from typing import Dict, List, Optional, Any
import re

class OCRFallbackService:
    """Fallback OCR service using Tesseract when Document AI is unavailable"""
    
    def __init__(self):
        self.tesseract_available = self._check_tesseract()
    
    def _check_tesseract(self) -> bool:
        """Check if Tesseract is available"""
        try:
            pytesseract.get_tesseract_version()
            return True
        except Exception:
            st.warning("Tesseract OCR not available. Please install tesseract-ocr package.")
            return False
    
    def is_available(self) -> bool:
        """Check if fallback OCR is available"""
        return self.tesseract_available
    
    def process_document(self, file_content: bytes, mime_type: str) -> Optional[Dict[str, Any]]:
        """
        Process document using Tesseract OCR
        
        Args:
            file_content: Document content as bytes
            mime_type: MIME type of the document
        
        Returns:
            Extracted document data or None if processing fails
        """
        if not self.is_available():
            return None
        
        try:
            # Convert to images
            images = self._convert_to_images(file_content, mime_type)
            if not images:
                return None
            
            # Extract text from all pages/images
            all_text = ""
            page_texts = []
            
            for image in images:
                page_text = pytesseract.image_to_string(image, config='--psm 6')
                all_text += page_text + "\n"
                page_texts.append(page_text)
            
            # Extract structured data
            extracted_data = {
                'text': all_text.strip(),
                'form_fields': self._extract_key_value_pairs(all_text),
                'entities': self._extract_entities(all_text),
                'confidence_scores': {'overall': 0.5, 'page_scores': [0.5] * len(images)},  # Default confidence
                'pages': len(images),
                'page_texts': page_texts
            }
            
            return extracted_data
            
        except Exception as e:
            st.error(f"OCR fallback processing failed: {str(e)}")
            return None
    
    def _convert_to_images(self, file_content: bytes, mime_type: str) -> List[Image.Image]:
        """Convert document to images for OCR processing"""
        images = []
        
        try:
            if mime_type.startswith('image/'):
                # Handle image files
                image = Image.open(io.BytesIO(file_content))
                images.append(image)
                
            elif mime_type == 'application/pdf':
                # Handle PDF files
                images = pdf2image.convert_from_bytes(file_content)
                
            else:
                st.warning(f"Unsupported file type for OCR: {mime_type}")
                return []
            
        except Exception as e:
            st.error(f"Failed to convert document to images: {str(e)}")
            return []
        
        return images
    
    def _extract_key_value_pairs(self, text: str) -> Dict[str, Any]:
        """Extract key-value pairs from text using patterns"""
        form_fields = {}
        
        # Common patterns for key-value extraction
        patterns = [
            r'([A-Za-z\s]+):\s*([^\n\r]+)',  # Key: Value
            r'([A-Za-z\s]+)\s*-\s*([^\n\r]+)',  # Key - Value
            r'([A-Za-z\s]+)\s+([A-Z0-9][^\n\r]*)',  # Key Value (uppercase/number start)
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.MULTILINE)
            for match in matches:
                key = match.group(1).strip()
                value = match.group(2).strip()
                
                # Filter out noise
                if len(key) > 2 and len(value) > 1 and len(key) < 50:
                    form_fields[key] = {
                        'value': value,
                        'confidence': 0.5  # Default confidence for fallback
                    }
        
        return form_fields
    
    def _extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """Extract entities using regex patterns"""
        entities = []
        
        # Entity patterns
        patterns = {
            'date': r'\b\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4}\b',
            'phone': r'\b(?:\+61|0)[2-9]\d{8}\b',
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'abn': r'\b\d{2}\s?\d{3}\s?\d{3}\s?\d{3}\b',
            'money': r'\$[\d,]+\.?\d*',
            'license_number': r'\b\d{8,10}\b',
            'medicare_number': r'\b\d{10}\s?\d{1}\b'
        }
        
        for entity_type, pattern in patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append({
                    'type': entity_type,
                    'text': match.group(),
                    'confidence': 0.6,
                    'normalized_value': match.group()
                })
        
        return entities
    
    def extract_document_type_fields(self, extracted_data: Dict[str, Any], document_type: str) -> Dict[str, Any]:
        """Extract specific fields based on document type"""
        if not extracted_data:
            return {}
        
        text = extracted_data.get('text', '')
        form_fields = extracted_data.get('form_fields', {})
        entities = extracted_data.get('entities', [])
        
        # Document-specific extraction logic
        if document_type == 'payslip':
            return self._extract_payslip_fields(text, form_fields, entities)
        elif document_type == 'passport':
            return self._extract_passport_fields(text, form_fields, entities)
        elif document_type == 'drivers_license':
            return self._extract_license_fields(text, form_fields, entities)
        elif document_type == 'medicare_card':
            return self._extract_medicare_fields(text, form_fields, entities)
        elif document_type == 'bank_statement':
            return self._extract_bank_statement_fields(text, form_fields, entities)
        
        return form_fields
    
    def _extract_payslip_fields(self, text: str, form_fields: Dict, entities: List) -> Dict[str, Any]:
        """Extract payslip specific fields"""
        fields = {}
        
        # Extract dates
        date_entities = [e for e in entities if e['type'] == 'date']
        if date_entities:
            fields['pay_date'] = {'value': date_entities[0]['text'], 'confidence': 0.6}
        
        # Extract money amounts
        money_entities = [e for e in entities if e['type'] == 'money']
        if money_entities:
            if len(money_entities) >= 2:
                fields['gross_pay'] = {'value': money_entities[0]['text'], 'confidence': 0.6}
                fields['net_pay'] = {'value': money_entities[-1]['text'], 'confidence': 0.6}
        
        # Extract name (usually at the top)
        lines = text.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            if re.search(r'^[A-Z][a-z]+\s+[A-Z][a-z]+', line.strip()):
                fields['employee_name'] = {'value': line.strip(), 'confidence': 0.5}
                break
        
        return fields
    
    def _extract_passport_fields(self, text: str, form_fields: Dict, entities: List) -> Dict[str, Any]:
        """Extract passport specific fields"""
        fields = {}
        
        # Extract passport number pattern
        passport_pattern = r'[A-Z]\d{7}'
        passport_match = re.search(passport_pattern, text)
        if passport_match:
            fields['passport_number'] = {'value': passport_match.group(), 'confidence': 0.7}
        
        # Extract dates
        date_entities = [e for e in entities if e['type'] == 'date']
        if date_entities:
            fields['date_of_birth'] = {'value': date_entities[0]['text'], 'confidence': 0.6}
            if len(date_entities) > 1:
                fields['expiry_date'] = {'value': date_entities[1]['text'], 'confidence': 0.6}
        
        return fields
    
    def _extract_license_fields(self, text: str, form_fields: Dict, entities: List) -> Dict[str, Any]:
        """Extract driver's license specific fields"""
        fields = {}
        
        # Extract license number
        license_entities = [e for e in entities if e['type'] == 'license_number']
        if license_entities:
            fields['license_number'] = {'value': license_entities[0]['text'], 'confidence': 0.7}
        
        # Extract dates
        date_entities = [e for e in entities if e['type'] == 'date']
        if date_entities:
            fields['date_of_birth'] = {'value': date_entities[0]['text'], 'confidence': 0.6}
        
        return fields
    
    def _extract_medicare_fields(self, text: str, form_fields: Dict, entities: List) -> Dict[str, Any]:
        """Extract Medicare card specific fields"""
        fields = {}
        
        # Extract Medicare number
        medicare_entities = [e for e in entities if e['type'] == 'medicare_number']
        if medicare_entities:
            fields['medicare_number'] = {'value': medicare_entities[0]['text'], 'confidence': 0.7}
        
        return fields
    
    def _extract_bank_statement_fields(self, text: str, form_fields: Dict, entities: List) -> Dict[str, Any]:
        """Extract bank statement specific fields"""
        fields = {}
        
        # Extract dates
        date_entities = [e for e in entities if e['type'] == 'date']
        if date_entities:
            fields['statement_period'] = {'value': f"{date_entities[0]['text']} - {date_entities[-1]['text']}", 'confidence': 0.6}
        
        # Extract money amounts (closing balance usually the last large amount)
        money_entities = [e for e in entities if e['type'] == 'money']
        if money_entities:
            fields['closing_balance'] = {'value': money_entities[-1]['text'], 'confidence': 0.6}
        
        return fields
