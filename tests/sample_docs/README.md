# Sample Documents for Testing

This directory contains sample documents for testing the Mortgage Document Automation System. These documents are designed to test various aspects of the OCR processing, validation engine, and Australian banking compliance features.

## Important Notice

⚠️ **These are sample documents for testing purposes only. Do not use real personal information or actual bank documents in this directory.**

## Document Categories

### Identity Documents (100-Point ID System)

#### Australian Passport (70 points)
- `sample_passport_john_doe.pdf` - Sample Australian passport
- **Expected fields**: Full name, passport number, date of birth, expiry date
- **Testing scenarios**: Name matching, date validation, document authenticity

#### Driver's License (40 points)  
- `sample_drivers_license_nsw.jpg` - NSW driver's license
- `sample_drivers_license_vic.jpg` - VIC driver's license
- **Expected fields**: Full name, license number, date of birth, address
- **Testing scenarios**: State validation, address extraction, photo quality

#### Medicare Card (40 points)
- `sample_medicare_card.jpg` - Australian Medicare card
- **Expected fields**: Full name, Medicare number, reference number
- **Testing scenarios**: Medicare number validation, family member extraction

#### Utility Bills (25 points each)
- `sample_electricity_bill.pdf` - Recent electricity bill
- `sample_gas_bill.pdf` - Recent gas bill
- **Expected fields**: Name, address, bill date, account number
- **Testing scenarios**: Address matching, recency validation

### Income Documents

#### Payslips (Salaried Employees)
- `sample_payslip_recent.pdf` - Recent payslip (within 30 days)
- `sample_payslip_old.pdf` - Older payslip (over 90 days)
- `sample_payslip_high_income.pdf` - High income example
- **Expected fields**: Employee name, employer, pay period, gross pay, net pay, pay date
- **Testing scenarios**: Recency validation, income extraction, employer verification

#### Tax Documents (Self-Employed)
- `sample_tax_return_2023.pdf` - Individual tax return for FY2023
- `sample_tax_return_2022.pdf` - Individual tax return for FY2022
- `sample_notice_of_assessment_2023.pdf` - ATO Notice of Assessment 2023
- `sample_notice_of_assessment_2022.pdf` - ATO Notice of Assessment 2022
- **Expected fields**: Taxpayer name, financial year, taxable income, tax payable
- **Testing scenarios**: Multi-year validation, income consistency

#### Business Documents (Self-Employed)
- `sample_abn_registration.pdf` - ABN registration certificate
- `sample_business_tax_return.pdf` - Company tax return
- `sample_profit_loss_statement.pdf` - Profit & loss statement
- `sample_bas_statement.pdf` - Business Activity Statement
- **Expected fields**: Business name, ABN, financial year, revenue, expenses
- **Testing scenarios**: ABN validation, business verification

### Asset Documents

#### Bank Statements
- `sample_bank_statement_comm_bank.pdf` - Commonwealth Bank statement
- `sample_bank_statement_anz.pdf` - ANZ Bank statement
- `sample_bank_statement_westpac.pdf` - Westpac statement
- **Expected fields**: Account holder, account number, statement period, transactions, balance
- **Testing scenarios**: Balance extraction, transaction analysis, account verification

#### Investment Documents
- `sample_term_deposit.pdf` - Term deposit certificate
- `sample_shares_portfolio.pdf` - Share portfolio statement
- **Expected fields**: Account holder, investment amount, interest rate, statement date
- **Testing scenarios**: Asset valuation, ownership verification

### Liability Documents

#### Credit Documents
- `sample_credit_card_statement.pdf` - Credit card statement
- `sample_personal_loan_statement.pdf` - Personal loan statement  
- `sample_car_loan_statement.pdf` - Car loan statement
- **Expected fields**: Account holder, account number, balance, monthly payment
- **Testing scenarios**: Debt calculation, payment history

### Property Documents

#### Purchase Documents
- `sample_contract_of_sale.pdf` - Contract of sale (first page)
- `sample_property_valuation.pdf` - Professional property valuation
- **Expected fields**: Property address, purchase price, settlement date, valuation amount
- **Testing scenarios**: Property verification, price validation

## Document AI Testing

### Sample Document AI Responses

The `docai_responses/` subdirectory contains sample JSON responses from Google Document AI for testing when the actual service is unavailable:

- `payslip_response.json` - Document AI response for payslip processing
- `passport_response.json` - Document AI response for passport processing
- `bank_statement_response.json` - Document AI response for bank statement

These JSON files can be used to simulate Document AI responses during development and testing.

## Testing Scenarios

### Validation Testing
1. **Recency Validation**: Use `sample_payslip_old.pdf` to test payslip recency requirements
2. **Name Matching**: Test name consistency across multiple documents
3. **ABN Validation**: Use `sample_abn_registration.pdf` to test ABN format and checksum validation
4. **100-Point ID**: Combine various ID documents to test point calculation

### Error Scenarios
1. **Low OCR Confidence**: Some documents intentionally have poor image quality
2. **Missing Fields**: Documents with incomplete information
3. **Format Variations**: Different layouts and formats for the same document type

### Legitimacy Testing
1. **Authentic Documents**: Well-formatted, realistic documents
2. **Suspicious Patterns**: Documents with irregularities for testing fraud detection
3. **Consistency Checks**: Documents with internal inconsistencies

## Usage Instructions

### For Developers

1. **Place Test Documents**: Copy sample documents to this directory
2. **Update Metadata**: Each document should have corresponding metadata in `document_metadata.json`
3. **Test OCR Fallback**: Use these documents when Document AI is unavailable
4. **Validate Extraction**: Compare extracted fields against expected values

### For Testing

1. **Upload via Borrower Portal**: Use these documents in the borrower upload interface
2. **Assessor Review**: Review extraction results in the assessor portal
3. **Validation Engine**: Test all validation rules against these samples
4. **Legitimacy Checker**: Verify document authenticity checks

## Document Creation Guidelines

When creating new sample documents:

1. **Use Fake Data**: Never use real personal information
2. **Realistic Format**: Match actual document layouts and fonts
3. **Australian Standards**: Follow Australian document formatting requirements
4. **Varied Quality**: Include both high and low quality images for OCR testing
5. **Edge Cases**: Create documents that test edge cases and error conditions

## Security Note

🔒 **These sample documents should never contain real personal information or be based on actual banking documents. All data should be clearly fictional and for testing purposes only.**

## File Structure

