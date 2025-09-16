import streamlit as st
import uuid
from datetime import datetime, date
from typing import Dict, List, Optional, Any

from services.gcp_storage import GCPStorageService
from services.document_ai import DocumentAIService
from services.ocr_fallback import OCRFallbackService
from services.firestore_db import FirestoreService
from services.vertex_ai_service import VertexAIService
from validation.id_verification import IDVerificationSystem
from data.document_types import DocumentTypeManager

class BorrowerPortal:
    """Borrower portal for document upload and application submission"""
    
    def __init__(self, settings):
        self.settings = settings
        self.storage_service = GCPStorageService(settings.GCS_BUCKET, settings.GCP_PROJECT)
        self.document_ai_service = DocumentAIService(
            project_id=settings.GCP_PROJECT,
            processor_id=settings.DOC_AI_PROCESSOR_ID,
            location=getattr(settings, 'DOC_AI_LOCATION', 'us'),
            processor_project_id=getattr(settings, 'DOC_AI_PROJECT', settings.GCP_PROJECT),
            processors_map=getattr(settings, 'DOC_AI_PROCESSORS', {})
        )
        self.ocr_fallback_service = OCRFallbackService()
        self.firestore_service = FirestoreService(settings.GCP_PROJECT, settings.FIRESTORE_COLLECTION)
        self.vertex_ai_service = VertexAIService(settings.GCP_PROJECT, getattr(settings, 'VERTEX_AI_LOCATION', 'us-central1'))
        self.id_verification = IDVerificationSystem()
        self.document_manager = DocumentTypeManager()
        
        # Initialize session state
        if 'application_id' not in st.session_state:
            st.session_state.application_id = None
        if 'uploaded_documents' not in st.session_state:
            st.session_state.uploaded_documents = []
        if 'applicant_info' not in st.session_state:
            st.session_state.applicant_info = {}
    
    def render(self):
        """Render the borrower portal interface"""
        st.title("📋 Borrower Portal")
        st.markdown("Upload your home loan documents for automated processing and verification")
        
        # Application progress
        progress_col1, progress_col2, progress_col3 = st.columns(3)
        
        with progress_col1:
            if st.session_state.applicant_info:
                st.success("✅ Personal Info")
            else:
                st.info("📝 Personal Info")
        
        with progress_col2:
            if st.session_state.uploaded_documents:
                st.success("✅ Documents")
            else:
                st.info("📄 Documents")
        
        with progress_col3:
            if st.session_state.application_id:
                st.success("✅ Submitted")
            else:
                st.info("🚀 Submit")
        
        # Main content
        tab1, tab2, tab3 = st.tabs(["Personal Information", "Document Upload", "Application Status"])
        
        with tab1:
            self._render_personal_info_form()
        
        with tab2:
            self._render_document_upload()
        
        with tab3:
            self._render_application_status()
    
    def _render_personal_info_form(self):
        """Render personal information form"""
        st.header("👤 Personal Information")
        
        with st.form("personal_info_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                full_name = st.text_input(
                    "Full Name *", 
                    value=st.session_state.applicant_info.get('full_name', ''),
                    help="Enter your full legal name as shown on ID documents"
                )
                
                # Set min date to 100 years ago
                today = date.today()
                min_date = today.replace(year=today.year - 100)

                date_of_birth = st.date_input(
                    "Date of Birth *",
                    value=st.session_state.applicant_info.get('date_of_birth', today.replace(year=today.year - 18)),
                    min_value=min_date,
                    max_value=today,
                    help="Must be 18 years or older"
                )
                
                email = st.text_input(
                    "Email Address *",
                    value=st.session_state.applicant_info.get('email', ''),
                    help="We'll send application updates to this email"
                )
            
            with col2:
                phone = st.text_input(
                    "Phone Number *",
                    value=st.session_state.applicant_info.get('phone', ''),
                    help="Australian mobile or landline number"
                )
                
                employment_type = st.selectbox(
                    "Employment Type *",
                    options=self.settings.EMPLOYMENT_TYPES,
                    index=self.settings.EMPLOYMENT_TYPES.index(st.session_state.applicant_info.get('employment_type', self.settings.EMPLOYMENT_TYPES[0]))
                )
                
                is_joint_application = st.checkbox(
                    "Joint Application",
                    value=st.session_state.applicant_info.get('is_joint_application', False),
                    help="Check if applying with a partner/spouse"
                )
            
            # Joint applicant details
            joint_applicant_name = ""
            joint_applicant_dob = None
            if is_joint_application:
                st.markdown("**Joint Applicant Details**")
                joint_col1, joint_col2 = st.columns(2)
                
                with joint_col1:
                    joint_applicant_name = st.text_input(
                        "Joint Applicant Full Name",
                        value=st.session_state.applicant_info.get('joint_applicant_name', '')
                    )
                
                with joint_col2:
                    joint_applicant_dob = st.date_input(
                        "Joint Applicant Date of Birth",
                        value=st.session_state.applicant_info.get('joint_applicant_dob')
                    )
            
            submitted = st.form_submit_button("Save Personal Information", type="primary")
            
            if submitted:
                if self._validate_personal_info(full_name, date_of_birth, email, phone):
                    st.session_state.applicant_info = {
                        'full_name': full_name,
                        'date_of_birth': date_of_birth,
                        'email': email,
                        'phone': phone,
                        'employment_type': employment_type,
                        'is_joint_application': is_joint_application,
                        'joint_applicant_name': joint_applicant_name if is_joint_application else '',
                        'joint_applicant_dob': joint_applicant_dob if is_joint_application else None
                    }
                    st.success("✅ Personal information saved successfully!")
                    st.rerun()
    
    def _render_document_upload(self):
        """Render enhanced document upload interface with individual classification"""
        st.header("📄 Document Upload & Management")
        
        if not st.session_state.applicant_info:
            st.warning("⚠️ Please complete your personal information first.")
            return
        
        employment_type = st.session_state.applicant_info.get('employment_type', '')
        is_joint = st.session_state.applicant_info.get('is_joint_application', False)
        
        # Document checklist
        st.subheader("📋 Required Documents Checklist")
        required_docs = self.document_manager.get_required_documents(employment_type, is_joint)
        
        for category, docs in required_docs.items():
            with st.expander(f"📁 {category}", expanded=True):
                for doc in docs:
                    required_text = "Required" if doc['required'] else "Optional"
                    status_icon = "✅" if self._is_document_uploaded(doc['type']) else "⭕"
                    st.write(f"{status_icon} **{doc['name']}** ({required_text})")
                    if doc.get('description'):
                        st.caption(doc['description'])
        
        st.markdown("---")
        
        # Enhanced file upload with individual document classification
        st.subheader("📤 Upload Documents")
        
        uploaded_files = st.file_uploader(
            "Choose files to upload",
            type=['pdf', 'jpg', 'jpeg', 'png'],
            accept_multiple_files=True,
            help="Supported formats: PDF, JPG, JPEG, PNG. Maximum 10MB per file."
        )
        
        if uploaded_files:
            st.markdown("**📋 Document Classification**")
            st.caption("Each document will be automatically classified, but you can review and change the classification below:")
            
            # Process each file individually with classification
            for idx, uploaded_file in enumerate(uploaded_files):
                with st.expander(f"📄 {uploaded_file.name}", expanded=True):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.write(f"**File:** {uploaded_file.name}")
                        st.write(f"**Size:** {uploaded_file.size} bytes")
                        st.write(f"**Type:** {uploaded_file.type}")
                    
                    with col2:
                        # Auto-classification button
                        if st.button(f"🤖 Auto-Classify", key=f"auto_classify_{idx}"):
                            with st.spinner("Classifying document..."):
                                # Read file content for classification
                                file_content = uploaded_file.getvalue()
                                # For now, use filename for classification (in real app, would use OCR)
                                classification = self.vertex_ai_service.auto_classify_document(
                                    f"Filename: {uploaded_file.name}", uploaded_file.name
                                )
                                st.session_state[f'classification_{idx}'] = classification
                        
                        # Manual classification dropdown
                        if f'classification_{idx}' not in st.session_state:
                            st.session_state[f'classification_{idx}'] = {"document_type": "Other", "confidence": 0}
                        
                        current_classification = st.session_state[f'classification_{idx}']
                        all_doc_types = self.document_manager.get_all_document_types()
                        
                        selected_type = st.selectbox(
                            "Document Type",
                            options=all_doc_types,
                            index=all_doc_types.index(current_classification.get('document_type', 'Other')) if current_classification.get('document_type') in all_doc_types else 0,
                            key=f"doc_type_{idx}",
                            help=f"Auto-classified as: {current_classification.get('document_type', 'Unknown')} (confidence: {current_classification.get('confidence', 0)}%)"
                        )
                        
                        # Process individual document
                        if st.button(f"📤 Process This Document", key=f"process_{idx}", type="primary"):
                            self._process_single_document(uploaded_file, selected_type)
        
        # Enhanced document management section
        if st.session_state.uploaded_documents:
            st.subheader("📑 Document Management")
            
            # Document overview cards
            doc_summary_cols = st.columns(4)
            total_docs = len(st.session_state.uploaded_documents)
            processed_docs = len([doc for doc in st.session_state.uploaded_documents if doc.get('processing_status') == 'completed'])
            id_docs = len([doc for doc in st.session_state.uploaded_documents if doc.get('document_type') in ['Australian Passport', "Driver's License", 'Medicare Card', 'Birth Certificate']])
            
            with doc_summary_cols[0]:
                st.metric("Total Documents", total_docs)
            with doc_summary_cols[1]:
                st.metric("Processed", processed_docs)
            with doc_summary_cols[2]:
                st.metric("ID Documents", id_docs)
            with doc_summary_cols[3]:
                completeness = self._calculate_document_completeness()
                st.metric("Completeness", f"{completeness:.1f}%")
            
            # Individual document management
            for idx, doc in enumerate(st.session_state.uploaded_documents):
                with st.expander(f"📄 {doc['filename']} - {doc['document_type']}", expanded=False):
                    col1, col2, col3 = st.columns([2, 2, 1])
                    
                    with col1:
                        st.write(f"**Document Type:** {doc['document_type']}")
                        st.write(f"**Size:** {doc.get('size', 'Unknown')} bytes")
                        st.write(f"**Processing Method:** {doc.get('processing_method', 'Unknown')}")
                        st.write(f"**Status:** {doc.get('processing_status', 'Pending')}")
                        
                        # Document type change
                        new_type = st.selectbox(
                            "Change Document Type",
                            options=self.document_manager.get_all_document_types(),
                            index=self.document_manager.get_all_document_types().index(doc['document_type']) if doc['document_type'] in self.document_manager.get_all_document_types() else 0,
                            key=f"change_type_{idx}"
                        )
                        if new_type != doc['document_type']:
                            if st.button(f"Update Type", key=f"update_type_{idx}"):
                                doc['document_type'] = new_type
                                st.rerun()
                    
                    with col2:
                        # Extracted fields display
                        if doc.get('extracted_fields'):
                            st.write("**📋 Extracted Information:**")
                            for field, data in doc['extracted_fields'].items():
                                confidence = data.get('confidence', 0)
                                confidence_color = "🟢" if confidence > 0.8 else "🟡" if confidence > 0.5 else "🔴"
                                st.write(f"• **{field.replace('_', ' ').title()}:** {data.get('value', 'N/A')} {confidence_color}")
                        
                        # AI Summary
                        if doc.get('ai_summary'):
                            with st.expander("🤖 AI Summary", expanded=False):
                                st.write(doc['ai_summary'].get('summary', 'No summary available'))
                        
                        # Validation status
                        if doc.get('validation_status'):
                            validation = doc['validation_status']
                            if validation.get('overall_score', 0) >= 80:
                                st.success(f"✅ Validation Score: {validation.get('overall_score', 0)}/100")
                            elif validation.get('overall_score', 0) >= 60:
                                st.warning(f"⚠️ Validation Score: {validation.get('overall_score', 0)}/100")
                            else:
                                st.error(f"❌ Validation Score: {validation.get('overall_score', 0)}/100")
                    
                    with col3:
                        # Action buttons
                        if st.button(f"🔍 Validate", key=f"validate_{idx}"):
                            self._validate_single_document(idx)
                        
                        if st.button(f"📝 Summarize", key=f"summarize_{idx}"):
                            self._summarize_single_document(idx)
                        
                        if st.button(f"🗑️ Remove", key=f"remove_{idx}"):
                            st.session_state.uploaded_documents.pop(idx)
                            st.rerun()
        
        # ID Verification System
        st.markdown("---")
        id_documents = [doc for doc in st.session_state.uploaded_documents 
                       if doc.get('document_type') in ['Australian Passport', "Driver's License", 'Medicare Card', 'Birth Certificate']]
        
        if id_documents:
            self.id_verification.render_points_calculator(id_documents)
    
    def _render_application_status(self):
        """Render application status and submission"""
        st.header("🚀 Application Status")
        
        if not st.session_state.applicant_info or not st.session_state.uploaded_documents:
            st.warning("⚠️ Please complete personal information and upload documents before submitting.")
            return
        
        # Application summary
        st.subheader("📋 Application Summary")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Personal Information:**")
            st.write(f"• Name: {st.session_state.applicant_info.get('full_name')}")
            st.write(f"• Employment: {st.session_state.applicant_info.get('employment_type')}")
            st.write(f"• Joint Application: {'Yes' if st.session_state.applicant_info.get('is_joint_application') else 'No'}")
        
        with col2:
            st.write("**Documents Uploaded:**")
            doc_counts = {}
            for doc in st.session_state.uploaded_documents:
                doc_type = doc['document_type']
                doc_counts[doc_type] = doc_counts.get(doc_type, 0) + 1
            
            for doc_type, count in doc_counts.items():
                st.write(f"• {doc_type}: {count}")
        
        # ID Verification Status
        id_documents = [doc for doc in st.session_state.uploaded_documents 
                       if doc.get('document_type') in self.id_verification.document_points.keys()]
        
        if id_documents:
            id_result = self.id_verification.calculate_points(id_documents)
            if id_result['meets_requirement']:
                st.success("✅ 100-Point ID Verification: COMPLETE")
            else:
                st.error(f"❌ 100-Point ID Verification: INCOMPLETE ({id_result['total_points']}/100 points)")
        
        # Submit application
        if not st.session_state.application_id:
            if st.button("Submit Application", type="primary", disabled=not self._can_submit_application()):
                self._submit_application()
        else:
            st.success(f"✅ Application submitted successfully!")
            st.info(f"**Application ID:** {st.session_state.application_id}")
            st.write("Your application is now being processed. You will receive email updates on the progress.")
            
            if st.button("Start New Application"):
                self._reset_application()
    
    def _validate_personal_info(self, full_name: str, date_of_birth, email: str, phone: str) -> bool:
        """Validate personal information form"""
        errors = []
        
        if not full_name or len(full_name.strip()) < 2:
            errors.append("Full name is required")
        
        if not date_of_birth:
            errors.append("Date of birth is required")
        elif (datetime.now().date() - date_of_birth).days < 18 * 365:
            errors.append("Must be 18 years or older")
        
        if not email or '@' not in email:
            errors.append("Valid email address is required")
        
        if not phone or len(phone.strip()) < 10:
            errors.append("Valid phone number is required")
        
        if errors:
            for error in errors:
                st.error(f"❌ {error}")
            return False
        
        return True
    
    def _is_document_uploaded(self, doc_type: str) -> bool:
        """Check if a document type has been uploaded"""
        return any(doc['document_type'] == doc_type for doc in st.session_state.uploaded_documents)
    
    def _process_single_document(self, uploaded_file, document_type: str):
        """Process a single document with enhanced features"""
        try:
            with st.spinner(f"Processing {uploaded_file.name}..."):
                # Upload to GCS
                if st.session_state.application_id is None:
                    st.session_state.application_id = str(uuid.uuid4())
                
                blob_name = self.storage_service.upload_file(
                    uploaded_file, 
                    st.session_state.application_id, 
                    document_type
                )
                
                if not blob_name:
                    st.error(f"Failed to upload {uploaded_file.name}")
                    return
                
                # Process with Document AI or fallback OCR
                file_content = uploaded_file.getvalue()
                mime_type = uploaded_file.type
                
                extracted_data = None
                processing_method = "unknown"
                
                if self.document_ai_service.is_available():
                    extracted_data = self.document_ai_service.process_document(file_content, mime_type, document_type=document_type)
                    processing_method = "document_ai"
                
                if not extracted_data and self.ocr_fallback_service.is_available():
                    extracted_data = self.ocr_fallback_service.process_document(file_content, mime_type)
                    processing_method = "tesseract_fallback"
                
                if not extracted_data:
                    st.error(f"Failed to process {uploaded_file.name} - OCR services unavailable")
                    return
                
                # Extract document-specific fields
                extracted_fields = {}
                if processing_method == "document_ai":
                    extracted_fields = self.document_ai_service.extract_document_type_fields(extracted_data, document_type.lower().replace(' ', '_'))
                else:
                    extracted_fields = self.ocr_fallback_service.extract_document_type_fields(extracted_data, document_type.lower().replace(' ', '_'))
                
                # Generate AI summary using Vertex AI
                ai_summary = None
                if self.vertex_ai_service.is_available():
                    ai_summary = self.vertex_ai_service.summarize_document(
                        extracted_data.get('text', ''), document_type
                    )
                
                # Create enhanced document record
                document_record = {
                    'filename': uploaded_file.name,
                    'document_type': document_type,
                    'blob_name': blob_name,
                    'size': uploaded_file.size,
                    'mime_type': mime_type,
                    'processing_method': processing_method,
                    'processing_status': 'completed',
                    'extracted_data': extracted_data,
                    'extracted_fields': extracted_fields,
                    'ai_summary': ai_summary,
                    'validation_status': None,  # Will be populated when validated
                    'uploaded_at': datetime.now().isoformat()
                }
                
                st.session_state.uploaded_documents.append(document_record)
                st.success(f"✅ Successfully processed {uploaded_file.name}")
                st.rerun()
                
        except Exception as e:
            st.error(f"Error processing {uploaded_file.name}: {str(e)}")
    
    def _validate_single_document(self, doc_index: int):
        """Validate a single document using AI"""
        if doc_index >= len(st.session_state.uploaded_documents):
            return
        
        doc = st.session_state.uploaded_documents[doc_index]
        
        with st.spinner(f"Validating {doc['filename']}..."):
            # Use Vertex AI for validation
            if self.vertex_ai_service.is_available():
                validation_result = self.vertex_ai_service.validate_document_quality(doc)
                
                if not validation_result.get('error'):
                    doc['validation_status'] = validation_result
                    st.success(f"✅ Validation completed for {doc['filename']}")
                else:
                    st.error(f"❌ Validation failed: {validation_result.get('error')}")
            else:
                st.warning("⚠️ Vertex AI not available for validation")
    
    def _summarize_single_document(self, doc_index: int):
        """Generate AI summary for a single document"""
        if doc_index >= len(st.session_state.uploaded_documents):
            return
        
        doc = st.session_state.uploaded_documents[doc_index]
        
        with st.spinner(f"Generating summary for {doc['filename']}..."):
            # Use Vertex AI for summarization
            if self.vertex_ai_service.is_available():
                summary_result = self.vertex_ai_service.summarize_document(
                    doc.get('extracted_data', {}).get('text', ''), 
                    doc['document_type']
                )
                
                if not summary_result.get('error'):
                    doc['ai_summary'] = summary_result
                    st.success(f"✅ Summary generated for {doc['filename']}")
                else:
                    st.error(f"❌ Summary generation failed: {summary_result.get('error')}")
            else:
                st.warning("⚠️ Vertex AI not available for summarization")
    
    def _calculate_document_completeness(self) -> float:
        """Calculate document completeness percentage"""
        if not st.session_state.applicant_info:
            return 0.0
        
        employment_type = st.session_state.applicant_info.get('employment_type', '')
        is_joint = st.session_state.applicant_info.get('is_joint_application', False)
        
        # Get required documents
        required_docs = self.document_manager.get_required_documents(employment_type, is_joint)
        
        # Count required vs uploaded
        total_required = 0
        uploaded_required = 0
        
        for category, docs in required_docs.items():
            for doc in docs:
                if doc['required']:
                    total_required += 1
                    if self._is_document_uploaded(doc['type']):
                        uploaded_required += 1
        
        return (uploaded_required / total_required * 100) if total_required > 0 else 100.0
    
    def _can_submit_application(self) -> bool:
        """Check if application can be submitted"""
        if not st.session_state.applicant_info or not st.session_state.uploaded_documents:
            return False
        
        # Check ID verification
        id_documents = [doc for doc in st.session_state.uploaded_documents 
                       if doc.get('document_type') in self.id_verification.document_points.keys()]
        
        if id_documents:
            id_result = self.id_verification.calculate_points(id_documents)
            if not id_result['meets_requirement']:
                return False
        
        return True
    
    def _submit_application(self):
        """Submit application to Firestore"""
        try:
            if not st.session_state.application_id:
                st.session_state.application_id = str(uuid.uuid4())
            
            application_data = {
                'applicant_info': st.session_state.applicant_info,
                'documents': st.session_state.uploaded_documents,
                'id_verification': self.id_verification.calculate_points([
                    doc for doc in st.session_state.uploaded_documents 
                    if doc.get('document_type') in self.id_verification.document_points.keys()
                ]),
                'status': 'Pending Review',
                'submission_date': datetime.now().isoformat(),
                'last_updated': datetime.now().isoformat()
            }
            
            if self.firestore_service.is_available():
                # Update existing or create new application
                success = self.firestore_service.update_application(st.session_state.application_id, application_data)
                if not success:
                    # Create new application
                    app_id = self.firestore_service.create_application(application_data)
                    if app_id:
                        st.session_state.application_id = app_id
                
                # Add audit log
                self.firestore_service.add_audit_log(
                    st.session_state.application_id,
                    'application_submitted',
                    'borrower',
                    {'applicant_name': st.session_state.applicant_info.get('full_name')}
                )
            
            st.success("✅ Application submitted successfully!")
            st.balloons()
            
        except Exception as e:
            st.error(f"Failed to submit application: {str(e)}")
    
    def _reset_application(self):
        """Reset application state for new application"""
        st.session_state.application_id = None
        st.session_state.uploaded_documents = []
        st.session_state.applicant_info = {}
        st.rerun()
