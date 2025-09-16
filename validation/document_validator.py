import streamlit as st
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from fuzzywuzzy import fuzz
import re
import requests

class DocumentValidator:
    """Core validation engine for mortgage documents"""
    
    def __init__(self, settings):
        self.settings = settings
        self.validation_rules = {
            'payslip_recency': self._validate_payslip_recency,
            'name_matching': self._validate_name_matching,
            'abn_validation': self._validate_abn,
            'required_documents': self._validate_required_documents,
            'document_quality': self._validate_document_quality
        }
    
    def validate_application(self, application_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run all validation rules for an application
        
        Args:
            application_data: Complete application data including documents
        
        Returns:
            Validation results with flags and recommendations
        """
        validation_results = {
            'overall_status': 'pending',
            'flags': [],
            'warnings': [],
            'passed_checks': [],
            'failed_checks': [],
            'requires_manual_review': False,
            'confidence_score': 0.0
        }
        
        # Extract documents and applicant info
        documents = application_data.get('documents', [])
        applicant_info = application_data.get('applicant_info', {})
        
        # Run each validation rule
        for rule_name, rule_func in self.validation_rules.items():
            try:
                result = rule_func(documents, applicant_info, application_data)
                
                if result['status'] == 'pass':
                    validation_results['passed_checks'].append(result)
                elif result['status'] == 'fail':
                    validation_results['failed_checks'].append(result)
                    validation_results['flags'].append({
                        'code': result['code'],
                        'severity': result['severity'],
                        'message': result['message'],
                        'rule': rule_name
                    })
                elif result['status'] == 'warning':
                    validation_results['warnings'].append(result)
                
                if result.get('requires_manual_review', False):
                    validation_results['requires_manual_review'] = True
                    
            except Exception as e:
                st.error(f"Validation rule {rule_name} failed: {str(e)}")
                validation_results['failed_checks'].append({
                    'rule': rule_name,
                    'status': 'error',
                    'message': f"Validation error: {str(e)}"
                })
        
        # Calculate overall status and confidence
        validation_results['confidence_score'] = self._calculate_confidence_score(validation_results)
        validation_results['overall_status'] = self._determine_overall_status(validation_results)
        
        return validation_results
    
    def _validate_payslip_recency(self, documents: List[Dict], applicant_info: Dict, application_data: Dict) -> Dict[str, Any]:
        """Validate that payslips are recent enough"""
        payslips = [doc for doc in documents if doc.get('document_type') == 'payslip']
        
        if not payslips:
            return {
                'rule': 'payslip_recency',
                'status': 'skip',
                'message': 'No payslips found for validation'
            }
        
        cutoff_date = datetime.now() - timedelta(days=30 * self.settings.PAYSLIP_RECENCY_MONTHS)
        recent_payslips = []
        
        for payslip in payslips:
            extracted_fields = payslip.get('extracted_fields', {})
            pay_date_field = extracted_fields.get('pay_date') or extracted_fields.get('pay_period')
            
            if pay_date_field:
                pay_date_str = pay_date_field.get('value', '')
                pay_date = self._parse_date(pay_date_str)
                
                if pay_date and pay_date >= cutoff_date:
                    recent_payslips.append(payslip)
        
        if len(recent_payslips) >= 1:
            return {
                'rule': 'payslip_recency',
                'status': 'pass',
                'code': 'PAYSLIP_RECENT',
                'message': f'Found {len(recent_payslips)} recent payslip(s) within {self.settings.PAYSLIP_RECENCY_MONTHS} months',
                'details': {'recent_count': len(recent_payslips), 'total_count': len(payslips)}
            }
        else:
            return {
                'rule': 'payslip_recency',
                'status': 'fail',
                'code': 'PAYSLIP_OLD',
                'severity': 'high',
                'message': f'No recent payslips found within {self.settings.PAYSLIP_RECENCY_MONTHS} months',
                'details': {'recent_count': 0, 'total_count': len(payslips)}
            }
    
    def _validate_name_matching(self, documents: List[Dict], applicant_info: Dict, application_data: Dict) -> Dict[str, Any]:
        """Validate name consistency across documents"""
        applicant_name = applicant_info.get('full_name', '').strip()
        
        if not applicant_name:
            return {
                'rule': 'name_matching',
                'status': 'warning',
                'message': 'No applicant name provided for comparison'
            }
        
        # Extract names from documents
        document_names = []
        name_fields = ['full_name', 'employee_name', 'account_holder', 'name']
        
        for doc in documents:
            extracted_fields = doc.get('extracted_fields', {})
            
            for field_name in name_fields:
                if field_name in extracted_fields:
                    doc_name = extracted_fields[field_name].get('value', '').strip()
                    if doc_name:
                        document_names.append({
                            'name': doc_name,
                            'document': doc.get('filename', 'Unknown'),
                            'document_type': doc.get('document_type', 'Unknown'),
                            'confidence': extracted_fields[field_name].get('confidence', 0.5)
                        })
        
        if not document_names:
            return {
                'rule': 'name_matching',
                'status': 'warning',
                'message': 'No names found in documents for comparison'
            }
        
        # Compare names
        mismatches = []
        matches = []
        
        for doc_name_info in document_names:
            doc_name = doc_name_info['name']
            similarity = fuzz.ratio(applicant_name.lower(), doc_name.lower())
            
            if similarity >= self.settings.NAME_MATCH_THRESHOLD:
                matches.append({**doc_name_info, 'similarity': similarity})
            else:
                mismatches.append({**doc_name_info, 'similarity': similarity})
        
        if mismatches:
            return {
                'rule': 'name_matching',
                'status': 'fail',
                'code': 'NAME_MISMATCH',
                'severity': 'medium',
                'message': f'Name mismatches found in {len(mismatches)} document(s)',
                'details': {
                    'applicant_name': applicant_name,
                    'matches': matches,
                    'mismatches': mismatches,
                    'threshold': self.settings.NAME_MATCH_THRESHOLD
                },
                'requires_manual_review': True
            }
        else:
            return {
                'rule': 'name_matching',
                'status': 'pass',
                'code': 'NAME_MATCH',
                'message': f'All names match applicant name (threshold: {self.settings.NAME_MATCH_THRESHOLD}%)',
                'details': {'matches': matches}
            }
    
    def _validate_abn(self, documents: List[Dict], applicant_info: Dict, application_data: Dict) -> Dict[str, Any]:
        """Validate ABN for self-employed applicants"""
        employment_type = applicant_info.get('employment_type', '')
        
        if 'self-employed' not in employment_type.lower():
            return {
                'rule': 'abn_validation',
                'status': 'skip',
                'message': 'ABN validation not required for non-self-employed applicants'
            }
        
        # Look for ABN in documents
        abn_documents = []
        for doc in documents:
            if 'abn' in doc.get('document_type', '').lower():
                abn_documents.append(doc)
            
            # Also check for ABN entities in extracted data
            entities = doc.get('extracted_data', {}).get('entities', [])
            abn_entities = [e for e in entities if e.get('type') == 'abn']
            
            if abn_entities:
                abn_documents.append(doc)
        
        if not abn_documents:
            return {
                'rule': 'abn_validation',
                'status': 'fail',
                'code': 'ABN_MISSING',
                'severity': 'high',
                'message': 'No ABN documentation found for self-employed applicant'
            }
        
        # Validate ABN format
        valid_abns = []
        invalid_abns = []
        
        for doc in abn_documents:
            entities = doc.get('extracted_data', {}).get('entities', [])
            abn_entities = [e for e in entities if e.get('type') == 'abn']
            
            for abn_entity in abn_entities:
                abn = abn_entity.get('text', '').replace(' ', '')
                
                if self._validate_abn_format(abn):
                    valid_abns.append({
                        'abn': abn,
                        'document': doc.get('filename', 'Unknown'),
                        'confidence': abn_entity.get('confidence', 0.5)
                    })
                else:
                    invalid_abns.append({
                        'abn': abn,
                        'document': doc.get('filename', 'Unknown')
                    })
        
        if valid_abns:
            # Optionally check ABN with Australian Business Register
            abn_lookup_result = self._lookup_abn(valid_abns[0]['abn'])
            
            return {
                'rule': 'abn_validation',
                'status': 'pass',
                'code': 'ABN_VALID',
                'message': f'Valid ABN found: {valid_abns[0]["abn"]}',
                'details': {
                    'valid_abns': valid_abns,
                    'lookup_result': abn_lookup_result
                }
            }
        else:
            return {
                'rule': 'abn_validation',
                'status': 'fail',
                'code': 'ABN_INVALID',
                'severity': 'medium',
                'message': 'Invalid ABN format found',
                'details': {'invalid_abns': invalid_abns},
                'requires_manual_review': True
            }
    
    def _validate_required_documents(self, documents: List[Dict], applicant_info: Dict, application_data: Dict) -> Dict[str, Any]:
        """Validate that all required documents are present"""
        employment_type = applicant_info.get('employment_type', '').lower()
        
        # Define required documents based on employment type
        if 'salaried' in employment_type or 'payg' in employment_type:
            required_types = ['id_document', 'payslip', 'bank_statement']
            recommended_count = {'payslip': 2, 'bank_statement': 3}
        elif 'self-employed' in employment_type:
            required_types = ['id_document', 'tax_return', 'abn_document', 'financial_statement']
            recommended_count = {'tax_return': 2}
        else:
            required_types = ['id_document']
            recommended_count = {}
        
        # Count documents by type
        doc_counts = {}
        for doc in documents:
            doc_type = doc.get('document_type', 'unknown')
            doc_counts[doc_type] = doc_counts.get(doc_type, 0) + 1
        
        missing_required = []
        insufficient_count = []
        
        for req_type in required_types:
            if req_type not in doc_counts:
                missing_required.append(req_type)
            elif req_type in recommended_count:
                if doc_counts[req_type] < recommended_count[req_type]:
                    insufficient_count.append({
                        'type': req_type,
                        'current': doc_counts[req_type],
                        'recommended': recommended_count[req_type]
                    })
        
        if missing_required:
            return {
                'rule': 'required_documents',
                'status': 'fail',
                'code': 'MISSING_REQUIRED_DOCS',
                'severity': 'high',
                'message': f'Missing required documents: {", ".join(missing_required)}',
                'details': {
                    'missing': missing_required,
                    'employment_type': employment_type,
                    'document_counts': doc_counts
                }
            }
        elif insufficient_count:
            return {
                'rule': 'required_documents',
                'status': 'warning',
                'code': 'INSUFFICIENT_DOC_COUNT',
                'message': f'Insufficient document count for optimal assessment',
                'details': {'insufficient': insufficient_count}
            }
        else:
            return {
                'rule': 'required_documents',
                'status': 'pass',
                'code': 'REQUIRED_DOCS_COMPLETE',
                'message': 'All required documents present',
                'details': {'document_counts': doc_counts}
            }
    
    def _validate_document_quality(self, documents: List[Dict], applicant_info: Dict, application_data: Dict) -> Dict[str, Any]:
        """Validate document quality based on OCR confidence scores"""
        low_confidence_docs = []
        
        for doc in documents:
            extracted_data = doc.get('extracted_data', {})
            confidence_scores = extracted_data.get('confidence_scores', {})
            overall_confidence = confidence_scores.get('overall', 1.0)
            
            if overall_confidence < self.settings.OCR_CONFIDENCE_THRESHOLD:
                low_confidence_docs.append({
                    'document': doc.get('filename', 'Unknown'),
                    'type': doc.get('document_type', 'Unknown'),
                    'confidence': overall_confidence,
                    'threshold': self.settings.OCR_CONFIDENCE_THRESHOLD
                })
        
        if low_confidence_docs:
            return {
                'rule': 'document_quality',
                'status': 'warning',
                'code': 'LOW_OCR_CONFIDENCE',
                'message': f'{len(low_confidence_docs)} document(s) have low OCR confidence',
                'details': {'low_confidence_docs': low_confidence_docs},
                'requires_manual_review': True
            }
        else:
            return {
                'rule': 'document_quality',
                'status': 'pass',
                'code': 'OCR_CONFIDENCE_OK',
                'message': 'All documents have acceptable OCR confidence'
            }
    
    def _validate_abn_format(self, abn: str) -> bool:
        """Validate ABN format (11 digits with checksum)"""
        if not abn or len(abn) != 11 or not abn.isdigit():
            return False
        
        # ABN checksum validation
        weights = [10, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
        
        # Subtract 1 from first digit
        first_digit = int(abn[0]) - 1
        if first_digit < 0:
            return False
        
        # Calculate weighted sum
        total = first_digit * weights[0]
        for i in range(1, 11):
            total += int(abn[i]) * weights[i]
        
        # Check if divisible by 89
        return total % 89 == 0
    
    def _lookup_abn(self, abn: str) -> Optional[Dict[str, Any]]:
        """Lookup ABN using Australian Business Register API (if available)"""
        if not self.settings.ABN_LOOKUP_API_KEY:
            return {'status': 'api_not_configured'}
        
        try:
            # This would be replaced with actual ABN lookup API call
            # For now, return a placeholder
            return {
                'status': 'success',
                'abn': abn,
                'business_name': 'Business Name (API lookup not implemented)',
                'active': True
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string into datetime object"""
        if not date_str:
            return None
        
        # Common date formats
        formats = [
            '%d/%m/%Y', '%d-%m-%Y', '%d.%m.%Y',
            '%d/%m/%y', '%d-%m-%y', '%d.%m.%y',
            '%Y-%m-%d', '%Y/%m/%d',
            '%d %B %Y', '%d %b %Y',
            '%B %d, %Y', '%b %d, %Y'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except ValueError:
                continue
        
        return None
    
    def _calculate_confidence_score(self, validation_results: Dict[str, Any]) -> float:
        """Calculate overall confidence score based on validation results"""
        total_checks = len(validation_results['passed_checks']) + len(validation_results['failed_checks'])
        
        if total_checks == 0:
            return 0.0
        
        passed_weight = len(validation_results['passed_checks']) * 1.0
        failed_weight = len(validation_results['failed_checks']) * -0.5
        warning_weight = len(validation_results['warnings']) * -0.2
        
        score = (passed_weight + failed_weight + warning_weight) / total_checks
        return max(0.0, min(1.0, score))  # Clamp between 0 and 1
    
    def _determine_overall_status(self, validation_results: Dict[str, Any]) -> str:
        """Determine overall validation status"""
        if validation_results['failed_checks']:
            high_severity_failures = any(
                flag.get('severity') == 'high' 
                for flag in validation_results['flags']
            )
            if high_severity_failures:
                return 'rejected'
            else:
                return 'requires_attention'
        
        if validation_results['requires_manual_review']:
            return 'requires_review'
        
        if validation_results['warnings']:
            return 'approved_with_conditions'
        
        return 'approved'
