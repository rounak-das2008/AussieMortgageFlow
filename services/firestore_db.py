import os
import streamlit as st
from google.cloud import firestore
from typing import Dict, List, Optional, Any
from datetime import datetime
import json

class FirestoreService:
    """Service for Firestore database operations"""
    
    def __init__(self, project_id: Optional[str], collection_name: str):
        self.project_id = project_id
        self.collection_name = collection_name
        self.db = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Firestore client"""
        try:
            # Try with default credentials first (most reliable)
            self.db = firestore.Client()
            
            # Test the connection
            test_doc = self.db.collection('test').document('connection_test')
            test_doc.set({'test': 'connection'})
            test_doc.delete()
            
            st.success("✅ Connected to Firestore using default credentials")
            
        except Exception as e:
            st.warning(f"Failed to initialize Firestore client: {str(e)}")
            st.info(f"Attempted Project ID: {self.project_id or 'None (using default)'}")
            st.info(f"Collection: {self.collection_name}")
            
            # Try with explicit project ID as fallback (only if project_id is provided)
            if self.project_id:
                try:
                    self.db = firestore.Client(project=self.project_id)
                    test_doc = self.db.collection('test').document('connection_test')
                    test_doc.set({'test': 'connection'})
                    test_doc.delete()
                    st.success("✅ Connected to Firestore with explicit project ID")
                except Exception as e2:
                    st.error(f"Firestore initialization failed completely: {str(e2)}")
                    st.info("The application will run in demo mode without database functionality.")
                    self.db = None
            else:
                st.info("No project ID specified. The application will run in demo mode without database functionality.")
                self.db = None
    
    def is_available(self) -> bool:
        """Check if Firestore is available"""
        return self.db is not None
    
    def create_application(self, application_data: Dict[str, Any]) -> Optional[str]:
        """Create new mortgage application"""
        if not self.is_available():
            return None
        
        try:
            # Add timestamps
            application_data.update({
                'created_at': datetime.now(),
                'updated_at': datetime.now(),
                'status': 'Pending Review'
            })
            
            # Create document
            doc_ref = self.db.collection(self.collection_name).document()
            doc_ref.set(application_data)
            
            return doc_ref.id
            
        except Exception as e:
            st.error(f"Failed to create application: {str(e)}")
            return None
    
    def get_application(self, application_id: str) -> Optional[Dict[str, Any]]:
        """Get application by ID"""
        if not self.is_available() or not self.db:
            return None
        
        try:
            doc_ref = self.db.collection(self.collection_name).document(application_id)
            doc = doc_ref.get()
            
            if doc.exists:
                data = doc.to_dict()
                if data:
                    data['id'] = doc.id
                    return data
            return None
            
        except Exception as e:
            st.error(f"Failed to get application: {str(e)}")
            return None
    
    def update_application(self, application_id: str, update_data: Dict[str, Any]) -> bool:
        """Update application data"""
        if not self.is_available():
            return False
        
        try:
            # Add update timestamp
            update_data['updated_at'] = datetime.now()
            
            doc_ref = self.db.collection(self.collection_name).document(application_id)
            doc_ref.update(update_data)
            
            return True
            
        except Exception as e:
            st.error(f"Failed to update application: {str(e)}")
            return False
    
    def list_applications(self, status_filter: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        """List applications with optional status filter"""
        if not self.is_available():
            return []
        
        try:
            query = self.db.collection(self.collection_name)
            
            if status_filter:
                query = query.where('status', '==', status_filter)
            
            query = query.order_by('created_at', direction=firestore.Query.DESCENDING).limit(limit)
            
            applications = []
            for doc in query.stream():
                data = doc.to_dict()
                data['id'] = doc.id
                applications.append(data)
            
            return applications
            
        except Exception as e:
            st.error(f"Failed to list applications: {str(e)}")
            return []
    
    def add_document_metadata(self, application_id: str, document_data: Dict[str, Any]) -> bool:
        """Add document metadata to application"""
        if not self.is_available():
            return False
        
        try:
            doc_ref = self.db.collection(self.collection_name).document(application_id)
            
            # Get current application
            app_doc = doc_ref.get()
            if not app_doc.exists:
                return False
            
            app_data = app_doc.to_dict()
            
            # Initialize documents array if not exists
            if 'documents' not in app_data:
                app_data['documents'] = []
            
            # Add new document
            document_data['uploaded_at'] = datetime.now()
            app_data['documents'].append(document_data)
            app_data['updated_at'] = datetime.now()
            
            # Update document
            doc_ref.set(app_data)
            
            return True
            
        except Exception as e:
            st.error(f"Failed to add document metadata: {str(e)}")
            return False
    
    def add_validation_result(self, application_id: str, validation_data: Dict[str, Any]) -> bool:
        """Add validation results to application"""
        if not self.is_available():
            return False
        
        try:
            doc_ref = self.db.collection(self.collection_name).document(application_id)
            
            # Get current application
            app_doc = doc_ref.get()
            if not app_doc.exists:
                return False
            
            app_data = app_doc.to_dict()
            
            # Initialize validation results if not exists
            if 'validation_results' not in app_data:
                app_data['validation_results'] = []
            
            # Add new validation result
            validation_data['validated_at'] = datetime.now()
            app_data['validation_results'].append(validation_data)
            app_data['updated_at'] = datetime.now()
            
            # Update document
            doc_ref.set(app_data)
            
            return True
            
        except Exception as e:
            st.error(f"Failed to add validation result: {str(e)}")
            return False
    
    def add_audit_log(self, application_id: str, action: str, user_type: str, details: Dict[str, Any]) -> bool:
        """Add audit log entry"""
        if not self.is_available():
            return False
        
        try:
            audit_data = {
                'application_id': application_id,
                'action': action,
                'user_type': user_type,
                'details': details,
                'timestamp': datetime.now()
            }
            
            # Add to audit_logs collection
            self.db.collection('audit_logs').add(audit_data)
            
            return True
            
        except Exception as e:
            st.error(f"Failed to add audit log: {str(e)}")
            return False
    
    def get_audit_logs(self, application_id: str) -> List[Dict[str, Any]]:
        """Get audit logs for application"""
        if not self.is_available():
            return []
        
        try:
            query = self.db.collection('audit_logs').where('application_id', '==', application_id)
            query = query.order_by('timestamp', direction=firestore.Query.DESCENDING)
            
            logs = []
            for doc in query.stream():
                log_data = doc.to_dict()
                log_data['id'] = doc.id
                logs.append(log_data)
            
            return logs
            
        except Exception as e:
            st.error(f"Failed to get audit logs: {str(e)}")
            return []
