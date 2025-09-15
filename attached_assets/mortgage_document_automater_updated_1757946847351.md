You are building a production-grade Mortgage Document Automation web application using Python + Streamlit. The environment is a GCP sandbox and the developer has Application Default Credentials (ADC) available. Use GCP services where appropriate: Document AI, Cloud Storage, Firestore (or Cloud SQL), Cloud Run/Cloud Functions. If a GCP service is unavailable during development, provide a clear fallback path (Tesseract on Compute Engine or local Tesseract). Keep the app simple and focused on core features; do not over-engineer.

High level goal: let borrowers upload required home-loan documents (branching flows for Salaried vs Self-Employed), automatically extract key fields, run business validation checks (recency, ABN for business, matching names), and present a clear assessor dashboard that shows document status and suggested next steps.

## Requirements / Acceptance Criteria
1. Streamlit front end with two user flows:
- Borrower portal: file uploader, applicant info form (name, DOB, contact, single/joint toggle), employment type dropdown (Salaried / Self-Employed / Other), upload checklist tailored to choice.
- Assessor portal: list of applications, per-application summary, document viewer (original PDF/image), extracted fields, validation flags, ability to mark Accept / Request More Info / Override, and audit log of actions.
2. GCP integration:
- Uploads stored in Cloud Storage bucket.
- Use Document AI processor(s) to extract text & fields from uploaded docs. Show example code calling Document AI Python client.
- Store extracted data and document metadata in Firestore (or Cloud SQL as an option).
- Use Cloud Functions or a background queue (simple async task) to process uploaded files automatically.
- Use IAM best practice: assume ADC present; use service account bound to GCP project.
3. Document types supported (initial set — use sample files to develop):
- Common / ID: Passport, Driver’s Licence, Medicare, certified ID form.
- Salaried: Latest 2 payslips, most recent ATO Notice of Assessment (or PAYG summary), last 3 months bank statements.
- Self-employed: Last 2 years personal tax returns (ATO Notice of Assessment), business tax returns, profit & loss statements or accountant-prepared financials, ABN registration evidence, BAS if applicable.
- Property / Loan purpose: Contract of Sale (front page), evidence of deposit (bank statements), council rates if owning property, loan statements for refinance, rental lease/agent letter (investment).
4. Core validations (automated):
- Required docs present depending on employment type.
- Payslip recency: at least one payslip within last 3 months (configurable threshold).
- Name matching across key docs (fuzzy match threshold; highlight mismatches).
- ABN validity for self-employed (call to ABN Lookup API optional — if unavailable, parse ABN & flag for manual check).
- ATO Notice of Assessment years present (for self-employed must include last 2 financial years).
- OCR field confidence threshold: mark low confidence fields for manual review.
5. Fallbacks:
- If Document AI cannot be used, implement a fallback OCR route using pytesseract on a Compute Engine VM or locally. Provide configurable switch in config.
- If Firestore not allowed, use SQLite or a JSON file during dev.
6. Security & privacy:
- Uploads and API calls use HTTPS.
- Files at rest in GCS should be flagged for encryption (GCP default encryption acceptable), and Firestore rules or IAM must enforce assessor vs borrower access.
- Use environment variables for sensitive settings (GCP_PROJECT, DOC_AI_PROCESSOR_ID, GCS_BUCKET).
- Keep audit logs of actions (Firestore collection audit_logs).
7. Tests & sample data:
- Include a small set of sample PDFs/images (fake but realistic payslips, passport image, bank statement pdf) the builder can use to test Document AI & fallback.
- Provide a small test harness or notebook that simulates Document AI JSON output to speed development if Document AI quotas limited.

## Developer Tasks (stepwise)
1. Scaffold project with the structure below.
2. Implement Streamlit UI:
- Landing page with role switch (Borrower / Assessor).
- Borrower form: personal info, dropdown for employment type, conditional upload checklist, upload button.
- After upload: show parsed/extracted preview and doc status.
- Assessor dashboard: listing, filters (Pending / Needs Info / Approved), click into application.
3. Implement backend:
- File upload code that writes to a GCS bucket (use google-cloud-storage).
- A publisher that triggers a Cloud Function (or local async task) on upload (Cloud Function example: trigger on finalize GCS event).
- Cloud Function logic: fetch file from GCS → call Document AI (or fallback Tesseract) → parse output → write parsed fields + metadata + confidence to Firestore → set application.{status} and produce validation flags.
4. Implement Document AI integration:
- Use google-cloud-documentai client to call process_document or batch_process.
- Provide example parsing code for form/key-value extraction and sample mapping into Firestore fields (e.g., applicant.name, doc.payslip.date, doc.payslip.net_income).
- Add confidence threshold logic.
5. Implement Validation Engine (validate.py):
- Functions: check_required_docs(application), check_payslip_recency(document), match_names(list_of_docs), check_ABN(doc), check_tax_returns(documents).
- Return structured flags like {flag_code, severity, message, doc_id} stored with app.
6. Fraud or fraud similar check logic:
- Implement documents validity like AI recommendations on docs kind of thing providing info about any irregular things or legitimacy of certain things
- Don't name it as fraud just kind of small security or legitimacy check as it is since fraud detection is more higher thing 
6. UI actions:
- Assessor can add comments, request documents (triggers email template or in-app notification), override a flag.
- Changes logged into audit_logs.
7. Logging & error handling:
- Capture all errors and store them in Firestore/log file for troubleshooting.
8. Deployment:
- Provide Dockerfile for the Streamlit app and example cloudbuild.yaml for Cloud Run deployment (optional).
- Show how to run locally with ADC enabled.

## Configure .env environent variables 
- make the env file which I can put my credentials and start using that


## Business Rules / Validation Details (implement these)
- Required docs per employment type
	- Salaried: ID, 2 recent payslips, latest ATO Notice (or PAYG summary), 3 months bank statements.
	- Self-employed: ID, last 2 years personal tax returns (ATO Notices), business tax returns, P&L, ABN evidence.
	- Joint applications: require each applicant to upload required docs with individual verification.
- Payslip recency: check payslip_date >= today - PAYSLIP_RECENCY_MONTHS.
- Name matching: compare applicant name vs ID vs payslip vs bank statements with fuzzy ratio ≥ 85%.
- ABN syntax: validate ABN length (11 digits) and optionally call ABN Lookup API if available.
- Confidence control: if OCR field confidence < OCR_CONFIDENCE_THRESHOLD, add requires_manual_review flag.


## Test & Development Tips
- Provide 3–5 sample docs for each category (fake but realistic). When Document AI isn’t accessible, emulate a Document AI JSON response in tests/sample_docs/docai_sample.json and build parser tests against it.
- Start by implementing the upload → GCS → local parser (pytesseract) pipeline so UI and DB flows are testable without Document AI.
- Add unit tests for validate.py rules.

## Deliverables from the app builder
1. A runnable project repository with app.py (Streamlit), modules, requirements.txt, and sample data.
2. Example configuration and README describing how to:
	- set ADC and environment variables,
	- create a GCS bucket,
	- create a Document AI processor (high-level steps),
	- run locally, run fallback OCR, and deploy to Cloud Run.
3. A minimal CI/deploy recipe (Dockerfile + instructions) to deploy Streamlit to Cloud Run (optional but preferred).

## Additional notes (keep simple)
- Focus on correctness of extraction and validation first. UI polish can come later.
- Keep all code Python-only so it matches the environment & Streamlit requirements.
- Respect data privacy: never log full PII to console; use Firestore access rules and GCP IAM.
- Provide short documentation in README on how to swap Document AI with Tesseract fallback.