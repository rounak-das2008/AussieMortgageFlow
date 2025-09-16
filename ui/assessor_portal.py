import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import json

from services.gcp_storage import GCPStorageService
from services.firestore_db import FirestoreService
from validation.document_validator import DocumentValidator
from validation.legitimacy_checker import DocumentLegitimacyChecker
from validation.id_verification import IDVerificationSystem
from utils.helpers import format_datetime, format_currency, get_status_color

class AssessorPortal:
    """Assessor portal for reviewing and processing mortgage applications"""
    
    def __init__(self, settings):
        self.settings = settings
        self.storage_service = GCPStorageService(settings.GCS_BUCKET, settings.GCP_PROJECT)
        self.firestore_service = FirestoreService(settings.GCP_PROJECT, settings.FIRESTORE_COLLECTION)
        self.document_validator = DocumentValidator(settings)
        self.legitimacy_checker = DocumentLegitimacyChecker()
        self.id_verification = IDVerificationSystem()
        
        # Initialize session state
        if 'selected_application' not in st.session_state:
            st.session_state.selected_application = None
        if 'assessment_notes' not in st.session_state:
            st.session_state.assessment_notes = {}
    
    def render(self):
        """Render the assessor portal interface"""
        st.title("🏛️ Assessor Portal")
        st.markdown("Review and process mortgage loan applications")
        
        # Sidebar filters
        self._render_sidebar_filters()
        
        # Main content
        if st.session_state.selected_application:
            self._render_application_review()
        else:
            self._render_applications_list()
    
    def _render_sidebar_filters(self):
        """Render sidebar with filters and navigation"""
        st.sidebar.title("🔍 Filters & Navigation")
        
        # Quick stats
        st.sidebar.subheader("📊 Quick Stats")
        
        try:
            if self.firestore_service.is_available():
                all_apps = self.firestore_service.list_applications(limit=1000)
            else:
                all_apps = self._get_demo_applications()
            
            total_apps = len(all_apps)
            pending_apps = len([app for app in all_apps if app.get('status') == 'Pending Review'])
            approved_apps = len([app for app in all_apps if app.get('status') == 'Approved'])
            
            col1, col2 = st.sidebar.columns(2)
            with col1:
                st.metric("Total", total_apps)
                st.metric("Approved", approved_apps)
            with col2:
                st.metric("Pending", pending_apps)
                st.metric("Rate", f"{(approved_apps/total_apps*100):.1f}%" if total_apps > 0 else "0%")
                
        except Exception as e:
            st.sidebar.error(f"Error loading stats: {str(e)}")
            col1, col2 = st.sidebar.columns(2)
            with col1:
                st.metric("Total", "N/A")
                st.metric("Approved", "N/A")
            with col2:
                st.metric("Pending", "N/A")
                st.metric("Rate", "N/A")
        
        st.sidebar.markdown("---")
        
        # Status filter
        status_filter = st.sidebar.selectbox(
            "Filter by Status",
            ["All Applications"] + self.settings.APPLICATION_STATES
        )
        
        # Date range filter
        st.sidebar.subheader("📅 Date Range")
        date_from = st.sidebar.date_input(
            "From Date",
            value=datetime.now().date() - timedelta(days=30)
        )
        date_to = st.sidebar.date_input(
            "To Date",
            value=datetime.now().date()
        )
        
        # Employment type filter
        employment_filter = st.sidebar.selectbox(
            "Employment Type",
            ["All Types"] + self.settings.EMPLOYMENT_TYPES
        )
        
        # Store filters in session state
        st.session_state.status_filter = None if status_filter == "All Applications" else status_filter
        st.session_state.employment_filter = None if employment_filter == "All Types" else employment_filter
        st.session_state.date_from = date_from
        st.session_state.date_to = date_to
        
        # Navigation
        st.sidebar.markdown("---")
        if st.sidebar.button("🏠 Back to Applications List"):
            st.session_state.selected_application = None
            st.rerun()
        
        if st.sidebar.button("🔄 Refresh Data"):
            st.rerun()
    
    def _render_applications_list(self):
        """Render list of applications for review"""
        st.header("📋 Applications for Review")
        
        if not self.firestore_service.is_available():
            st.error("❌ Firestore service not available. Please check your configuration.")
            return
        
        # Load applications with error handling
        status_filter = st.session_state.get('status_filter')
        
        try:
            applications = self.firestore_service.list_applications(
                status_filter=status_filter,
                limit=100
            )
        except Exception as e:
            st.error(f"Failed to load applications: {str(e)}")
            st.info("This might be due to Firestore permissions or connection issues.")
            
            # Show demo data if Firestore is not available
            if not self.firestore_service.is_available():
                st.warning("⚠️ Firestore not available. Showing demo data.")
                applications = self._get_demo_applications()
            else:
                applications = []
        
        if not applications:
            if self.firestore_service.is_available():
                st.info("No applications found matching your criteria.")
            else:
                st.info("No demo applications available.")
            return
        
        # Filter by date and employment type
        filtered_apps = self._filter_applications(applications)
        
        if not filtered_apps:
            st.info("No applications found matching your filters.")
            return
        
        # Display applications table
        self._render_applications_table(filtered_apps)
        
        # Bulk actions
        st.markdown("---")
        self._render_bulk_actions(filtered_apps)
    
    def _filter_applications(self, applications: List[Dict]) -> List[Dict]:
        """Filter applications based on sidebar criteria"""
        filtered = applications
        
        # Date filter
        date_from = st.session_state.get('date_from')
        date_to = st.session_state.get('date_to')
        employment_filter = st.session_state.get('employment_filter')
        
        if date_from or date_to:
            filtered = []
            for app in applications:
                created_at = app.get('created_at')
                if created_at:
                    if hasattr(created_at, 'date'):
                        app_date = created_at.date()
                    else:
                        # Handle string dates
                        try:
                            app_date = datetime.fromisoformat(str(created_at)).date()
                        except:
                            continue
                    
                    if date_from and app_date < date_from:
                        continue
                    if date_to and app_date > date_to:
                        continue
                
                filtered.append(app)
        
        # Employment type filter
        if employment_filter:
            filtered = [
                app for app in filtered
                if app.get('applicant_info', {}).get('employment_type') == employment_filter
            ]
        
        return filtered
    
    def _render_applications_table(self, applications: List[Dict]):
        """Render applications in a table format"""
        # Prepare data for table
        table_data = []
        for app in applications:
            applicant_info = app.get('applicant_info', {})
            documents = app.get('documents', [])
            id_verification = app.get('id_verification', {})
            
            table_data.append({
                'ID': app.get('id', 'Unknown')[:8] + '...',
                'Applicant': applicant_info.get('full_name', 'Unknown'),
                'Employment': applicant_info.get('employment_type', 'Unknown'),
                'Status': app.get('status', 'Unknown'),
                'Documents': len(documents),
                'ID Points': f"{id_verification.get('total_points', 0)}/100",
                'Joint App': '✅' if applicant_info.get('is_joint_application') else '❌',
                'Submitted': format_datetime(app.get('created_at')),
                'Last Updated': format_datetime(app.get('updated_at'))
            })
        
        if table_data:
            df = pd.DataFrame(table_data)
            
            # Display with clickable rows
            event = st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                on_select="rerun",
                selection_mode="single-row"
            )
            
            # Handle row selection
            if event.selection and event.selection.rows:
                selected_idx = event.selection.rows[0]
                selected_app = applications[selected_idx]
                st.session_state.selected_application = selected_app
                st.rerun()
        
        # Alternative selection method
        st.markdown("**Quick Actions:**")
        cols = st.columns(4)
        for idx, app in enumerate(applications[:4]):  # Show first 4 for quick access
            with cols[idx % 4]:
                applicant_name = app.get('applicant_info', {}).get('full_name', 'Unknown')
                status = app.get('status', 'Unknown')
                if st.button(f"Review {applicant_name[:15]}...", key=f"quick_{idx}"):
                    st.session_state.selected_application = app
                    st.rerun()
    
    def _render_bulk_actions(self, applications: List[Dict]):
        """Render bulk actions for multiple applications"""
        st.subheader("🔄 Bulk Actions")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📊 Generate Summary Report"):
                self._generate_summary_report(applications)
        
        with col2:
            new_status = st.selectbox(
                "Bulk Status Change",
                ["Select Status"] + self.settings.APPLICATION_STATES
            )
            if new_status != "Select Status":
                if st.button("Apply to Pending"):
                    self._bulk_status_change(applications, new_status)
        
        with col3:
            if st.button("📤 Export Applications"):
                self._export_applications(applications)
    
    def _render_application_review(self):
        """Render detailed application review interface"""
        app = st.session_state.selected_application
        if not app:
            return
        
        applicant_info = app.get('applicant_info', {})
        documents = app.get('documents', [])
        
        # Header
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            st.header(f"📋 {applicant_info.get('full_name', 'Unknown Applicant')}")
            st.caption(f"Application ID: {app.get('id', 'Unknown')}")
        
        with col2:
            current_status = app.get('status', 'Unknown')
            status_color = get_status_color(current_status)
            st.markdown(f"**Status:** {status_color} {current_status}")
        
        with col3:
            submitted_date = format_datetime(app.get('created_at'))
            st.write(f"**Submitted:** {submitted_date}")
        
        # Tabs for different review sections
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Overview", 
            "📄 Documents", 
            "✅ Validation", 
            "🔍 Legitimacy", 
            "⚖️ Assessment"
        ])
        
        with tab1:
            self._render_overview_tab(app)
        
        with tab2:
            self._render_documents_tab(app)
        
        with tab3:
            self._render_validation_tab(app)
        
        with tab4:
            self._render_legitimacy_tab(app)
        
        with tab5:
            self._render_assessment_tab(app)
    
    def _render_overview_tab(self, app: Dict):
        """Render overview tab with applicant information and summary"""
        applicant_info = app.get('applicant_info', {})
        documents = app.get('documents', [])
        id_verification = app.get('id_verification', {})
        
        # Personal Information
        st.subheader("👤 Personal Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write(f"**Full Name:** {applicant_info.get('full_name', 'N/A')}")
            st.write(f"**Date of Birth:** {applicant_info.get('date_of_birth', 'N/A')}")
            st.write(f"**Email:** {applicant_info.get('email', 'N/A')}")
            st.write(f"**Phone:** {applicant_info.get('phone', 'N/A')}")
        
        with col2:
            st.write(f"**Employment Type:** {applicant_info.get('employment_type', 'N/A')}")
            is_joint = applicant_info.get('is_joint_application', False)
            st.write(f"**Joint Application:** {'Yes' if is_joint else 'No'}")
            
            if is_joint:
                st.write(f"**Joint Applicant:** {applicant_info.get('joint_applicant_name', 'N/A')}")
                st.write(f"**Joint DOB:** {applicant_info.get('joint_applicant_dob', 'N/A')}")
        
        st.markdown("---")
        
        # Document Summary
        st.subheader("📄 Document Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Documents", len(documents))
        
        with col2:
            id_points = id_verification.get('total_points', 0)
            st.metric("ID Points", f"{id_points}/100", delta="✅" if id_points >= 100 else "❌")
        
        with col3:
            doc_types = set(doc.get('document_type') for doc in documents)
            st.metric("Document Types", len(doc_types))
        
        with col4:
            processing_success = sum(1 for doc in documents if doc.get('processing_status') == 'completed')
            st.metric("Processed", f"{processing_success}/{len(documents)}")
        
        # Document breakdown
        if documents:
            st.markdown("**Document Types:**")
            doc_counts = {}
            for doc in documents:
                doc_type = doc.get('document_type', 'Unknown')
                doc_counts[doc_type] = doc_counts.get(doc_type, 0) + 1
            
            for doc_type, count in doc_counts.items():
                st.write(f"• {doc_type}: {count}")
        
        st.markdown("---")
        
        # Timeline
        st.subheader("⏰ Application Timeline")
        
        timeline_events = [
            {
                'date': app.get('created_at'),
                'event': 'Application Submitted',
                'details': f"By {applicant_info.get('full_name', 'Unknown')}"
            }
        ]
        
        # Add document upload events
        for doc in documents:
            timeline_events.append({
                'date': doc.get('uploaded_at'),
                'event': 'Document Uploaded',
                'details': f"{doc.get('document_type', 'Unknown')} - {doc.get('filename', 'Unknown')}"
            })
        
        # Sort by date
        timeline_events.sort(key=lambda x: x['date'] or '', reverse=True)
        
        for event in timeline_events[:10]:  # Show last 10 events
            event_date = format_datetime(event['date'])
            st.write(f"**{event_date}** - {event['event']}")
            st.caption(event['details'])
    
    def _render_documents_tab(self, app: Dict):
        """Render documents tab with document viewer and details"""
        documents = app.get('documents', [])
        
        if not documents:
            st.info("No documents uploaded for this application.")
            return
        
        st.subheader("📄 Document Viewer")
        
        # Document selector
        doc_names = [f"{doc.get('document_type', 'Unknown')} - {doc.get('filename', 'Unknown')}" 
                    for doc in documents]
        
        selected_doc_idx = st.selectbox(
            "Select Document to Review",
            range(len(documents)),
            format_func=lambda x: doc_names[x]
        )
        
        selected_doc = documents[selected_doc_idx]
        
        # Document details
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write(f"**Filename:** {selected_doc.get('filename', 'Unknown')}")
            st.write(f"**Type:** {selected_doc.get('document_type', 'Unknown')}")
            st.write(f"**Size:** {selected_doc.get('size', 'Unknown')} bytes")
            st.write(f"**Processing:** {selected_doc.get('processing_method', 'Unknown')}")
            st.write(f"**Status:** {selected_doc.get('processing_status', 'Unknown')}")
        
        with col2:
            # Document actions
            blob_name = selected_doc.get('blob_name')
            if blob_name and self.storage_service:
                if st.button("📥 Download Document"):
                    file_content = self.storage_service.download_file(blob_name)
                    if file_content:
                        st.download_button(
                            label="💾 Save File",
                            data=file_content,
                            file_name=selected_doc.get('filename', 'document'),
                            mime=selected_doc.get('mime_type', 'application/octet-stream')
                        )
        
        st.markdown("---")
        
        # Extracted fields
        extracted_fields = selected_doc.get('extracted_fields', {})
        if extracted_fields:
            st.subheader("🔍 Extracted Fields")
            
            for field_name, field_data in extracted_fields.items():
                value = field_data.get('value', 'N/A')
                confidence = field_data.get('confidence', 0)
                
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    st.write(f"**{field_name.replace('_', ' ').title()}:**")
                
                with col2:
                    st.write(value)
                
                with col3:
                    confidence_color = "🟢" if confidence > 0.8 else "🟡" if confidence > 0.5 else "🔴"
                    st.write(f"{confidence_color} {confidence:.2f}")
        
        # OCR extracted text
        extracted_data = selected_doc.get('extracted_data', {})
        if extracted_data.get('text'):
            st.subheader("📝 Extracted Text")
            with st.expander("View Full Text", expanded=False):
                st.text_area(
                    "OCR Text",
                    value=extracted_data['text'][:2000] + "..." if len(extracted_data['text']) > 2000 else extracted_data['text'],
                    height=200,
                    disabled=True
                )
    
    def _render_validation_tab(self, app: Dict):
        """Render validation tab with validation results"""
        st.subheader("✅ Validation Results")
        
        # Run validation if not already done
        validation_results = app.get('validation_results')
        if not validation_results:
            if st.button("🔄 Run Validation"):
                with st.spinner("Running validation checks..."):
                    validation_results = self.document_validator.validate_application(app)
                    
                    # Save validation results
                    if self.firestore_service.is_available():
                        self.firestore_service.add_validation_result(
                            app.get('id'), validation_results
                        )
                    
                    # Update session state
                    st.session_state.selected_application['validation_results'] = [validation_results]
                    st.rerun()
        else:
            # Use the latest validation result
            if isinstance(validation_results, list):
                validation_results = validation_results[-1]
        
        if not validation_results:
            st.info("Click 'Run Validation' to perform validation checks.")
            return
        
        # Overall status
        overall_status = validation_results.get('overall_status', 'unknown')
        confidence_score = validation_results.get('confidence_score', 0.0)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            status_colors = {
                'approved': '🟢',
                'approved_with_conditions': '🟡',
                'requires_review': '🟠',
                'requires_attention': '🔴',
                'rejected': '⛔'
            }
            status_icon = status_colors.get(overall_status, '❓')
            st.metric("Overall Status", f"{status_icon} {overall_status.replace('_', ' ').title()}")
        
        with col2:
            st.metric("Confidence Score", f"{confidence_score:.2f}")
        
        with col3:
            requires_review = validation_results.get('requires_manual_review', False)
            st.metric("Manual Review", "Required" if requires_review else "Not Required")
        
        # Passed checks
        passed_checks = validation_results.get('passed_checks', [])
        if passed_checks:
            st.subheader("✅ Passed Checks")
            for check in passed_checks:
                st.success(f"**{check.get('rule', 'Unknown')}**: {check.get('message', 'Passed')}")
        
        # Failed checks
        failed_checks = validation_results.get('failed_checks', [])
        flags = validation_results.get('flags', [])
        
        if failed_checks or flags:
            st.subheader("❌ Failed Checks")
            
            all_failures = failed_checks + [
                {'rule': flag.get('rule', 'Unknown'), 'message': flag.get('message', 'Failed')}
                for flag in flags
            ]
            
            for failure in all_failures:
                st.error(f"**{failure.get('rule', 'Unknown')}**: {failure.get('message', 'Failed')}")
        
        # Warnings
        warnings = validation_results.get('warnings', [])
        if warnings:
            st.subheader("⚠️ Warnings")
            for warning in warnings:
                st.warning(f"**{warning.get('rule', 'Unknown')}**: {warning.get('message', 'Warning')}")
        
        # ID Verification Details
        id_verification = app.get('id_verification', {})
        if id_verification:
            st.subheader("🆔 ID Verification Details")
            self.id_verification.render_points_calculator([
                doc for doc in app.get('documents', [])
                if doc.get('document_type') in self.id_verification.document_points.keys()
            ])
    
    def _render_legitimacy_tab(self, app: Dict):
        """Render legitimacy tab with document authenticity checks"""
        st.subheader("🔍 Document Legitimacy Assessment")
        
        documents = app.get('documents', [])
        if not documents:
            st.info("No documents to assess.")
            return
        
        # Document selector for legitimacy check
        doc_names = [f"{doc.get('document_type', 'Unknown')} - {doc.get('filename', 'Unknown')}" 
                    for doc in documents]
        
        selected_doc_idx = st.selectbox(
            "Select Document for Legitimacy Check",
            range(len(documents)),
            format_func=lambda x: doc_names[x],
            key="legitimacy_doc_selector"
        )
        
        selected_doc = documents[selected_doc_idx]
        
        # Run legitimacy check
        if st.button("🔍 Run Legitimacy Check"):
            with st.spinner("Analyzing document legitimacy..."):
                legitimacy_result = self.legitimacy_checker.check_document_legitimacy(selected_doc)
                
                # Store result in session state
                if 'legitimacy_results' not in st.session_state:
                    st.session_state.legitimacy_results = {}
                
                doc_key = f"{selected_doc.get('filename', 'unknown')}_{selected_doc_idx}"
                st.session_state.legitimacy_results[doc_key] = legitimacy_result
        
        # Display legitimacy results
        if hasattr(st.session_state, 'legitimacy_results'):
            doc_key = f"{selected_doc.get('filename', 'unknown')}_{selected_doc_idx}"
            if doc_key in st.session_state.legitimacy_results:
                legitimacy_result = st.session_state.legitimacy_results[doc_key]
                self.legitimacy_checker.render_legitimacy_report(legitimacy_result)
    
    def _render_assessment_tab(self, app: Dict):
        """Render assessment tab with decision making tools"""
        st.subheader("⚖️ Assessor Decision")
        
        app_id = app.get('id', 'unknown')
        current_status = app.get('status', 'Pending Review')
        
        # Assessment form
        with st.form("assessment_form"):
            # Status change
            new_status = st.selectbox(
                "Application Status",
                self.settings.APPLICATION_STATES,
                index=self.settings.APPLICATION_STATES.index(current_status) if current_status in self.settings.APPLICATION_STATES else 0
            )
            
            # Assessment notes
            assessment_notes = st.text_area(
                "Assessment Notes",
                value=st.session_state.assessment_notes.get(app_id, ''),
                height=150,
                help="Provide detailed notes about your assessment decision"
            )
            
            # Risk rating
            risk_rating = st.select_slider(
                "Risk Rating",
                options=["Low", "Medium", "High", "Very High"],
                value="Medium"
            )
            
            # Required actions
            st.markdown("**Required Actions (if applicable):**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                request_additional_docs = st.checkbox("Request Additional Documents")
                require_income_verification = st.checkbox("Require Income Verification")
                require_identity_verification = st.checkbox("Require Identity Verification")
            
            with col2:
                schedule_phone_interview = st.checkbox("Schedule Phone Interview")
                escalate_to_manager = st.checkbox("Escalate to Manager")
                require_guarantor = st.checkbox("Require Guarantor")
            
            # Approval conditions (if approving)
            if new_status in ["Approved", "Approved with Conditions"]:
                st.markdown("**Approval Conditions:**")
                
                loan_amount_limit = st.number_input(
                    "Maximum Loan Amount ($)",
                    min_value=0,
                    value=500000,
                    step=10000
                )
                
                lvr_limit = st.number_input(
                    "Maximum LVR (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=80.0,
                    step=5.0
                )
                
                special_conditions = st.text_area(
                    "Special Conditions",
                    placeholder="Enter any special conditions for approval..."
                )
            
            # Submit assessment
            submitted = st.form_submit_button("💾 Save Assessment", type="primary")
            
            if submitted:
                # Prepare assessment data
                assessment_data = {
                    'status': new_status,
                    'assessment_notes': assessment_notes,
                    'risk_rating': risk_rating,
                    'required_actions': {
                        'request_additional_docs': request_additional_docs,
                        'require_income_verification': require_income_verification,
                        'require_identity_verification': require_identity_verification,
                        'schedule_phone_interview': schedule_phone_interview,
                        'escalate_to_manager': escalate_to_manager,
                        'require_guarantor': require_guarantor
                    },
                    'assessed_by': 'assessor',  # In real app, this would be the logged-in user
                    'assessed_at': datetime.now().isoformat()
                }
                
                # Add approval conditions if applicable
                if new_status in ["Approved", "Approved with Conditions"]:
                    assessment_data['approval_conditions'] = {
                        'loan_amount_limit': loan_amount_limit,
                        'lvr_limit': lvr_limit,
                        'special_conditions': special_conditions
                    }
                
                # Save to Firestore
                if self.firestore_service.is_available():
                    success = self.firestore_service.update_application(app_id, assessment_data)
                    
                    if success:
                        # Add audit log
                        self.firestore_service.add_audit_log(
                            app_id,
                            'assessment_completed',
                            'assessor',
                            {
                                'previous_status': current_status,
                                'new_status': new_status,
                                'risk_rating': risk_rating
                            }
                        )
                        
                        # Update session state
                        st.session_state.selected_application['status'] = new_status
                        st.session_state.assessment_notes[app_id] = assessment_notes
                        
                        st.success(f"✅ Assessment saved successfully! Status updated to: {new_status}")
                        
                        # Show next steps
                        self._show_next_steps(assessment_data)
                    else:
                        st.error("❌ Failed to save assessment. Please try again.")
                else:
                    st.warning("⚠️ Firestore not available. Assessment not saved.")
        
        # Audit log
        st.markdown("---")
        st.subheader("📋 Audit Log")
        
        if self.firestore_service.is_available():
            audit_logs = self.firestore_service.get_audit_logs(app_id)
            
            if audit_logs:
                for log in audit_logs[:10]:  # Show last 10 logs
                    timestamp = format_datetime(log.get('timestamp'))
                    action = log.get('action', 'Unknown')
                    user_type = log.get('user_type', 'Unknown')
                    details = log.get('details', {})
                    
                    st.write(f"**{timestamp}** - {action} (by {user_type})")
                    if details:
                        st.caption(f"Details: {json.dumps(details, indent=2)}")
            else:
                st.info("No audit logs found for this application.")
        else:
            st.warning("Firestore not available - cannot display audit logs.")
    
    def _show_next_steps(self, assessment_data: Dict):
        """Show next steps based on assessment decision"""
        status = assessment_data.get('status')
        required_actions = assessment_data.get('required_actions', {})
        
        st.subheader("🚀 Next Steps")
        
        if status == "Approved":
            st.success("✅ Application approved! Next steps:")
            st.write("• Send approval notification to applicant")
            st.write("• Prepare loan documentation")
            st.write("• Schedule settlement")
        
        elif status == "Approved with Conditions":
            st.warning("⚠️ Conditional approval granted. Next steps:")
            st.write("• Send conditional approval letter")
            st.write("• Communicate conditions to applicant")
            st.write("• Monitor condition fulfillment")
        
        elif status == "Requires More Information":
            st.info("📋 Additional information required. Next steps:")
            if required_actions.get('request_additional_docs'):
                st.write("• Send document request to applicant")
            if required_actions.get('schedule_phone_interview'):
                st.write("• Schedule phone interview")
            st.write("• Set follow-up reminders")
        
        elif status == "Rejected":
            st.error("❌ Application rejected. Next steps:")
            st.write("• Send rejection notification")
            st.write("• Provide feedback if requested")
            st.write("• Archive application")
        
        else:
            st.info("📋 Application status updated. Monitor for further action.")
    
    def _generate_summary_report(self, applications: List[Dict]):
        """Generate summary report for applications"""
        st.subheader("📊 Applications Summary Report")
        
        if not applications:
            st.info("No applications to report on.")
            return
        
        # Calculate metrics
        total_apps = len(applications)
        status_counts = {}
        employment_counts = {}
        joint_app_count = 0
        
        for app in applications:
            status = app.get('status', 'Unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
            
            employment = app.get('applicant_info', {}).get('employment_type', 'Unknown')
            employment_counts[employment] = employment_counts.get(employment, 0) + 1
            
            if app.get('applicant_info', {}).get('is_joint_application', False):
                joint_app_count += 1
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Applications", total_apps)
        
        with col2:
            approved_count = status_counts.get('Approved', 0)
            approval_rate = (approved_count / total_apps * 100) if total_apps > 0 else 0
            st.metric("Approval Rate", f"{approval_rate:.1f}%")
        
        with col3:
            st.metric("Joint Applications", joint_app_count)
        
        with col4:
            pending_count = status_counts.get('Pending Review', 0)
            st.metric("Pending Review", pending_count)
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Applications by Status:**")
            status_df = pd.DataFrame(list(status_counts.items()), columns=['Status', 'Count'])
            st.bar_chart(status_df.set_index('Status'))
        
        with col2:
            st.write("**Applications by Employment Type:**")
            employment_df = pd.DataFrame(list(employment_counts.items()), columns=['Employment', 'Count'])
            st.bar_chart(employment_df.set_index('Employment'))
    
    def _bulk_status_change(self, applications: List[Dict], new_status: str):
        """Apply bulk status change to applications"""
        if not self.firestore_service.is_available():
            st.error("Firestore not available for bulk operations.")
            return
        
        # Only change pending applications
        pending_apps = [app for app in applications if app.get('status') == 'Pending Review']
        
        if not pending_apps:
            st.warning("No pending applications found for bulk status change.")
            return
        
        if st.confirm(f"Change status of {len(pending_apps)} pending applications to '{new_status}'?"):
            success_count = 0
            
            for app in pending_apps:
                app_id = app.get('id')
                if app_id:
                    success = self.firestore_service.update_application(
                        app_id, 
                        {'status': new_status, 'bulk_updated_at': datetime.now().isoformat()}
                    )
                    if success:
                        success_count += 1
            
            st.success(f"✅ Successfully updated {success_count} applications to '{new_status}'")
            st.rerun()
    
    def _export_applications(self, applications: List[Dict]):
        """Export applications to CSV"""
        if not applications:
            st.info("No applications to export.")
            return
        
        # Prepare export data
        export_data = []
        for app in applications:
            applicant_info = app.get('applicant_info', {})
            documents = app.get('documents', [])
            
            export_data.append({
                'Application ID': app.get('id', ''),
                'Applicant Name': applicant_info.get('full_name', ''),
                'Email': applicant_info.get('email', ''),
                'Phone': applicant_info.get('phone', ''),
                'Employment Type': applicant_info.get('employment_type', ''),
                'Joint Application': applicant_info.get('is_joint_application', False),
                'Status': app.get('status', ''),
                'Documents Count': len(documents),
                'Submitted Date': format_datetime(app.get('created_at')),
                'Last Updated': format_datetime(app.get('updated_at'))
            })
        
        df = pd.DataFrame(export_data)
        csv = df.to_csv(index=False)
        
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name=f"mortgage_applications_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    def _get_demo_applications(self) -> List[Dict[str, Any]]:
        """Get demo applications for testing when Firestore is not available"""
        demo_applications = [
            {
                'id': 'demo_001',
                'applicant_info': {
                    'full_name': 'John Smith',
                    'email': 'john.smith@email.com',
                    'phone': '0412 345 678',
                    'employment_type': 'Salaried/PAYG',
                    'is_joint_application': False,
                    'date_of_birth': '1985-03-15'
                },
                'status': 'Pending Review',
                'documents': [
                    {'document_type': 'Australian Passport', 'filename': 'passport.pdf', 'processing_status': 'completed'},
                    {'document_type': 'Payslip', 'filename': 'payslip1.pdf', 'processing_status': 'completed'},
                    {'document_type': 'Bank Statement', 'filename': 'bank_stmt.pdf', 'processing_status': 'completed'}
                ],
                'id_verification': {'total_points': 110, 'meets_requirement': True},
                'created_at': datetime.now() - timedelta(days=2),
                'updated_at': datetime.now() - timedelta(days=1)
            },
            {
                'id': 'demo_002',
                'applicant_info': {
                    'full_name': 'Sarah Johnson',
                    'email': 'sarah.johnson@email.com',
                    'phone': '0423 456 789',
                    'employment_type': 'Self-Employed',
                    'is_joint_application': True,
                    'joint_applicant_name': 'Michael Johnson',
                    'date_of_birth': '1988-07-22'
                },
                'status': 'Under Assessment',
                'documents': [
                    {'document_type': "Driver's License", 'filename': 'license.pdf', 'processing_status': 'completed'},
                    {'document_type': 'Tax Return', 'filename': 'tax_return_2023.pdf', 'processing_status': 'completed'},
                    {'document_type': 'ABN Registration', 'filename': 'abn_reg.pdf', 'processing_status': 'completed'}
                ],
                'id_verification': {'total_points': 80, 'meets_requirement': False},
                'created_at': datetime.now() - timedelta(days=5),
                'updated_at': datetime.now() - timedelta(days=2)
            },
            {
                'id': 'demo_003',
                'applicant_info': {
                    'full_name': 'David Brown',
                    'email': 'david.brown@email.com',
                    'phone': '0434 567 890',
                    'employment_type': 'Contract/Casual',
                    'is_joint_application': False,
                    'date_of_birth': '1990-11-08'
                },
                'status': 'Approved',
                'documents': [
                    {'document_type': 'Australian Passport', 'filename': 'passport_david.pdf', 'processing_status': 'completed'},
                    {'document_type': 'Employment Letter', 'filename': 'employment_letter.pdf', 'processing_status': 'completed'},
                    {'document_type': 'Bank Statement', 'filename': 'bank_stmt_david.pdf', 'processing_status': 'completed'}
                ],
                'id_verification': {'total_points': 95, 'meets_requirement': True},
                'created_at': datetime.now() - timedelta(days=10),
                'updated_at': datetime.now() - timedelta(days=3)
            }
        ]
        return demo_applications
