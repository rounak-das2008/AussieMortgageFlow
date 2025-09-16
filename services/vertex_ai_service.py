import os
import streamlit as st
from google.cloud import aiplatform
from vertexai.preview.language_models import TextGenerationModel
from vertexai.preview.language_models import ChatModel
from typing import Dict, List, Optional, Any
import json

class VertexAIService:
    """Service for Google Cloud Vertex AI operations"""
    
    def __init__(self, project_id: str, location: str = "us-central1"):
        self.project_id = project_id
        self.location = location
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Vertex AI client"""
        try:
            aiplatform.init(project=self.project_id, location=self.location)
            self.client = TextGenerationModel.from_pretrained("text-bison@001")
            self.chat_model = ChatModel.from_pretrained("chat-bison@001")
        except Exception as e:
            st.warning(f"Vertex AI initialization failed: {str(e)}")
            self.client = None
            self.chat_model = None
    
    def is_available(self) -> bool:
        """Check if Vertex AI is available"""
        return self.client is not None and self.chat_model is not None
    
    def summarize_document(self, document_text: str, document_type: str) -> Dict[str, Any]:
        """
        Generate a summary of the document using Vertex AI
        
        Args:
            document_text: Extracted text from the document
            document_type: Type of document (passport, payslip, etc.)
            
        Returns:
            Dictionary containing summary and key insights
        """
        if not self.is_available():
            return {"error": "Vertex AI not available"}
        
        try:
            # Create document-specific prompt
            prompt = self._create_summarization_prompt(document_text, document_type)
            
            # Generate summary
            response = self.client.predict(
                prompt,
                max_output_tokens=1024,
                temperature=0.1
            )
            
            summary_text = response.text
            
            # Extract structured insights
            insights = self._extract_insights(summary_text, document_type)
            
            return {
                "summary": summary_text,
                "insights": insights,
                "document_type": document_type,
                "confidence": 0.9  # High confidence for LLM-generated summaries
            }
            
        except Exception as e:
            st.error(f"Document summarization failed: {str(e)}")
            return {"error": str(e)}
    
    def validate_document_quality(self, document_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate document quality and completeness using AI
        
        Args:
            document_data: Document data including extracted fields and text
            
        Returns:
            Validation results with quality score and recommendations
        """
        if not self.is_available():
            return {"error": "Vertex AI not available"}
        
        try:
            document_type = document_data.get('document_type', 'unknown')
            extracted_text = document_data.get('extracted_text', '')
            extracted_fields = document_data.get('extracted_fields', {})
            
            # Create validation prompt
            prompt = self._create_validation_prompt(document_type, extracted_text, extracted_fields)
            
            # Generate validation response
            response = self.client.predict(
                prompt,
                max_output_tokens=1024,
                temperature=0.1
            )
            
            validation_text = response.text
            
            # Parse validation results
            validation_results = self._parse_validation_response(validation_text)
            
            return validation_results
            
        except Exception as e:
            st.error(f"Document validation failed: {str(e)}")
            return {"error": str(e)}
    
    def auto_classify_document(self, document_text: str, filename: str) -> Dict[str, Any]:
        """
        Automatically classify document type based on content
        
        Args:
            document_text: Extracted text from the document
            filename: Original filename of the document
            
        Returns:
            Classification result with document type and confidence
        """
        if not self.is_available():
            return {"error": "Vertex AI not available"}
        
        try:
            # Create classification prompt
            prompt = self._create_classification_prompt(document_text, filename)
            
            # Generate classification
            response = self.client.predict(
                prompt,
                max_output_tokens=512,
                temperature=0.1
            )
            
            classification_text = response.text
            
            # Parse classification result
            classification = self._parse_classification_response(classification_text)
            
            return classification
            
        except Exception as e:
            st.error(f"Document classification failed: {str(e)}")
            return {"error": str(e)}
    
    def generate_assessment_notes(self, application_data: Dict[str, Any]) -> str:
        """
        Generate AI-powered assessment notes for applications
        
        Args:
            application_data: Complete application data
            
        Returns:
            Generated assessment notes
        """
        if not self.is_available():
            return "Vertex AI not available for generating assessment notes."
        
        try:
            # Create assessment prompt
            prompt = self._create_assessment_prompt(application_data)
            
            # Generate assessment
            response = self.client.predict(
                prompt,
                max_output_tokens=1024,
                temperature=0.2
            )
            
            return response.text
            
        except Exception as e:
            st.error(f"Assessment note generation failed: {str(e)}")
            return f"Error generating assessment notes: {str(e)}"
    
    def _create_summarization_prompt(self, document_text: str, document_type: str) -> str:
        """Create prompt for document summarization"""
        return f"""
        You are an expert document analyst for Australian mortgage applications. 
        Please analyze the following {document_type} document and provide a comprehensive summary.
        
        Document Text:
        {document_text[:2000]}  # Limit text to avoid token limits
        
        Please provide:
        1. A concise summary of the document contents
        2. Key information extracted (dates, amounts, names, etc.)
        3. Any notable details or potential issues
        4. Overall document quality assessment
        
        Format your response as a structured analysis.
        """
    
    def _create_validation_prompt(self, document_type: str, extracted_text: str, extracted_fields: Dict) -> str:
        """Create prompt for document validation"""
        return f"""
        You are validating a {document_type} document for an Australian mortgage application.
        
        Extracted Text:
        {extracted_text[:1500]}
        
        Extracted Fields:
        {json.dumps(extracted_fields, indent=2)}
        
        Please assess:
        1. Document completeness (are all required fields present?)
        2. Data quality (are the values reasonable and consistent?)
        3. Potential red flags or issues
        4. Overall validation score (0-100)
        5. Recommendations for improvement
        
        Provide a JSON response with the following structure:
        {{
            "completeness_score": 85,
            "quality_score": 90,
            "overall_score": 87,
            "missing_fields": ["field1", "field2"],
            "quality_issues": ["issue1", "issue2"],
            "red_flags": ["flag1", "flag2"],
            "recommendations": ["rec1", "rec2"]
        }}
        """
    
    def _create_classification_prompt(self, document_text: str, filename: str) -> str:
        """Create prompt for document classification"""
        return f"""
        You are classifying documents for Australian mortgage applications.
        
        Filename: {filename}
        Document Content: {document_text[:1000]}
        
        Classify this document as one of the following Australian mortgage document types:
        - Australian Passport
        - Driver's License
        - Medicare Card
        - Birth Certificate
        - Payslip
        - Employment Letter
        - Tax Return
        - Bank Statement
        - Credit Card Statement
        - Utility Bill
        - Contract of Sale
        - Property Valuation
        - Other
        
        Provide your response in this format:
        Document Type: [selected type]
        Confidence: [0-100]
        Reasoning: [brief explanation]
        """
    
    def _create_assessment_prompt(self, application_data: Dict[str, Any]) -> str:
        """Create prompt for application assessment"""
        applicant_info = application_data.get('applicant_info', {})
        documents = application_data.get('documents', [])
        
        return f"""
        You are an expert mortgage assessor reviewing an Australian mortgage application.
        
        Applicant Information:
        - Name: {applicant_info.get('full_name', 'N/A')}
        - Employment Type: {applicant_info.get('employment_type', 'N/A')}
        - Joint Application: {applicant_info.get('is_joint_application', False)}
        
        Documents Uploaded:
        {', '.join([doc.get('document_type', 'Unknown') for doc in documents])}
        
        Please provide a professional assessment covering:
        1. Application strength and completeness
        2. Key strengths and weaknesses
        3. Risk assessment
        4. Recommendations for approval or additional requirements
        5. Any special considerations
        
        Write this as formal assessment notes suitable for a mortgage application file.
        """
    
    def _extract_insights(self, summary_text: str, document_type: str) -> Dict[str, Any]:
        """Extract structured insights from summary text"""
        insights = {
            "key_information": [],
            "potential_issues": [],
            "quality_indicators": []
        }
        
        # Simple keyword-based extraction (could be enhanced with more sophisticated NLP)
        if "expired" in summary_text.lower() or "expiry" in summary_text.lower():
            insights["potential_issues"].append("Document may be expired or near expiry")
        
        if "clear" in summary_text.lower() or "legible" in summary_text.lower():
            insights["quality_indicators"].append("Document appears clear and legible")
        
        if "incomplete" in summary_text.lower() or "missing" in summary_text.lower():
            insights["potential_issues"].append("Some information may be missing or incomplete")
        
        return insights
    
    def _parse_validation_response(self, validation_text: str) -> Dict[str, Any]:
        """Parse validation response from AI"""
        try:
            # Try to extract JSON from response
            if "{" in validation_text and "}" in validation_text:
                start = validation_text.find("{")
                end = validation_text.rfind("}") + 1
                json_str = validation_text[start:end]
                return json.loads(json_str)
        except:
            pass
        
        # Fallback parsing
        return {
            "overall_score": 75,
            "completeness_score": 80,
            "quality_score": 70,
            "missing_fields": [],
            "quality_issues": ["Could not parse detailed validation"],
            "red_flags": [],
            "recommendations": ["Manual review recommended"]
        }
    
    def _parse_classification_response(self, classification_text: str) -> Dict[str, Any]:
        """Parse classification response from AI"""
        lines = classification_text.split('\n')
        
        doc_type = "Other"
        confidence = 50
        reasoning = "Classification not available"
        
        for line in lines:
            if line.startswith("Document Type:"):
                doc_type = line.split(":", 1)[1].strip()
            elif line.startswith("Confidence:"):
                try:
                    confidence = int(line.split(":", 1)[1].strip())
                except:
                    confidence = 50
            elif line.startswith("Reasoning:"):
                reasoning = line.split(":", 1)[1].strip()
        
        return {
            "document_type": doc_type,
            "confidence": confidence,
            "reasoning": reasoning
        }
