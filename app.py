import streamlit as st
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import modules
from ui.borrower_portal import BorrowerPortal
from ui.assessor_portal import AssessorPortal
from config.settings import Settings

# Initialize settings
settings = Settings()

def main():
    """Main application entry point"""
    st.set_page_config(
        page_title="Mortgage Document Automation System",
        page_icon="🏠",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Custom CSS for Australian banking theme
    st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #1f77b4, #2e8b57);
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    </style>
    """, unsafe_allow_html=True)

    # Main header
    st.markdown("""
    <div class="main-header">
        <h1>🏠 Mortgage Document Automation System</h1>
        <p>Australian Home Loan Document Processing & Validation</p>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar navigation
    st.sidebar.title("Navigation")
    
    # Role selection
    role = st.sidebar.selectbox(
        "Select Your Role:",
        ["Borrower Portal", "Assessor Portal"]
    )

    # Portal routing
    if role == "Borrower Portal":
        borrower_portal = BorrowerPortal(settings)
        borrower_portal.render()
    elif role == "Assessor Portal":
        assessor_portal = AssessorPortal(settings)
        assessor_portal.render()

    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    **System Information**
    - 🔒 Secure Document Processing
    - 🇦🇺 Australian Banking Standards
    - ✅ 100-Point ID Verification
    - 🤖 AI-Powered Validation
    """)

if __name__ == "__main__":
    main()
