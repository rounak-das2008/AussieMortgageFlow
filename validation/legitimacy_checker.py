import streamlit as st
from typing import Dict, List, Optional, Any, Tuple
import re
from datetime import datetime
import statistics

class DocumentLegitimacyChecker:
    """AI-powered document legitimacy and authenticity checker"""
    
    def __init__(self):
        self.suspicious_patterns = {
            'text_inconsistencies': [
                r'(?i)(test|sample|example|dummy)',  # Test/sample documents
                r'(?i)(photoshop|edit|fake)',  # Obvious editing indicators
                r'[A-Z]{10,}',  # Unusual long uppercase sequences
                r'\d{4,}\s*\d{4,}\s*\d{4,}'  # Repeated number patterns
            ],
            'formatting_issues': [
                'irregular_spacing',
                'font_inconsistencies',
                'alignment_issues',
                'resolution_mismatches'
            ],
            'content_anomalies': [
                'unrealistic_amounts',
                'impossible_dates',
                'invalid_calculations',
                'missing_mandatory_fields'
            ]
        }
        
        # Australian document standards
        self.australian_standards = {
            'payslip': {
                'required_fields': ['employer', 'employee_name', 'pay_period', 'gross_pay', 'net_pay'],
                'optional_fields': ['tax_withheld', 'super_contribution', 'leave_balances'],
                'format_checks': ['abn_format', 'tfn_privacy']
            },
            'bank_statement': {
                'required_fields': ['account_holder', 'account_number', 'statement_period', 'transactions'],
                'format_checks': ['bsb_format', 'running_balance'],
                'business_rules': ['balance_calculations']
            },
            'drivers_license': {
                'required_fields': ['full_name', 'license_number', 'date_of_birth', 'address'],
                'format_checks': ['license_number_format', 'state_validation'],
                'security_features': ['photo_quality', 'hologram_indicators']
            },
            'passport': {
                'required_fields': ['full_name', 'passport_number', 'date_of_birth', 'expiry_date'],
                'format_checks': ['passport_number_format', 'mrz_validation'],
                'security_features': ['photo_quality', 'machine_readable_zone']
            }
        }
    
    def check_document_legitimacy(self, document_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform comprehensive legitimacy check on a document
        
        Args:
            document_data: Complete document data including extracted text and metadata
        
        Returns:
            Legitimacy assessment with confidence scores and recommendations
        """
        document_type = document_data.get('document_type', 'unknown')
        extracted_data = document_data.get('extracted_data', {})
        extracted_fields = document_data.get('extracted_fields', {})
        
        legitimacy_result = {
            'document_id': document_data.get('filename', 'unknown'),
            'document_type': document_type,
            'overall_legitimacy_score': 0.0,
            'risk_level': 'unknown',
            'checks_performed': [],
            'issues_found': [],
            'recommendations': [],
            'confidence_assessment': {},
            'timestamp': datetime.now().isoformat()
        }
        
        # Perform various legitimacy checks
        checks = [
            self._check_text_patterns,
            self._check_format_compliance,
            self._check_content_validity,
            self._check_consistency,
            self._check_australian_standards,
            self._check_ocr_quality_indicators
        ]
        
        total_score = 0.0
        for check_func in checks:
            try:
                check_result = check_func(document_data, extracted_data, extracted_fields)
                legitimacy_result['checks_performed'].append(check_result['check_name'])
                
                if check_result['issues']:
                    legitimacy_result['issues_found'].extend(check_result['issues'])
                
                if check_result['recommendations']:
                    legitimacy_result['recommendations'].extend(check_result['recommendations'])
                
                total_score += check_result['score']
                
            except Exception as e:
                st.warning(f"Legitimacy check failed: {check_func.__name__}: {str(e)}")
        
        # Calculate overall score
        legitimacy_result['overall_legitimacy_score'] = total_score / len(checks) if checks else 0.0
        legitimacy_result['risk_level'] = self._determine_risk_level(legitimacy_result['overall_legitimacy_score'])
        legitimacy_result['confidence_assessment'] = self._assess_confidence(extracted_data, legitimacy_result)
        
        return legitimacy_result
    
    def _check_text_patterns(self, document_data: Dict, extracted_data: Dict, extracted_fields: Dict) -> Dict[str, Any]:
        """Check for suspicious text patterns"""
        text = extracted_data.get('text', '')
        issues = []
        score = 1.0
        
        # Check for suspicious patterns
        for pattern in self.suspicious_patterns['text_inconsistencies']:
            if re.search(pattern, text):
                issues.append({
                    'type': 'suspicious_text_pattern',
                    'severity': 'medium',
                    'description': f'Suspicious text pattern found: {pattern}',
                    'location': 'document_text'
                })
                score -= 0.2
        
        # Check for repeated characters or obvious typos
        repeated_chars = re.findall(r'(.)\1{4,}', text)
        if repeated_chars:
            issues.append({
                'type': 'repeated_characters',
                'severity': 'low',
                'description': 'Unusual repeated character sequences found',
                'details': repeated_chars[:5]  # Limit to first 5
            })
            score -= 0.1
        
        return {
            'check_name': 'text_pattern_analysis',
            'score': max(0.0, score),
            'issues': issues,
            'recommendations': ['Manual review recommended for suspicious patterns'] if issues else []
        }
    
    def _check_format_compliance(self, document_data: Dict, extracted_data: Dict, extracted_fields: Dict) -> Dict[str, Any]:
        """Check document format compliance with Australian standards"""
        document_type = document_data.get('document_type', 'unknown')
        issues = []
        score = 1.0
        
        if document_type in self.australian_standards:
            standards = self.australian_standards[document_type]
            required_fields = standards.get('required_fields', [])
            
            # Check for required fields
            missing_fields = []
            for field in required_fields:
                if field not in extracted_fields or not extracted_fields[field].get('value'):
                    missing_fields.append(field)
            
            if missing_fields:
                issues.append({
                    'type': 'missing_required_fields',
                    'severity': 'high',
                    'description': f'Missing required fields: {", ".join(missing_fields)}',
                    'fields': missing_fields
                })
                score -= 0.3 * (len(missing_fields) / len(required_fields))
        
        return {
            'check_name': 'format_compliance',
            'score': max(0.0, score),
            'issues': issues,
            'recommendations': ['Verify document completeness'] if issues else []
        }
    
    def _check_content_validity(self, document_data: Dict, extracted_data: Dict, extracted_fields: Dict) -> Dict[str, Any]:
        """Check content validity and business rules"""
        document_type = document_data.get('document_type', 'unknown')
        issues = []
        score = 1.0
        
        # Date validation
        date_fields = ['date_of_birth', 'pay_date', 'statement_date', 'expiry_date']
        for field_name in date_fields:
            if field_name in extracted_fields:
                date_value = extracted_fields[field_name].get('value', '')
                if not self._validate_date_reasonableness(date_value, field_name):
                    issues.append({
                        'type': 'invalid_date',
                        'severity': 'medium',
                        'description': f'Questionable date in field {field_name}: {date_value}',
                        'field': field_name
                    })
                    score -= 0.2
        
        # Amount validation for financial documents
        if document_type in ['payslip', 'bank_statement']:
            amount_fields = ['gross_pay', 'net_pay', 'balance', 'transaction_amount']
            for field_name in amount_fields:
                if field_name in extracted_fields:
                    amount_value = extracted_fields[field_name].get('value', '')
                    if not self._validate_amount_reasonableness(amount_value):
                        issues.append({
                            'type': 'unrealistic_amount',
                            'severity': 'medium',
                            'description': f'Potentially unrealistic amount: {amount_value}',
                            'field': field_name
                        })
                        score -= 0.1
        
        return {
            'check_name': 'content_validity',
            'score': max(0.0, score),
            'issues': issues,
            'recommendations': ['Verify date and amount accuracy'] if issues else []
        }
    
    def _check_consistency(self, document_data: Dict, extracted_data: Dict, extracted_fields: Dict) -> Dict[str, Any]:
        """Check internal consistency within the document"""
        issues = []
        score = 1.0
        
        # Name consistency check
        name_fields = ['full_name', 'employee_name', 'account_holder']
        names_found = []
        
        for field in name_fields:
            if field in extracted_fields:
                name = extracted_fields[field].get('value', '').strip()
                if name:
                    names_found.append(name)
        
        if len(set(names_found)) > 1:
            issues.append({
                'type': 'name_inconsistency',
                'severity': 'medium',
                'description': 'Multiple different names found in document',
                'details': names_found
            })
            score -= 0.3
        
        # Date sequence validation
        date_fields = [field for field in extracted_fields.keys() if 'date' in field.lower()]
        if len(date_fields) >= 2:
            dates = []
            for field in date_fields:
                date_str = extracted_fields[field].get('value', '')
                parsed_date = self._parse_date_string(date_str)
                if parsed_date:
                    dates.append((field, parsed_date))
            
            # Check for logical date sequences (e.g., issue date before expiry date)
            if not self._validate_date_sequence(dates):
                issues.append({
                    'type': 'illogical_date_sequence',
                    'severity': 'medium',
                    'description': 'Dates do not follow logical sequence',
                    'details': [f"{field}: {date}" for field, date in dates]
                })
                score -= 0.2
        
        return {
            'check_name': 'internal_consistency',
            'score': max(0.0, score),
            'issues': issues,
            'recommendations': ['Manual verification of inconsistencies'] if issues else []
        }
    
    def _check_australian_standards(self, document_data: Dict, extracted_data: Dict, extracted_fields: Dict) -> Dict[str, Any]:
        """Check compliance with Australian document standards"""
        document_type = document_data.get('document_type', 'unknown')
        issues = []
        score = 1.0
        
        # ABN format validation for business documents
        entities = extracted_data.get('entities', [])
        abn_entities = [e for e in entities if e.get('type') == 'abn']
        
        for abn_entity in abn_entities:
            abn = abn_entity.get('text', '').replace(' ', '')
            if not self._validate_abn_checksum(abn):
                issues.append({
                    'type': 'invalid_abn',
                    'severity': 'high',
                    'description': f'Invalid ABN format or checksum: {abn}',
                    'value': abn
                })
                score -= 0.4
        
        # BSB validation for bank statements
        if document_type == 'bank_statement':
            bsb_pattern = r'\b\d{3}-\d{3}\b'
            bsb_matches = re.findall(bsb_pattern, extracted_data.get('text', ''))
            
            for bsb in bsb_matches:
                if not self._validate_bsb_format(bsb):
                    issues.append({
                        'type': 'invalid_bsb',
                        'severity': 'medium',
                        'description': f'Invalid BSB format: {bsb}',
                        'value': bsb
                    })
                    score -= 0.2
        
        return {
            'check_name': 'australian_standards',
            'score': max(0.0, score),
            'issues': issues,
            'recommendations': ['Verify Australian format compliance'] if issues else []
        }
    
    def _check_ocr_quality_indicators(self, document_data: Dict, extracted_data: Dict, extracted_fields: Dict) -> Dict[str, Any]:
        """Check OCR quality indicators that might suggest document tampering"""
        issues = []
        score = 1.0
        
        confidence_scores = extracted_data.get('confidence_scores', {})
        overall_confidence = confidence_scores.get('overall', 1.0)
        
        # Very low confidence might indicate poor quality or tampering
        if overall_confidence < 0.3:
            issues.append({
                'type': 'very_low_ocr_confidence',
                'severity': 'medium',
                'description': f'Very low OCR confidence: {overall_confidence:.2f}',
                'confidence': overall_confidence
            })
            score -= 0.3
        
        # Check for highly variable confidence across the document
        page_scores = confidence_scores.get('page_scores', [])
        if len(page_scores) > 1:
            confidence_variance = statistics.variance(page_scores) if len(page_scores) > 1 else 0
            if confidence_variance > 0.2:  # High variance
                issues.append({
                    'type': 'confidence_variance',
                    'severity': 'low',
                    'description': 'High variance in OCR confidence across document sections',
                    'variance': confidence_variance
                })
                score -= 0.1
        
        return {
            'check_name': 'ocr_quality_indicators',
            'score': max(0.0, score),
            'issues': issues,
            'recommendations': ['Consider manual review for quality issues'] if issues else []
        }
    
    def _validate_date_reasonableness(self, date_str: str, field_type: str) -> bool:
        """Validate if a date is reasonable for the field type"""
        parsed_date = self._parse_date_string(date_str)
        if not parsed_date:
            return False
        
        current_date = datetime.now()
        
        # Date of birth should be between 18 and 100 years ago
        if field_type == 'date_of_birth':
            min_date = current_date.replace(year=current_date.year - 100)
            max_date = current_date.replace(year=current_date.year - 18)
            return min_date <= parsed_date <= max_date
        
        # Pay dates should be within last 2 years
        elif field_type == 'pay_date':
            min_date = current_date.replace(year=current_date.year - 2)
            return min_date <= parsed_date <= current_date
        
        # Expiry dates should be in the future (for valid documents)
        elif field_type == 'expiry_date':
            return parsed_date >= current_date
        
        return True
    
    def _validate_amount_reasonableness(self, amount_str: str) -> bool:
        """Validate if an amount is reasonable"""
        # Extract numeric value
        numeric_match = re.search(r'[\d,]+\.?\d*', amount_str.replace('$', '').replace(',', ''))
        if not numeric_match:
            return False
        
        try:
            amount = float(numeric_match.group().replace(',', ''))
            # Check for unreasonably high amounts (> $1M) or negative amounts
            return 0 <= amount <= 1000000
        except ValueError:
            return False
    
    def _parse_date_string(self, date_str: str) -> Optional[datetime]:
        """Parse date string into datetime object"""
        if not date_str:
            return None
        
        formats = [
            '%d/%m/%Y', '%d-%m-%Y', '%d.%m.%Y',
            '%d/%m/%y', '%d-%m-%y', '%d.%m.%y',
            '%Y-%m-%d', '%Y/%m/%d'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except ValueError:
                continue
        
        return None
    
    def _validate_date_sequence(self, dates: List[tuple[str, datetime]]) -> bool:
        """Validate logical sequence of dates"""
        # Simple validation: issue dates should be before expiry dates
        issue_dates = [date for field, date in dates if 'issue' in field.lower() or 'start' in field.lower()]
        expiry_dates = [date for field, date in dates if 'expiry' in field.lower() or 'end' in field.lower()]
        
        if issue_dates and expiry_dates:
            return min(issue_dates) < max(expiry_dates)
        
        return True
    
    def _validate_abn_checksum(self, abn: str) -> bool:
        """Validate ABN checksum"""
        if not abn or len(abn) != 11 or not abn.isdigit():
            return False
        
        weights = [10, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
        first_digit = int(abn[0]) - 1
        
        if first_digit < 0:
            return False
        
        total = first_digit * weights[0]
        for i in range(1, 11):
            total += int(abn[i]) * weights[i]
        
        return total % 89 == 0
    
    def _validate_bsb_format(self, bsb: str) -> bool:
        """Validate BSB format (simple validation)"""
        # BSB should be 6 digits in XXX-XXX format
        clean_bsb = bsb.replace('-', '')
        return len(clean_bsb) == 6 and clean_bsb.isdigit()
    
    def _determine_risk_level(self, score: float) -> str:
        """Determine risk level based on legitimacy score"""
        if score >= 0.8:
            return 'low'
        elif score >= 0.6:
            return 'medium'
        elif score >= 0.4:
            return 'high'
        else:
            return 'very_high'
    
    def _assess_confidence(self, extracted_data: Dict, legitimacy_result: Dict) -> Dict[str, Any]:
        """Assess confidence in the legitimacy assessment"""
        ocr_confidence = extracted_data.get('confidence_scores', {}).get('overall', 1.0)
        issues_count = len(legitimacy_result['issues_found'])
        
        # Confidence decreases with more issues and lower OCR quality
        base_confidence = 0.9
        issue_penalty = min(0.4, issues_count * 0.1)
        ocr_penalty = (1.0 - ocr_confidence) * 0.3
        
        final_confidence = max(0.1, base_confidence - issue_penalty - ocr_penalty)
        
        return {
            'assessment_confidence': final_confidence,
            'factors': {
                'ocr_quality': ocr_confidence,
                'issues_found': issues_count,
                'data_completeness': len(extracted_data.get('form_fields', {})) / 10  # Normalize
            }
        }
    
    def render_legitimacy_report(self, legitimacy_result: Dict[str, Any]):
        """Render Streamlit UI for legitimacy assessment"""
        st.subheader("🔍 Document Legitimacy Assessment")
        
        # Overall score and risk level
        col1, col2, col3 = st.columns(3)
        
        with col1:
            score = legitimacy_result['overall_legitimacy_score']
            if score >= 0.8:
                st.success(f"**Legitimacy Score: {score:.2f}**")
            elif score >= 0.6:
                st.warning(f"**Legitimacy Score: {score:.2f}**")
            else:
                st.error(f"**Legitimacy Score: {score:.2f}**")
        
        with col2:
            risk_level = legitimacy_result['risk_level']
            risk_colors = {
                'low': '🟢 Low Risk',
                'medium': '🟡 Medium Risk',
                'high': '🟠 High Risk',
                'very_high': '🔴 Very High Risk'
            }
            st.write(f"**Risk Level:** {risk_colors.get(risk_level, risk_level)}")
        
        with col3:
            confidence = legitimacy_result['confidence_assessment'].get('assessment_confidence', 0.0)
            st.write(f"**Assessment Confidence:** {confidence:.2f}")
        
        # Issues found
        if legitimacy_result['issues_found']:
            st.markdown("**⚠️ Issues Identified:**")
            for issue in legitimacy_result['issues_found']:
                severity_icons = {'low': '🟡', 'medium': '🟠', 'high': '🔴'}
                icon = severity_icons.get(issue.get('severity', 'medium'), '⚠️')
                st.write(f"{icon} **{issue.get('type', 'Unknown')}**: {issue.get('description', 'No description')}")
        else:
            st.success("✅ No significant issues detected")
        
        # Recommendations
        if legitimacy_result['recommendations']:
            st.markdown("**💡 Recommendations:**")
            for rec in legitimacy_result['recommendations']:
                st.write(f"• {rec}")
        
        # Confidence factors
        with st.expander("Assessment Details"):
            st.json(legitimacy_result['confidence_assessment'])
