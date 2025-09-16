import os
import streamlit as st
from google.cloud import storage
from google.oauth2 import service_account
from typing import Optional, Tuple
import tempfile
import uuid

class GCPStorageService:
    """Service for handling Google Cloud Storage operations"""
    
    def __init__(self, bucket_name: Optional[str], project_id: Optional[str]):
        self.bucket_name = bucket_name
        self.project_id = project_id
        self.client = None
        self.bucket = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize GCS client with ADC or service account"""
        try:
            # Try to use Application Default Credentials (no project ID specified)
            if self.project_id:
                self.client = storage.Client(project=self.project_id)
            else:
                self.client = storage.Client()
            
            if self.bucket_name:
                self.bucket = self.client.bucket(self.bucket_name)
                st.success("✅ Connected to Google Cloud Storage")
            else:
                st.warning("⚠️ No bucket name specified. Storage operations will be disabled.")
                self.bucket = None
                
        except Exception as e:
            st.warning(f"Failed to initialize GCS client: {str(e)}")
            st.info("Storage operations will be disabled. Files will be processed in memory only.")
            self.client = None
            self.bucket = None
            return False
        return True
    
    def upload_file(self, file_obj, application_id: str, file_type: str) -> Optional[str]:
        """
        Upload file to GCS and return the blob name
        
        Args:
            file_obj: Streamlit uploaded file object
            application_id: Unique application identifier
            file_type: Type of document being uploaded
        
        Returns:
            Blob name if successful, None otherwise
        """
        try:
            if not self.bucket:
                # Fallback: generate a local reference without actual storage
                file_extension = os.path.splitext(file_obj.name)[1]
                blob_name = f"local/{application_id}/{file_type}/{uuid.uuid4()}{file_extension}"
                st.info("⚠️ Storage not available. File will be processed in memory only.")
                return blob_name
            
            # Generate unique filename
            file_extension = os.path.splitext(file_obj.name)[1]
            blob_name = f"applications/{application_id}/{file_type}/{uuid.uuid4()}{file_extension}"
            
            # Create blob and upload
            blob = self.bucket.blob(blob_name)
            
            # Reset file pointer
            file_obj.seek(0)
            
            # Upload file
            blob.upload_from_file(file_obj, content_type=file_obj.type)
            
            # Set metadata
            blob.metadata = {
                'application_id': application_id,
                'file_type': file_type,
                'original_filename': file_obj.name,
                'content_type': file_obj.type
            }
            blob.patch()
            
            return blob_name
            
        except Exception as e:
            st.warning(f"Failed to upload file to GCS: {str(e)}")
            # Fallback: generate a local reference
            file_extension = os.path.splitext(file_obj.name)[1]
            blob_name = f"local/{application_id}/{file_type}/{uuid.uuid4()}{file_extension}"
            st.info("⚠️ Using local reference. File will be processed in memory only.")
            return blob_name
    
    def download_file(self, blob_name: str) -> Optional[bytes]:
        """Download file from GCS"""
        try:
            if blob_name.startswith("local/"):
                st.info("⚠️ File stored locally. Download not available.")
                return None
                
            if not self.bucket:
                st.error("Storage service not available")
                return None
                
            blob = self.bucket.blob(blob_name)
            return blob.download_as_bytes()
        except Exception as e:
            st.error(f"Failed to download file from GCS: {str(e)}")
            return None
    
    def get_file_url(self, blob_name: str, expiration_minutes: int = 60) -> Optional[str]:
        """Generate signed URL for file access"""
        try:
            blob = self.bucket.blob(blob_name)
            from datetime import timedelta
            
            url = blob.generate_signed_url(
                expiration=timedelta(minutes=expiration_minutes),
                method='GET'
            )
            return url
        except Exception as e:
            st.error(f"Failed to generate signed URL: {str(e)}")
            return None
    
    def list_application_files(self, application_id: str) -> list:
        """List all files for a specific application"""
        try:
            prefix = f"applications/{application_id}/"
            blobs = self.client.list_blobs(self.bucket_name, prefix=prefix)
            
            files = []
            for blob in blobs:
                if blob.name != prefix:  # Skip directory marker
                    files.append({
                        'name': blob.name,
                        'size': blob.size,
                        'created': blob.time_created,
                        'content_type': blob.content_type,
                        'metadata': blob.metadata or {}
                    })
            
            return files
        except Exception as e:
            st.error(f"Failed to list application files: {str(e)}")
            return []
    
    def delete_file(self, blob_name: str) -> bool:
        """Delete file from GCS"""
        try:
            blob = self.bucket.blob(blob_name)
            blob.delete()
            return True
        except Exception as e:
            st.error(f"Failed to delete file: {str(e)}")
            return False
