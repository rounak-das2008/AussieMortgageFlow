import streamlit as st
from typing import Dict, List, Tuple, Optional
from datetime import datetime

class IDVerificationSystem:
    """Australian 100-point ID verification system"""
    
    def __init__(self):
        # Document point values as per Australian banking standards
        self.document_points = {
            # Primary Documents (70 points)
            'australian_passport': 70,
            'birth_certificate': 70,
            'citizenship_certificate': 70,
            
            # Primary Documents (40 points)
            'drivers_license': 40,
            'government_photo_id': 40,
            
            # Secondary Documents Category A (40 points)
            'medicare_card': 40,
            'centrelink_card': 40,
            'dva_card': 40,
            
            # Secondary Documents Category B (25 points)
            'utility_bill': 25,
            'bank_statement': 25,
            'council_rates': 25,
            'phone_bill': 25,
            'credit_card_statement': 25,
            
            # Secondary Documents Category C (10 points)
            'education_record': 10,
            'membership_card': 10,
            'employment_record': 10
        }
        
        # Document requirements
        self.primary_documents = [
            'australian_passport', 'birth_certificate', 'citizenship_certificate',
            'drivers_license', 'government_photo_id'
        ]
        
        # Document categories for validation
        self.document_categories = {
            'primary_70': ['australian_passport', 'birth_certificate', 'citizenship_certificate'],
            'primary_40': ['drivers_license', 'government_photo_id'],
            'secondary_a': ['medicare_card', 'centrelink_card', 'dva_card'],
            'secondary_b': ['utility_bill', 'bank_statement', 'council_rates', 'phone_bill', 'credit_card_statement'],
            'secondary_c': ['education_record', 'membership_card', 'employment_record']
        }
    
    def calculate_points(self, uploaded_documents: List[Dict[str, str]]) -> Dict[str, any]:
        """
        Calculate total points for uploaded documents
        
        Args:
            uploaded_documents: List of documents with their types
        
        Returns:
            Dictionary with points calculation results
        """
        total_points = 0
        document_breakdown = {}
        validation_messages = []
        
        # Count points for each document
        for doc in uploaded_documents:
            doc_type = doc.get('document_type', '').lower().replace(' ', '_')
            
            if doc_type in self.document_points:
                points = self.document_points[doc_type]
                total_points += points
                
                if doc_type not in document_breakdown:
                    document_breakdown[doc_type] = {
                        'points': points,
                        'count': 1,
                        'documents': [doc.get('filename', 'Unknown')]
                    }
                else:
                    document_breakdown[doc_type]['count'] += 1
                    document_breakdown[doc_type]['documents'].append(doc.get('filename', 'Unknown'))
        
        # Validate 100-point requirements
        is_valid, messages = self._validate_point_requirements(uploaded_documents, total_points)
        validation_messages.extend(messages)
        
        return {
            'total_points': total_points,
            'is_valid': is_valid,
            'meets_requirement': total_points >= 100 and is_valid,
            'document_breakdown': document_breakdown,
            'validation_messages': validation_messages,
            'required_points': 100
        }
    
    def _validate_point_requirements(self, documents: List[Dict], total_points: int) -> Tuple[bool, List[str]]:
        """Validate specific 100-point system requirements"""
        messages = []
        is_valid = True
        
        # Check for at least one primary document
        has_primary = any(
            doc.get('document_type', '').lower().replace(' ', '_') in self.primary_documents
            for doc in documents
        )
        
        if not has_primary:
            is_valid = False
            messages.append("❌ At least one primary document is required (Passport, Birth Certificate, Citizenship Certificate, Driver's License, or Government Photo ID)")
        else:
            messages.append("✅ Primary document requirement met")
        
        # Check total points
        if total_points < 100:
            is_valid = False
            remaining_points = 100 - total_points
            messages.append(f"❌ Need {remaining_points} more points to reach 100-point requirement")
        else:
            messages.append(f"✅ 100-point requirement met ({total_points} points)")
        
        # Check for duplicate document types (optional warning)
        doc_types = [doc.get('document_type', '') for doc in documents]
        duplicates = set([x for x in doc_types if doc_types.count(x) > 1])
        if duplicates:
            messages.append(f"⚠️ Duplicate document types detected: {', '.join(duplicates)}")
        
        return is_valid, messages
    
    def get_document_suggestions(self, current_documents: List[Dict], target_points: int = 100) -> List[str]:
        """Suggest additional documents to meet point requirements"""
        current_total = self.calculate_points(current_documents)['total_points']
        needed_points = target_points - current_total
        
        if needed_points <= 0:
            return ["✅ You have already met the 100-point requirement!"]
        
        suggestions = []
        current_types = [doc.get('document_type', '').lower().replace(' ', '_') for doc in current_documents]
        
        # Suggest most efficient documents first
        available_docs = [
            (doc_type, points) for doc_type, points in self.document_points.items()
            if doc_type not in current_types
        ]
        
        # Sort by points (descending) to suggest most valuable documents first
        available_docs.sort(key=lambda x: x[1], reverse=True)
        
        for doc_type, points in available_docs:
            if points >= needed_points:
                friendly_name = self._get_friendly_document_name(doc_type)
                suggestions.append(f"📄 {friendly_name} ({points} points) - This alone would complete your requirement")
                break
        
        # If no single document can complete requirement, suggest combinations
        if not suggestions:
            suggestions.append(f"You need {needed_points} more points. Consider these options:")
            for doc_type, points in available_docs[:5]:  # Show top 5 options
                friendly_name = self._get_friendly_document_name(doc_type)
                suggestions.append(f"📄 {friendly_name} ({points} points)")
        
        return suggestions
    
    def _get_friendly_document_name(self, doc_type: str) -> str:
        """Convert document type to friendly display name"""
        name_mapping = {
            'australian_passport': 'Australian Passport',
            'birth_certificate': 'Birth Certificate',
            'citizenship_certificate': 'Australian Citizenship Certificate',
            'drivers_license': "Driver's License",
            'government_photo_id': 'Government Photo ID',
            'medicare_card': 'Medicare Card',
            'centrelink_card': 'Centrelink Card',
            'dva_card': 'DVA Card',
            'utility_bill': 'Utility Bill',
            'bank_statement': 'Bank Statement',
            'council_rates': 'Council Rates Notice',
            'phone_bill': 'Phone Bill',
            'credit_card_statement': 'Credit Card Statement',
            'education_record': 'Education Record',
            'membership_card': 'Membership Card',
            'employment_record': 'Employment Record'
        }
        
        return name_mapping.get(doc_type, doc_type.replace('_', ' ').title())
    
    def render_points_calculator(self, uploaded_documents: List[Dict]):
        """Render Streamlit UI for points calculation"""
        st.subheader("🆔 100-Point ID Verification")
        
        if not uploaded_documents:
            st.info("Upload identity documents to see your points calculation")
            return
        
        # Calculate points
        result = self.calculate_points(uploaded_documents)
        
        # Display total points with status
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if result['meets_requirement']:
                st.success(f"**{result['total_points']} Points**")
            else:
                st.error(f"**{result['total_points']} Points**")
        
        with col2:
            if result['meets_requirement']:
                st.success("✅ **VERIFIED**")
            else:
                st.error("❌ **INCOMPLETE**")
        
        with col3:
            remaining = max(0, 100 - result['total_points'])
            if remaining > 0:
                st.warning(f"Need **{remaining}** more points")
            else:
                st.success("**Requirement Met**")
        
        # Display validation messages
        st.markdown("**Validation Status:**")
        for message in result['validation_messages']:
            if message.startswith("✅"):
                st.success(message)
            elif message.startswith("❌"):
                st.error(message)
            elif message.startswith("⚠️"):
                st.warning(message)
            else:
                st.info(message)
        
        # Display document breakdown
        if result['document_breakdown']:
            st.markdown("**Document Points Breakdown:**")
            for doc_type, details in result['document_breakdown'].items():
                friendly_name = self._get_friendly_document_name(doc_type)
                st.write(f"• {friendly_name}: **{details['points']} points** ({details['count']} document{'s' if details['count'] > 1 else ''})")
        
        # Display suggestions if needed
        if not result['meets_requirement']:
            st.markdown("**Suggestions to Complete Requirements:**")
            suggestions = self.get_document_suggestions(uploaded_documents)
            for suggestion in suggestions:
                st.write(suggestion)
        
        return result
    
    def get_document_type_options(self) -> List[str]:
        """Get list of all supported document types for dropdown"""
        return [self._get_friendly_document_name(doc_type) for doc_type in self.document_points.keys()]
    
    def convert_friendly_name_to_type(self, friendly_name: str) -> str:
        """Convert friendly name back to document type"""
        reverse_mapping = {
            'Australian Passport': 'australian_passport',
            'Birth Certificate': 'birth_certificate',
            'Australian Citizenship Certificate': 'citizenship_certificate',
            "Driver's License": 'drivers_license',
            'Government Photo ID': 'government_photo_id',
            'Medicare Card': 'medicare_card',
            'Centrelink Card': 'centrelink_card',
            'DVA Card': 'dva_card',
            'Utility Bill': 'utility_bill',
            'Bank Statement': 'bank_statement',
            'Council Rates Notice': 'council_rates',
            'Phone Bill': 'phone_bill',
            'Credit Card Statement': 'credit_card_statement',
            'Education Record': 'education_record',
            'Membership Card': 'membership_card',
            'Employment Record': 'employment_record'
        }
        
        return reverse_mapping.get(friendly_name, friendly_name.lower().replace(' ', '_'))
