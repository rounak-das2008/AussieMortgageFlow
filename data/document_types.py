from typing import Dict, List, Optional

class DocumentTypeManager:
    """Manages document types and requirements for Australian mortgage applications"""
    
    def __init__(self):
        # Australian mortgage document types with their properties
        self.document_types = {
            # Identity Documents (100-point system)
            'australian_passport': {
                'name': 'Australian Passport',
                'category': 'Identity',
                'points': 70,
                'description': 'Valid Australian passport',
                'required_for': ['salaried', 'self-employed', 'contract'],
                'validation_fields': ['full_name', 'passport_number', 'date_of_birth', 'expiry_date']
            },
            'drivers_license': {
                'name': "Driver's License",
                'category': 'Identity',
                'points': 40,
                'description': 'Australian state or territory driver\'s license',
                'required_for': ['salaried', 'self-employed', 'contract'],
                'validation_fields': ['full_name', 'license_number', 'date_of_birth', 'address']
            },
            'medicare_card': {
                'name': 'Medicare Card',
                'category': 'Identity',
                'points': 40,
                'description': 'Australian Medicare card',
                'required_for': ['salaried', 'self-employed', 'contract'],
                'validation_fields': ['full_name', 'medicare_number', 'reference_number']
            },
            'birth_certificate': {
                'name': 'Birth Certificate',
                'category': 'Identity',
                'points': 70,
                'description': 'Australian birth certificate',
                'required_for': [],
                'validation_fields': ['full_name', 'date_of_birth', 'place_of_birth']
            },
            'citizenship_certificate': {
                'name': 'Australian Citizenship Certificate',
                'category': 'Identity',
                'points': 70,
                'description': 'Australian citizenship certificate',
                'required_for': [],
                'validation_fields': ['full_name', 'certificate_number', 'date_of_birth']
            },
            
            # Utility bills and secondary documents
            'utility_bill': {
                'name': 'Utility Bill',
                'category': 'Identity',
                'points': 25,
                'description': 'Recent utility bill (electricity, gas, water)',
                'required_for': [],
                'validation_fields': ['name', 'address', 'bill_date', 'account_number']
            },
            'council_rates': {
                'name': 'Council Rates Notice',
                'category': 'Identity',
                'points': 25,
                'description': 'Recent council rates notice',
                'required_for': [],
                'validation_fields': ['name', 'property_address', 'notice_date']
            },
            
            # Income Documents - Salaried
            'payslip': {
                'name': 'Payslip',
                'category': 'Income',
                'points': 0,
                'description': 'Most recent payslips (minimum 2 required)',
                'required_for': ['salaried'],
                'validation_fields': ['employee_name', 'employer', 'pay_period', 'gross_pay', 'net_pay', 'pay_date']
            },
            'employment_letter': {
                'name': 'Employment Letter',
                'category': 'Income',
                'points': 0,
                'description': 'Letter from employer confirming employment and income',
                'required_for': [],
                'validation_fields': ['employee_name', 'employer', 'position', 'annual_salary', 'start_date']
            },
            'group_certificate': {
                'name': 'PAYG Payment Summary',
                'category': 'Income',
                'points': 0,
                'description': 'PAYG payment summary or group certificate',
                'required_for': [],
                'validation_fields': ['employee_name', 'employer', 'financial_year', 'gross_income', 'tax_withheld']
            },
            
            # Income Documents - Self-Employed
            'tax_return': {
                'name': 'Tax Return',
                'category': 'Income',
                'points': 0,
                'description': 'Individual tax returns (last 2 years required)',
                'required_for': ['self-employed'],
                'validation_fields': ['taxpayer_name', 'financial_year', 'taxable_income', 'tax_payable']
            },
            'notice_of_assessment': {
                'name': 'ATO Notice of Assessment',
                'category': 'Income',
                'points': 0,
                'description': 'ATO Notice of Assessment (last 2 years required)',
                'required_for': ['self-employed'],
                'validation_fields': ['taxpayer_name', 'financial_year', 'taxable_income', 'notice_date']
            },
            'business_tax_return': {
                'name': 'Business Tax Return',
                'category': 'Income',
                'points': 0,
                'description': 'Company/partnership/trust tax returns',
                'required_for': ['self-employed'],
                'validation_fields': ['business_name', 'abn', 'financial_year', 'net_income']
            },
            'financial_statements': {
                'name': 'Financial Statements',
                'category': 'Income',
                'points': 0,
                'description': 'Profit & loss statements or accountant-prepared financials',
                'required_for': ['self-employed'],
                'validation_fields': ['business_name', 'period', 'revenue', 'expenses', 'net_profit']
            },
            'abn_registration': {
                'name': 'ABN Registration',
                'category': 'Income',
                'points': 0,
                'description': 'ABN registration evidence',
                'required_for': ['self-employed'],
                'validation_fields': ['business_name', 'abn', 'registration_date', 'business_type']
            },
            'bas_statement': {
                'name': 'BAS Statement',
                'category': 'Income',
                'points': 0,
                'description': 'Business Activity Statement (if applicable)',
                'required_for': [],
                'validation_fields': ['business_name', 'abn', 'quarter', 'gst_payable']
            },
            
            # Assets and Savings
            'bank_statement': {
                'name': 'Bank Statement',
                'category': 'Assets',
                'points': 25,  # Can also count for ID verification
                'description': 'Bank statements (last 3-6 months)',
                'required_for': ['salaried', 'self-employed'],
                'validation_fields': ['account_holder', 'account_number', 'statement_period', 'opening_balance', 'closing_balance']
            },
            'savings_statement': {
                'name': 'Savings Account Statement',
                'category': 'Assets',
                'points': 0,
                'description': 'Savings account statements showing deposit history',
                'required_for': [],
                'validation_fields': ['account_holder', 'account_number', 'balance', 'statement_date']
            },
            'term_deposit': {
                'name': 'Term Deposit Certificate',
                'category': 'Assets',
                'points': 0,
                'description': 'Term deposit certificates or statements',
                'required_for': [],
                'validation_fields': ['account_holder', 'deposit_amount', 'interest_rate', 'maturity_date']
            },
            'shares_portfolio': {
                'name': 'Share Portfolio Statement',
                'category': 'Assets',
                'points': 0,
                'description': 'Share portfolio or managed fund statements',
                'required_for': [],
                'validation_fields': ['account_holder', 'portfolio_value', 'statement_date']
            },
            'gift_letter': {
                'name': 'Gift Letter',
                'category': 'Assets',
                'points': 0,
                'description': 'Gifted deposit letter from family member',
                'required_for': [],
                'validation_fields': ['giftor_name', 'recipient_name', 'gift_amount', 'relationship', 'date']
            },
            
            # Liabilities
            'credit_card_statement': {
                'name': 'Credit Card Statement',
                'category': 'Liabilities',
                'points': 25,  # Can also count for ID verification
                'description': 'Credit card statements',
                'required_for': [],
                'validation_fields': ['account_holder', 'card_number', 'credit_limit', 'current_balance', 'statement_date']
            },
            'personal_loan_statement': {
                'name': 'Personal Loan Statement',
                'category': 'Liabilities',
                'points': 0,
                'description': 'Personal loan statements',
                'required_for': [],
                'validation_fields': ['borrower_name', 'loan_number', 'outstanding_balance', 'monthly_payment']
            },
            'car_loan_statement': {
                'name': 'Car Loan Statement',
                'category': 'Liabilities',
                'points': 0,
                'description': 'Car loan statements',
                'required_for': [],
                'validation_fields': ['borrower_name', 'loan_number', 'outstanding_balance', 'monthly_payment']
            },
            'mortgage_statement': {
                'name': 'Existing Mortgage Statement',
                'category': 'Liabilities',
                'points': 0,
                'description': 'Existing mortgage statements',
                'required_for': [],
                'validation_fields': ['borrower_name', 'property_address', 'outstanding_balance', 'monthly_payment']
            },
            'hecs_statement': {
                'name': 'HELP/HECS Statement',
                'category': 'Liabilities',
                'points': 0,
                'description': 'HELP/HECS debt statements',
                'required_for': [],
                'validation_fields': ['debtor_name', 'outstanding_balance', 'repayment_threshold']
            },
            
            # Property Documents
            'contract_of_sale': {
                'name': 'Contract of Sale',
                'category': 'Property',
                'points': 0,
                'description': 'Contract of sale for property being purchased',
                'required_for': ['purchase'],
                'validation_fields': ['vendor_name', 'purchaser_name', 'property_address', 'purchase_price', 'settlement_date']
            },
            'property_valuation': {
                'name': 'Property Valuation',
                'category': 'Property',
                'points': 0,
                'description': 'Professional property valuation',
                'required_for': [],
                'validation_fields': ['property_address', 'valuation_amount', 'valuer_name', 'valuation_date']
            },
            'building_inspection': {
                'name': 'Building Inspection Report',
                'category': 'Property',
                'points': 0,
                'description': 'Building and pest inspection report',
                'required_for': [],
                'validation_fields': ['property_address', 'inspector_name', 'inspection_date', 'overall_condition']
            },
            'rental_agreement': {
                'name': 'Rental Agreement',
                'category': 'Property',
                'points': 0,
                'description': 'Rental lease agreement for investment property',
                'required_for': [],
                'validation_fields': ['landlord_name', 'tenant_name', 'property_address', 'rental_amount', 'lease_term']
            },
            'property_management_statement': {
                'name': 'Property Management Statement',
                'category': 'Property',
                'points': 0,
                'description': 'Property management statement for rental income',
                'required_for': [],
                'validation_fields': ['property_address', 'rental_income', 'expenses', 'net_income', 'statement_period']
            },
            
            # Expenses and Living Costs
            'rental_receipt': {
                'name': 'Rental Receipt',
                'category': 'Expenses',
                'points': 0,
                'description': 'Rental payment receipts or bank statements showing rent',
                'required_for': [],
                'validation_fields': ['tenant_name', 'property_address', 'rental_amount', 'payment_date']
            },
            'childcare_statement': {
                'name': 'Childcare Statement',
                'category': 'Expenses',
                'points': 0,
                'description': 'Childcare fee statements',
                'required_for': [],
                'validation_fields': ['parent_name', 'child_name', 'fees', 'rebate_amount', 'net_cost']
            }
        }
        
        # Employment type requirements
        self.employment_requirements = {
            'salaried': {
                'required': ['payslip', 'bank_statement'],
                'recommended': ['employment_letter', 'group_certificate'],
                'id_documents_required': True,
                'minimum_payslips': 2,
                'minimum_bank_statements': 3
            },
            'self-employed': {
                'required': ['tax_return', 'notice_of_assessment', 'abn_registration', 'bank_statement'],
                'recommended': ['business_tax_return', 'financial_statements', 'bas_statement'],
                'id_documents_required': True,
                'minimum_tax_returns': 2,
                'minimum_bank_statements': 6
            },
            'contract': {
                'required': ['contract_agreement', 'bank_statement', 'payslip'],
                'recommended': ['client_letter', 'invoice_examples'],
                'id_documents_required': True,
                'minimum_contracts': 1,
                'minimum_bank_statements': 6
            }
        }
    
    def get_document_type_info(self, doc_type: str) -> Optional[Dict]:
        """Get information about a specific document type"""
        return self.document_types.get(doc_type)
    
    def get_all_document_types(self) -> List[str]:
        """Get all available document type names"""
        return [info['name'] for info in self.document_types.values()]
    
    def get_document_types_by_category(self, category: str) -> List[str]:
        """Get document types filtered by category"""
        return [
            info['name'] for doc_type, info in self.document_types.items()
            if info['category'].lower() == category.lower()
        ]
    
    def get_id_verification_documents(self) -> Dict[str, int]:
        """Get documents that count toward 100-point ID verification"""
        return {
            doc_type: info['points']
            for doc_type, info in self.document_types.items()
            if info['points'] > 0
        }
    
    def get_required_documents(self, employment_type: str, is_joint_application: bool = False) -> Dict[str, List[Dict]]:
        """
        Get required documents based on employment type and application type
        
        Args:
            employment_type: Type of employment (salaried, self-employed, etc.)
            is_joint_application: Whether this is a joint application
            
        Returns:
            Dictionary organized by category with document requirements
        """
        # Normalize employment type
        emp_type_key = employment_type.lower().replace('/', '').replace(' ', '').replace('-', '')
        if 'salaried' in emp_type_key or 'payg' in emp_type_key:
            emp_type_key = 'salaried'
        elif 'selfemployed' in emp_type_key or 'self' in emp_type_key:
            emp_type_key = 'self-employed'
        elif 'contract' in emp_type_key:
            emp_type_key = 'contract'
        else:
            emp_type_key = 'salaried'  # Default fallback
        
        requirements = self.employment_requirements.get(emp_type_key, self.employment_requirements['salaried'])
        
        # Build document checklist
        document_checklist = {
            'Identity Documents (100-Point System)': [],
            'Income Verification': [],
            'Assets & Savings': [],
            'Liabilities': [],
            'Property Documents': [],
            'Living Expenses': []
        }
        
        # Add identity documents (required for all)
        id_docs = [
            {
                'type': 'australian_passport',
                'name': 'Australian Passport (70 points)',
                'required': False,
                'description': 'Valid Australian passport'
            },
            {
                'type': 'drivers_license',
                'name': "Driver's License (40 points)",
                'required': False,
                'description': 'Australian state or territory driver\'s license'
            },
            {
                'type': 'medicare_card',
                'name': 'Medicare Card (40 points)',
                'required': False,
                'description': 'Australian Medicare card'
            },
            {
                'type': 'utility_bill',
                'name': 'Utility Bill (25 points)',
                'required': False,
                'description': 'Recent utility bill in your name'
            },
            {
                'type': 'council_rates',
                'name': 'Council Rates (25 points)',
                'required': False,
                'description': 'Recent council rates notice'
            }
        ]
        document_checklist['Identity Documents (100-Point System)'] = id_docs
        
        # Add employment-specific income documents
        if emp_type_key == 'salaried':
            income_docs = [
                {
                    'type': 'payslip',
                    'name': 'Recent Payslips (2 required)',
                    'required': True,
                    'description': 'Your two most recent payslips'
                },
                {
                    'type': 'employment_letter',
                    'name': 'Employment Letter',
                    'required': False,
                    'description': 'Letter from employer confirming income'
                },
                {
                    'type': 'group_certificate',
                    'name': 'PAYG Payment Summary',
                    'required': False,
                    'description': 'Most recent PAYG payment summary'
                }
            ]
        elif emp_type_key == 'self-employed':
            income_docs = [
                {
                    'type': 'tax_return',
                    'name': 'Personal Tax Returns (2 years)',
                    'required': True,
                    'description': 'Last 2 years personal tax returns'
                },
                {
                    'type': 'notice_of_assessment',
                    'name': 'ATO Notice of Assessment (2 years)',
                    'required': True,
                    'description': 'Last 2 years ATO assessment notices'
                },
                {
                    'type': 'business_tax_return',
                    'name': 'Business Tax Returns (2 years)',
                    'required': True,
                    'description': 'Company/partnership/trust tax returns'
                },
                {
                    'type': 'abn_registration',
                    'name': 'ABN Registration',
                    'required': True,
                    'description': 'ABN registration evidence'
                },
                {
                    'type': 'financial_statements',
                    'name': 'Financial Statements',
                    'required': False,
                    'description': 'Profit & loss statements or accountant-prepared financials'
                },
                {
                    'type': 'bas_statement',
                    'name': 'BAS Statements',
                    'required': False,
                    'description': 'Business Activity Statements (if applicable)'
                }
            ]
        else:  # contract/casual
            income_docs = [
                {
                    'type': 'payslip',
                    'name': 'Recent Payslips',
                    'required': True,
                    'description': 'Recent payslips or payment summaries'
                },
                {
                    'type': 'employment_letter',
                    'name': 'Contract Agreement',
                    'required': True,
                    'description': 'Current contract or employment agreement'
                }
            ]
        
        document_checklist['Income Verification'] = income_docs
        
        # Add common asset documents
        asset_docs = [
            {
                'type': 'bank_statement',
                'name': f'Bank Statements ({requirements.get("minimum_bank_statements", 3)} months)',
                'required': True,
                'description': 'Recent bank statements showing savings history'
            },
            {
                'type': 'savings_statement',
                'name': 'Savings Account Statements',
                'required': False,
                'description': 'Additional savings account statements'
            },
            {
                'type': 'term_deposit',
                'name': 'Term Deposit Certificates',
                'required': False,
                'description': 'Term deposit certificates (if applicable)'
            },
            {
                'type': 'shares_portfolio',
                'name': 'Share Portfolio Statements',
                'required': False,
                'description': 'Share or managed fund statements'
            },
            {
                'type': 'gift_letter',
                'name': 'Gift Letter',
                'required': False,
                'description': 'Gifted deposit letter (if applicable)'
            }
        ]
        document_checklist['Assets & Savings'] = asset_docs
        
        # Add liability documents
        liability_docs = [
            {
                'type': 'credit_card_statement',
                'name': 'Credit Card Statements',
                'required': False,
                'description': 'All credit card statements'
            },
            {
                'type': 'personal_loan_statement',
                'name': 'Personal Loan Statements',
                'required': False,
                'description': 'Personal loan statements (if applicable)'
            },
            {
                'type': 'car_loan_statement',
                'name': 'Car Loan Statements',
                'required': False,
                'description': 'Car loan statements (if applicable)'
            },
            {
                'type': 'mortgage_statement',
                'name': 'Existing Mortgage Statements',
                'required': False,
                'description': 'Current mortgage statements (if applicable)'
            },
            {
                'type': 'hecs_statement',
                'name': 'HELP/HECS Statement',
                'required': False,
                'description': 'HELP/HECS debt statement (if applicable)'
            }
        ]
        document_checklist['Liabilities'] = liability_docs
        
        # Add property documents
        property_docs = [
            {
                'type': 'contract_of_sale',
                'name': 'Contract of Sale',
                'required': False,
                'description': 'Signed contract of sale (for purchase)'
            },
            {
                'type': 'property_valuation',
                'name': 'Property Valuation',
                'required': False,
                'description': 'Professional property valuation'
            },
            {
                'type': 'rental_agreement',
                'name': 'Rental Agreement',
                'required': False,
                'description': 'Rental lease (for investment property)'
            }
        ]
        document_checklist['Property Documents'] = property_docs
        
        # Add expense documents
        expense_docs = [
            {
                'type': 'rental_receipt',
                'name': 'Rental Receipts',
                'required': False,
                'description': 'Rental payment evidence (if renting)'
            },
            {
                'type': 'childcare_statement',
                'name': 'Childcare Statements',
                'required': False,
                'description': 'Childcare fee statements (if applicable)'
            }
        ]
        document_checklist['Living Expenses'] = expense_docs
        
        # Double requirements for joint applications
        if is_joint_application:
            for category in document_checklist:
                if category == 'Identity Documents (100-Point System)':
                    # For joint applications, both applicants need ID verification
                    for doc in document_checklist[category]:
                        doc['description'] += ' (required for both applicants)'
                elif category == 'Income Verification':
                    # Both applicants may need income documentation
                    for doc in document_checklist[category]:
                        if doc['required']:
                            doc['description'] += ' (may be required for both applicants depending on income contribution)'
        
        return document_checklist
    
    def validate_document_completeness(self, employment_type: str, uploaded_docs: List[str], is_joint: bool = False) -> Dict[str, any]:
        """
        Validate if uploaded documents meet minimum requirements
        
        Args:
            employment_type: Type of employment
            uploaded_docs: List of uploaded document types
            is_joint: Whether this is a joint application
            
        Returns:
            Validation result with missing documents and completeness score
        """
        required_docs = self.get_required_documents(employment_type, is_joint)
        
        # Count required vs uploaded
        total_required = 0
        missing_required = []
        uploaded_required = 0
        
        for category, docs in required_docs.items():
            for doc in docs:
                if doc['required']:
                    total_required += 1
                    if doc['type'] in uploaded_docs:
                        uploaded_required += 1
                    else:
                        missing_required.append({
                            'category': category,
                            'type': doc['type'],
                            'name': doc['name'],
                            'description': doc['description']
                        })
        
        # Calculate completeness score
        completeness_score = (uploaded_required / total_required) if total_required > 0 else 1.0
        
        # Check ID verification separately
        id_docs_uploaded = [doc for doc in uploaded_docs if doc in self.get_id_verification_documents()]
        id_points = sum(self.document_types[doc]['points'] for doc in id_docs_uploaded if doc in self.document_types)
        id_verification_complete = id_points >= 100
        
        return {
            'completeness_score': completeness_score,
            'total_required': total_required,
            'uploaded_required': uploaded_required,
            'missing_required': missing_required,
            'id_verification_complete': id_verification_complete,
            'id_points': id_points,
            'is_complete': len(missing_required) == 0 and id_verification_complete
        }
    
    def get_document_validation_fields(self, doc_type: str) -> List[str]:
        """Get the expected validation fields for a document type"""
        if doc_type in self.document_types:
            return self.document_types[doc_type].get('validation_fields', [])
        return []
    
    def get_australian_business_document_types(self) -> List[str]:
        """Get document types specifically for Australian business verification"""
        business_docs = []
        for doc_type, info in self.document_types.items():
            if 'abn' in doc_type or 'business' in doc_type or 'bas' in doc_type:
                business_docs.append(info['name'])
        return business_docs
    
    def convert_friendly_name_to_type(self, friendly_name: str) -> Optional[str]:
        """Convert friendly display name back to document type key"""
        for doc_type, info in self.document_types.items():
            if info['name'] == friendly_name:
                return doc_type
        return None
