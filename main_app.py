import streamlit as st
import pandas as pd
import requests
import json
import time
import uuid
from datetime import datetime, date
import yaml
from typing import Dict, Any, Optional

# Import configuration
from config import config

# =============================================================================
# DATABRICKS CONFIGURATION - Now loaded from environment variables
# =============================================================================
# Get Databricks configuration from environment
DATABRICKS_CONFIG = config.get_databricks_config()
# Add table name for backward compatibility
DATABRICKS_CONFIG["table_name"] = "members"

# Column mapping for your Databricks table - update as needed
# Left side = app field names, Right side = your actual column names
COLUMN_MAPPING = {
    'member_id': 'member_id',
    'first_name': 'first_name', 
    'last_name': 'last_name',
    'date_of_birth': 'date_of_birth',
    'phone': 'phone_number',
    'email': 'email_address', 
    'address': 'street_address',
    'city': 'city',
    'state': 'state_code',
    'ssn': 'ssn',
    'plan_type': 'plan_type',
    'plan_name': 'plan_name',
    'effective_date': 'coverage_start_date',
    'monthly_premium': 'monthly_premium',
    'annual_income': 'annual_household_income',
    'household_size': 'household_size',
    'coverage_status': 'enrollment_status',
    'last_updated': 'last_modified_date',
    'next_renewal': 'next_renewal_date',
    'gender': 'gender'
}
# =============================================================================

# Page config - must be first Streamlit command
st.set_page_config(
    page_title="MERCI - Medicaid Eligibility Review and Connect Intelligence",
    page_icon="C",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        'Get Help': 'https://docs.streamlit.io/',
        'Report a bug': "https://github.com/streamlit/streamlit/issues",
        'About': "# MERCI - Medicaid Eligibility Review and Connect Intelligence\nAdvanced AI-Powered Medicaid Eligibility Platform"
    }
)

# Custom CSS for Soft Databricks colors
st.markdown("""
<style>
    /* Soft Databricks Color Palette */
    :root {
        --db-primary: #2563EB;        /* Soft blue instead of orange */
        --db-primary-light: #60A5FA;  /* Light blue */
        --db-primary-soft: #DBEAFE;   /* Very light blue */
        --db-secondary: #1E40AF;      /* Deeper blue */
        --db-accent: #0EA5E9;         /* Sky blue */
        --db-success: #10B981;        /* Soft green */
        --db-warning: #F59E0B;        /* Soft amber */
        --db-error: #EF4444;          /* Soft red */
        --db-dark: #374151;           /* Soft dark gray */
        --db-light: #F9FAFB;          /* Very light gray */
        --db-gray-50: #F9FAFB;
        --db-gray-100: #F3F4F6;
        --db-gray-200: #E5E7EB;
        --db-gray-300: #D1D5DB;
        --db-gray-400: #9CA3AF;
        --db-gray-500: #6B7280;
        --db-gray-600: #4B5563;
        --db-gray-700: #374151;
        --db-gray-800: #1F2937;
        --db-gray-900: #111827;
    }
    
    /* Clean header styling - Remove bold colors */
    .stApp > header,
    .stApp header,
    [data-testid="stHeader"] {
        background: var(--db-light) !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        border-bottom: 1px solid var(--db-gray-200);
    }
    
    /* Target title text elements - Subtle styling */
    .stApp h1,
    .stApp .css-1d391kg,
    .stApp .css-1v0mbdj,
    .stApp header h1,
    .stApp header .css-1d391kg,
    .stApp header .css-1v0mbdj,
    [data-testid="stHeader"] h1,
    [data-testid="stHeader"] .css-1d391kg,
    [data-testid="stHeader"] .css-1v0mbdj {
        color: var(--db-gray-800) !important;
        font-weight: 600 !important;
        font-size: 1.4rem !important;
        background: transparent !important;
    }
    
    /* Main title styling - Subtle */
    .main .block-container h1 {
        color: var(--db-gray-700);
        font-weight: 600;
        padding-bottom: 10px;
        margin-bottom: 20px;
    }
    
    /* Headers - Subtle styling */
    .main .block-container h2 {
        color: var(--db-gray-600);
        font-weight: 500;
    }
    
    .main .block-container h3 {
        color: var(--db-gray-700);
        font-weight: 500;
    }
    
    /* Buttons - Subtle styling */
    .stButton > button {
        background-color: var(--db-gray-600);
        color: white;
        border: none;
        border-radius: 6px;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        background-color: var(--db-gray-700);
        box-shadow: 0 2px 8px rgba(75, 85, 99, 0.15);
    }
    
    /* Primary buttons - Keep subtle blue accent */
    .stButton > button[kind="primary"] {
        background-color: #4F46E5;
        font-weight: 500;
    }
    
    .stButton > button[kind="primary"]:hover {
        background-color: #4338CA;
        box-shadow: 0 3px 12px rgba(79, 70, 229, 0.15);
    }
    
    /* Secondary buttons - Subtle */
    .stButton > button[kind="secondary"] {
        background-color: var(--db-gray-500);
        border: 1px solid var(--db-gray-300);
    }
    
    .stButton > button[kind="secondary"]:hover {
        background-color: var(--db-gray-600);
    }
    
    /* Success messages */
    .stSuccess {
        background-color: #E8F5E8;
        border-left: 4px solid var(--db-success);
        color: var(--db-dark);
    }
    
    /* Info messages */
    .stInfo {
        background-color: #E3F2FD;
        border-left: 4px solid var(--db-accent);
        color: var(--db-dark);
    }
    
    /* Warning messages */
    .stWarning {
        background-color: #FFF8E1;
        border-left: 4px solid var(--db-warning);
        color: var(--db-dark);
    }
    
    /* Error messages */
    .stError {
        background-color: #FFEBEE;
        border-left: 4px solid var(--db-error);
        color: var(--db-dark);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: var(--db-gray-100);
    }
    
    /* Metrics */
    .metric-container {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        border-left: 4px solid var(--db-primary);
    }
    
    /* Dataframe styling */
    .dataframe {
        border: 1px solid var(--db-gray-300);
        border-radius: 8px;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: var(--db-gray-100);
        border-radius: 8px;
    }
    
    /* Selectbox styling */
    .stSelectbox > div > div {
        border-radius: 8px;
        border: 2px solid var(--db-gray-300);
    }
    
    .stSelectbox > div > div:focus-within {
        border-color: var(--db-primary);
        box-shadow: 0 0 0 2px rgba(255, 107, 53, 0.2);
    }
    
    /* Text input styling */
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 2px solid var(--db-gray-300);
    }
    
    .stTextInput > div > div > input:focus {
        border-color: var(--db-primary);
        box-shadow: 0 0 0 2px rgba(255, 107, 53, 0.2);
    }
    
    /* Number input styling */
    .stNumberInput > div > div > input {
        border-radius: 8px;
        border: 2px solid var(--db-gray-300);
    }
    
    .stNumberInput > div > div > input:focus {
        border-color: var(--db-primary);
        box-shadow: 0 0 0 2px rgba(255, 107, 53, 0.2);
    }
    
    /* Date input styling */
    .stDateInput > div > div > input {
        border-radius: 8px;
        border: 2px solid var(--db-gray-300);
    }
    
    .stDateInput > div > div > input:focus {
        border-color: var(--db-primary);
        box-shadow: 0 0 0 2px rgba(255, 107, 53, 0.2);
    }
    
    /* Radio button styling */
    .stRadio > div {
        gap: 8px;
    }
    
    .stRadio > div > label > div[data-testid="stMarkdownContainer"] {
        font-weight: 500;
    }
    
    /* Chat message styling */
    .stChatMessage {
        border-radius: 12px;
        margin: 8px 0;
    }
    
    .stChatMessage[data-testid="user-message"] {
        background-color: var(--db-gray-100);
    }
    
    .stChatMessage[data-testid="assistant-message"] {
        background-color: white;
        border: 1px solid var(--db-gray-200);
    }
    
           /* Smooth scroll behavior and focus management */
           html {
               scroll-behavior: smooth;
           }
           
           /* Eligibility questionnaire container */
           .eligibility-container {
               scroll-margin-top: 120px;
           }
           
           /* Add visual focus to current questionnaire step */
           .current-step-highlight {
               background: linear-gradient(to right, var(--db-primary-soft), transparent);
               border-left: 3px solid var(--db-primary);
               padding: 15px;
               border-radius: 8px;
               margin: 10px 0;
           }
           
           /* Better scroll positioning for questionnaire */
           .questionnaire-step {
               scroll-margin-top: 150px;
           }
    
    /* AI Reasoning Panel Styling */
    .ai-reasoning-panel {
        background: linear-gradient(135deg, #F0F9FF 0%, #E0F2FE 100%);
        border: 1px solid #0EA5E9;
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
        box-shadow: 0 2px 8px rgba(14, 165, 233, 0.1);
    }
    
    .reasoning-header {
        color: #0F172A;
        font-size: 1.1em;
        font-weight: 600;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
    }
    
    .reasoning-content {
        color: #334155;
        font-size: 0.9em;
        line-height: 1.5;
    }
    
    .reasoning-content strong {
        color: #1E293B;
    }
    
    .policy-highlight {
        background: rgba(14, 165, 233, 0.1);
        border-left: 3px solid #0EA5E9;
        padding: 10px;
        margin: 8px 0;
        border-radius: 4px;
    }
    
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'current_customer' not in st.session_state:
    st.session_state.current_customer = None
if 'eligibility_flow' not in st.session_state:
    st.session_state.eligibility_flow = None
if 'ai_chat_history' not in st.session_state:
    st.session_state.ai_chat_history = []
if 'current_step' not in st.session_state:
    st.session_state.current_step = None
if 'answers' not in st.session_state:
    st.session_state.answers = {}
if 'debug_mode' not in st.session_state:
    st.session_state.debug_mode = False
if 'current_reasoning' not in st.session_state:
    st.session_state.current_reasoning = None
if 'final_reasoning' not in st.session_state:
    st.session_state.final_reasoning = None

# Import components
from components.customer_profile import render_customer_profile
from components.ai_assistant import render_ai_assistant
from components.eligibility_navigator import render_eligibility_navigator
from services.customer_service import CustomerService
from services.ai_service import AIService
from services.eligibility_service import EligibilityService

def safe_json_serialize(obj):
    """Convert objects to JSON-serializable format, handling dates and other problematic types"""
    import json
    from datetime import date, datetime
    
    def default_serializer(o):
        if isinstance(o, (date, datetime)):
            return o.isoformat()
        return str(o)
    
    return json.dumps(obj, default=default_serializer)

def record_interactions_to_warehouse():
    """Record all session interactions to SQL warehouse using existing connection"""
    try:
        if not st.session_state.session_interactions or not st.session_state.current_customer:
            st.warning("No interactions to record or no member selected")
            return False
            
        # Create connection using the same method as customer_service
        try:
            import databricks.sql
            
            # Use same connection parameters as customer_service
            databricks_config = config.get_databricks_config()
            server_hostname = databricks_config['server_hostname']
            http_path = databricks_config['http_path']
            access_token = databricks_config['access_token']
            
            # For Databricks Apps, try without explicit credentials first
            try:
                conn = databricks.sql.connect()
            except:
                # If that fails, try with explicit credentials
                conn = databricks.sql.connect(
                    server_hostname=server_hostname,
                    http_path=http_path,
                    access_token=access_token,
                )
                
            with conn.cursor() as cursor:
                # Create tables if they don't exist
                catalog_schema = f"{DATABRICKS_CONFIG.get('catalog_name', 'main')}.{DATABRICKS_CONFIG.get('schema_name', 'default')}"
                
                # Create ai_interactions table
                cursor.execute(f"""
                    CREATE TABLE IF NOT EXISTS {catalog_schema}.ai_interactions (
                        interaction_id STRING,
                        session_id STRING,
                        member_id STRING,
                        timestamp TIMESTAMP,
                        interaction_type STRING,
                        user_question STRING,
                        ai_response STRING,
                        response_time_seconds DOUBLE,
                        eligibility_flow STRING,
                        final_decision STRING,
                        decision_step STRING,
                        all_answers STRING,
                        created_at TIMESTAMP
                    ) USING DELTA
                """)
                
                # Create member_sessions table
                cursor.execute(f"""
                    CREATE TABLE IF NOT EXISTS {catalog_schema}.member_sessions (
                        session_id STRING,
                        member_id STRING,
                        member_name STRING,
                        session_start TIMESTAMP,
                        session_end TIMESTAMP,
                        total_interactions INT,
                        created_at TIMESTAMP
                    ) USING DELTA
                """)
                
                # Insert session record
                member_id = st.session_state.current_customer.get('member_id', 'unknown')
                member_name = st.session_state.current_customer.get('name', 'Unknown')
                
                cursor.execute(f"""
                    INSERT INTO {catalog_schema}.member_sessions 
                    (session_id, member_id, member_name, session_start, session_end, total_interactions, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, [
                    st.session_state.session_id,
                    member_id,
                    member_name,
                    st.session_state.session_start_time.isoformat(),
                    datetime.now().isoformat(),
                    len(st.session_state.session_interactions),
                    datetime.now().isoformat()
                ])
                
                # Insert interaction records
                for interaction in st.session_state.session_interactions:
                    cursor.execute(f"""
                        INSERT INTO {catalog_schema}.ai_interactions 
                        (interaction_id, session_id, member_id, timestamp, interaction_type, user_question, 
                         ai_response, response_time_seconds, eligibility_flow, final_decision, decision_step, 
                         all_answers, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, [
                        str(uuid.uuid4()),
                        st.session_state.session_id,
                        member_id,
                        interaction['timestamp'].isoformat(),
                        interaction['type'],
                        interaction['user_question'],
                        interaction['ai_response'],
                        interaction.get('response_time', 0.0),
                        interaction.get('eligibility_flow', ''),
                        interaction.get('final_decision', ''),
                        interaction.get('decision_step', ''),
                        safe_json_serialize(interaction.get('all_answers', {})),
                        datetime.now().isoformat()
                    ])
                
            conn.close()
            
            st.success(f"Recorded {len(st.session_state.session_interactions)} interactions to warehouse")
            return True
            
        except Exception as e:
            st.error(f"Failed to record interactions: {str(e)}")
            return False
            
    except Exception as e:
        st.error(f"Error setting up connection: {str(e)}")
        return False

def main():
    # Initialize session tracking for interaction recording
    if 'session_id' not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    
    if 'session_interactions' not in st.session_state:
        st.session_state.session_interactions = []
    
    if 'session_start_time' not in st.session_state:
        st.session_state.session_start_time = datetime.now()
    
    # Apply refined Databricks-themed styling
    st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(135deg, #F8FAFC 0%, #FFFFFF 50%, #F0FDF4 100%);
        padding: 60px 50px;
        border-radius: 16px;
        margin-bottom: 40px;
        box-shadow: 0 8px 32px rgba(5, 150, 105, 0.15), 0 2px 8px rgba(0, 0, 0, 0.05);
        border: 1px solid rgba(5, 150, 105, 0.1);
        position: relative;
        text-align: center;
    }
    .main-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 5px;
        background: linear-gradient(90deg, #059669 0%, #10B981 50%, #34D399 100%);
        border-radius: 16px 16px 0 0;
    }
    .main-header h1 {
        font-size: 11em;
        font-weight: 300;
        color: #047857;
        margin: 0 0 30px 0;
        letter-spacing: 25px;
        text-shadow: 0 4px 8px rgba(4, 120, 87, 0.2);
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', system-ui, sans-serif;
    }
    .main-header p {
        font-size: 1.3em;
        color: #6B7280;
        margin: 0 0 25px 0;
        font-style: normal;
        font-weight: 400;
        letter-spacing: 1px;
        opacity: 0.8;
    }
    .main-header .first-letter {
        font-weight: 900;
        color: #000000;
        font-size: 1.1em;
    }
    .version-badge {
        display: inline-block;
        background: linear-gradient(135deg, #10B981 0%, #059669 100%);
        color: white;
        padding: 8px 20px;
        border-radius: 25px;
        font-size: 0.9em;
        font-weight: 600;
        letter-spacing: 0.5px;
        box-shadow: 0 2px 10px rgba(16, 185, 129, 0.3);
    }
    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #DC2626;
    }
    .member-status {
        background: linear-gradient(135deg, #F0FDF4 0%, #DCFCE7 100%);
        padding: 15px;
        border-radius: 8px;
        margin-bottom: 20px;
        border-left: 4px solid #059669;
        border: 1px solid #A7F3D0;
    }
    .stButton > button {
        background: linear-gradient(135deg, #059669 0%, #047857 100%);
        color: white;
        border: none;
        border-radius: 6px;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #047857 0%, #065f46 100%);
        transform: translateY(-1px);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
    }
    .stSelectbox > div > div {
        background: white;
        border: 2px solid #E5E7EB;
        border-radius: 6px;
    }
    .stSelectbox > div > div:focus-within {
        border-color: #DC2626;
        box-shadow: 0 0 0 3px rgba(220, 38, 38, 0.1);
    }
    .stMetric {
        background: white;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #DC2626;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    }
    .stSuccess {
        background-color: #F0FDF4;
        border: 1px solid #BBF7D0;
        color: #166534;
    }
    .stWarning {
        background-color: #FFFBEB;
        border: 1px solid #FED7AA;
        color: #92400E;
    }
    .stInfo {
        background-color: #FEF2F2;
        border: 1px solid #FECACA;
        color: #991B1B;
    }
    .stExpander {
        border: 1px solid #E5E7EB;
        border-radius: 8px;
    }
    .stExpander > div > div {
        background: #FAFAFA;
        border-radius: 8px;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Title spanning across the page
    st.markdown("""
    <div class="main-header">
        <h1>MERCI</h1>
        <p><span class="first-letter">M</span>edicaid <span class="first-letter">E</span>ligibility <span class="first-letter">R</span>eview and <span class="first-letter">C</span>onnect <span class="first-letter">I</span>ntelligence</p>
        <div class="version-badge">Healthcare Platform v1.0</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Page navigation options
    page_options = ["Dashboard & Member Search", "AI Assistant & Eligibility"]
    
    # Initialize session state for page navigation
    if 'current_page' not in st.session_state:
        st.session_state.current_page = page_options[0]  # Default to first page
    
    # Show member selection status (only on Dashboard page)
    if st.session_state.current_customer and st.session_state.current_page == "Dashboard & Member Search":
        customer = st.session_state.current_customer
        st.markdown(f"""
        <div class="member-status">
            <strong>Active Member:</strong> {customer.get('name', 'Unknown')} (ID: {customer.get('member_id', 'N/A')}) 
            | <strong>Ready for Interaction</strong>
        </div>
        """, unsafe_allow_html=True)
    
    # Page navigation (only show on Dashboard page)
    if st.session_state.current_page == "Dashboard & Member Search":
        selected_page = st.selectbox(
            "Navigate to:",
            page_options,
            index=page_options.index(st.session_state.current_page) if st.session_state.current_page in page_options else 0,
            key="page_navigation"
        )
    else:
        # For other pages, keep current page selection
        selected_page = st.session_state.current_page
    
    # Update session state when page changes
    if selected_page != st.session_state.current_page:
        st.session_state.current_page = selected_page
        st.rerun()
    
    
    # Render the selected page
    if st.session_state.current_page == "Dashboard & Member Search":
        render_dashboard_and_search()
    elif st.session_state.current_page == "AI Assistant & Eligibility":
        render_ai_and_eligibility()

def render_dashboard_and_search():
    """Render the dashboard overview and member search"""
    
    # Dashboard Overview Section
    st.subheader("Dashboard Overview")
    st.markdown("**Real-time metrics and system performance indicators for Medicaid member services and eligibility processing.**")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            label="Medicaid Member Count",
            value="2,847,392",
            delta="3.2%"
        )
    
    with col2:
        st.metric(
            label="States Covered",
            value="50",
            delta="0%"
        )
    
    with col3:
        st.metric(
            label="Eligibility Checks/Day",
            value="1,247",
            delta="8.5%"
        )
    
    with col4:
        st.metric(
            label="AI Interactions/Day",
            value="3,156",
            delta="15.2%"
        )
    
    with col5:
        st.metric(
            label="Avg Resolution Time",
            value="4.2 min",
            delta="-0.3 min"
        )
    
    st.markdown("---")
    
    # Member Search Section
    st.subheader("Member Search")
    st.markdown("**Search for Medicaid members using their personal information. Select a search method and enter the corresponding details to locate member records.**")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_type = st.selectbox(
            "Search By",
            ["Name", "Member ID", "Phone Number", "SSN"],
            key="search_type"
        )
        
        if search_type == "Name":
            search_value = st.text_input("Enter Member Name", placeholder="e.g., John Smith", key="search_value")
        elif search_type == "Member ID":
            search_value = st.text_input("Enter Member ID", placeholder="e.g., MEM123456789", key="search_value")
        elif search_type == "Phone Number":
            search_value = st.text_input("Enter Phone Number", placeholder="e.g., (555) 123-4567", key="search_value")
        else:  # SSN
            search_value = st.text_input("Enter SSN", placeholder="e.g., 123-45-6789", key="search_value")
    
    with col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        if st.button("Search Member", type="primary", use_container_width=True):
            if search_value:
                search_customer(search_type, search_value)
            else:
                st.error("Please enter a search value")
    
    # Show selected member info
    if st.session_state.current_customer:
        customer = st.session_state.current_customer
        st.success(f"Member Found: **{customer.get('name', 'Unknown')}** (ID: {customer.get('member_id', 'N/A')})")
        
        # Member details in expandable section
        with st.expander("Member Details", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Name:** {customer.get('name', 'N/A')}")
                st.write(f"**Member ID:** {customer.get('member_id', 'N/A')}")
                st.write(f"**DOB:** {customer.get('dob', 'N/A')}")
                st.write(f"**Phone:** {customer.get('phone', 'N/A')}")
            with col2:
                st.write(f"**Plan Type:** {customer.get('plan_type', 'N/A')}")
                st.write(f"**Status:** {customer.get('coverage_status', 'N/A')}")
                st.write(f"**Effective Date:** {customer.get('effective_date', 'N/A')}")
                st.write(f"**Next Renewal:** {customer.get('next_renewal', 'N/A')}")
    
    # Begin Interaction Button
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        if st.button("Begin Interaction", type="primary", use_container_width=True, key="begin_interaction"):
            if st.session_state.current_customer:
                # Automatically switch to the AI Assistant & Eligibility page
                st.session_state.current_page = "AI Assistant & Eligibility"
                st.success("Member selected! Switching to AI Assistant & Eligibility...")
                st.rerun()
            else:
                st.warning("Please search and select a member first.")
    
    # Sample members for demo / connection testing
    if not st.session_state.current_customer:
        st.markdown("---")
        st.subheader("Sample Members (Demo)")
        
        sample_members = [
            {"name": "John Smith", "member_id": "MEM123456789", "phone": "(555) 123-4567", "plan": "Louisiana Medicaid Expansion"},
            {"name": "Jane Doe", "member_id": "MEM987654321", "phone": "(555) 987-6543", "plan": "Louisiana Medicaid Traditional"},
            {"name": "Mike Johnson", "member_id": "MEM456789123", "phone": "(555) 456-7890", "plan": "Louisiana CHIP"},
            {"name": "Sarah Wilson", "member_id": "MEM789123456", "phone": "(555) 789-1234", "plan": "Louisiana Medicaid Pregnancy"},
            {"name": "Robert Davis", "member_id": "MEM321654987", "phone": "(555) 321-6549", "plan": "Louisiana Medicaid Disabled"}
        ]
        
        # Sidebar layout for member selection
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("**Select Demo Member:**")
            member_options = [""] + [f"{member['name']} - {member['plan']}" for member in sample_members]
            selected_option = st.selectbox(
                "Choose a member:",
                member_options,
                key="member_dropdown"
            )
            
            # Auto-select when dropdown changes
            if selected_option and selected_option != "":
                # Find the selected member
                for member in sample_members:
                    if selected_option.startswith(member['name']):
                        if not st.session_state.current_customer or st.session_state.current_customer.get('name') != member['name']:
                            st.session_state.current_customer = get_sample_customer(member['name'])
                            
                            # Reset session interactions for new member
                            st.session_state.session_interactions = []
                            st.session_state.session_start_time = datetime.now()
                            
                            st.success(f"Selected {member['name']}")
                            st.rerun()
                        break
        
        with col2:
            if selected_option and selected_option != "":
                # Show selected member details
                for member in sample_members:
                    if selected_option.startswith(member['name']):
                        st.info(f"**{member['name']}**\nPhone: {member['phone']}\nID: {member['member_id']}")
                        break

def render_ai_and_eligibility():
    """Render the AI Assistant and Eligibility questionnaire"""
    
    # Check if member is selected
    if not st.session_state.current_customer:
        st.warning("**No Member Selected**")
        st.info("To proceed with eligibility assessment, please navigate to the 'Dashboard & Member Search' page to locate and select a member record.")
        
        # Add a button to go back to first page
        if st.button("Go to Member Search", type="primary", use_container_width=True):
            st.session_state.current_page = "Dashboard & Member Search"
            st.success("Switching to Member Search...")
            st.rerun()
        return
    
    customer = st.session_state.current_customer
    
    # Professional Member Information Section
    st.markdown("""
    <style>
    .member-info-card {
        background: linear-gradient(135deg, #F8FAFC 0%, #F1F5F9 100%);
        padding: 20px;
        border-radius: 12px;
        border-left: 4px solid #3B82F6;
        border: 1px solid #E2E8F0;
        margin-bottom: 25px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }
    .member-header {
        font-size: 1.4em;
        font-weight: 600;
        color: #1E293B;
        margin-bottom: 5px;
    }
    .member-subtitle {
        font-size: 0.95em;
        color: #64748B;
        margin-bottom: 15px;
    }
    .member-details {
        display: flex;
        flex-wrap: wrap;
        gap: 20px;
        align-items: center;
    }
    .member-detail-item {
        font-size: 0.9em;
        color: #475569;
    }
    .member-detail-label {
        font-weight: 600;
        color: #334155;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Member Info Card
    st.markdown(f"""
    <div class="member-info-card">
        <div class="member-header">{customer.get('name', 'Unknown Member')}</div>
        <div class="member-subtitle">Active Member Session</div>
        <div class="member-details">
            <span class="member-detail-item">
                <span class="member-detail-label">Member ID:</span> {customer.get('member_id', 'N/A')}
            </span>
            <span class="member-detail-item">
                <span class="member-detail-label">Phone:</span> {customer.get('phone', 'N/A')}
            </span>
            <span class="member-detail-item">
                <span class="member-detail-label">Plan:</span> {customer.get('plan_type', 'N/A')}
            </span>
            <span class="member-detail-item">
                <span class="member-detail-label">Status:</span> {customer.get('coverage_status', 'N/A')}
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Main content with sidebar layout
    col1, col2 = st.columns([2.5, 1])
    
    # Main column - Eligibility Questionnaire (Full width)
    with col1:
        # Add container class for scroll management
        st.markdown('<div class="eligibility-container" id="eligibility-section">', unsafe_allow_html=True)
        st.subheader("Medicaid Eligibility Questionnaire")
        st.markdown("**Complete this questionnaire to determine the member's Medicaid eligibility and coverage options. Choose Pre-OBBBA for current eligibility rules or Post-OBBBA for future policy changes.**")
        
        # Toggle between Pre and Post OBBBA
        col_toggle1, col_toggle2, col_toggle3 = st.columns([1, 1, 1])
        
        with col_toggle1:
            if st.button("Pre-OBBBA", use_container_width=True, type="primary" if st.session_state.get('obba_mode', 'post') == 'pre' else "secondary"):
                st.session_state.obba_mode = 'pre'
                st.session_state.eligibility_flow = "pre_obbba"
                st.session_state.current_step = "start"
                st.session_state.answers = {}
                st.success("Pre-OBBBA mode selected!")
                # Add scroll management
                st.markdown("""
                <script>
                function smartScrollToEligibility() {
                    let attempts = 0;
                    const maxAttempts = 100; // Max 5 seconds (100 * 50ms)
                    
                    function tryScroll() {
                        const target = document.getElementById('eligibility-section') || 
                                     document.querySelector('.eligibility-container');
                        if (target) {
                            target.scrollIntoView({behavior: 'smooth', block: 'start'});
                            return true;
                        }
                        
                        attempts++;
                        if (attempts < maxAttempts) {
                            setTimeout(tryScroll, 50);
                        }
                        return false;
                    }
                    
                    // Start after a brief delay to ensure DOM is ready
                    setTimeout(tryScroll, 200);
                }
                
                smartScrollToEligibility();
                </script>
                """, unsafe_allow_html=True)
                st.rerun()
        
        with col_toggle2:
            if st.button("Post-OBBBA", use_container_width=True, type="primary" if st.session_state.get('obba_mode', 'post') == 'post' else "secondary"):
                st.session_state.obba_mode = 'post'
                st.session_state.eligibility_flow = "post_obbba"
                st.session_state.current_step = "start"
                st.session_state.answers = {}
                st.success("Post-OBBBA mode selected!")
                # Add scroll management
                st.markdown("""
                <script>
                function smartScrollToEligibility() {
                    let attempts = 0;
                    const maxAttempts = 100; // Max 5 seconds (100 * 50ms)
                    
                    function tryScroll() {
                        const target = document.getElementById('eligibility-section') || 
                                     document.querySelector('.eligibility-container');
                        if (target) {
                            target.scrollIntoView({behavior: 'smooth', block: 'start'});
                            return true;
                        }
                        
                        attempts++;
                        if (attempts < maxAttempts) {
                            setTimeout(tryScroll, 50);
                        }
                        return false;
                    }
                    
                    // Start after a brief delay to ensure DOM is ready
                    setTimeout(tryScroll, 200);
                }
                
                smartScrollToEligibility();
                </script>
                """, unsafe_allow_html=True)
                st.rerun()
        
        with col_toggle3:
            if st.button("Start Over", use_container_width=True):
                st.session_state.current_step = None
                st.session_state.answers = {}
                st.session_state.eligibility_flow = None
                st.session_state.current_reasoning = None
                st.success("Interview reset!")
                # Add scroll management
                st.markdown("""
                <script>
                function smartScrollToEligibility() {
                    let attempts = 0;
                    const maxAttempts = 100; // Max 5 seconds (100 * 50ms)
                    
                    function tryScroll() {
                        const target = document.getElementById('eligibility-section') || 
                                     document.querySelector('.eligibility-container');
                        if (target) {
                            target.scrollIntoView({behavior: 'smooth', block: 'start'});
                            return true;
                        }
                        
                        attempts++;
                        if (attempts < maxAttempts) {
                            setTimeout(tryScroll, 50);
                        }
                        return false;
                    }
                    
                    // Start after a brief delay to ensure DOM is ready
                    setTimeout(tryScroll, 200);
                }
                
                smartScrollToEligibility();
                </script>
                """, unsafe_allow_html=True)
                st.rerun()
        
        # Eligibility flow with highlight container
        if st.session_state.eligibility_flow and st.session_state.current_step:
            st.markdown('<div class="current-step-highlight">', unsafe_allow_html=True)
            render_eligibility_flow()
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("Please select either Pre-OBBBA (current rules) or Post-OBBBA (future rules) to begin the eligibility assessment for this member.")
        
        # Close eligibility container
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Sidebar - AI Assistant Chat (Mini Window)
    with col2:
        st.markdown("""
        <div style="background: #f8f9fa; padding: 15px; border-radius: 8px; border: 1px solid #e2e8f0;">
            <h4 style="margin: 0; font-size: 1.1em; color: #374151;">AI Assistant</h4>
            <p style="margin: 5px 0; font-size: 0.85em; color: #6b7280;">Get instant answers about Medicaid policies, eligibility rules, and member-specific questions. AI responses are context-aware and include current member information.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Compact AI Assistant Controls
        col_ai1, col_ai2 = st.columns(2)
        with col_ai1:
            if st.button("Clear", use_container_width=True, key="clear_chat_top", help="Clear chat history"):
                st.session_state.ai_chat_history = []
                st.rerun()
        with col_ai2:
            if st.button("Export", use_container_width=True, key="export_chat_top", help="Export chat history"):
                export_chat_history()
        
        # Display chat history in compact format
        if st.session_state.ai_chat_history:
            st.markdown("**Recent Messages:**")
            
            # Show only last 2 messages in compact format
            recent_messages = st.session_state.ai_chat_history[-2:]
            if len(st.session_state.ai_chat_history) > 2:
                st.caption(f"... and {len(st.session_state.ai_chat_history) - 2} earlier messages")
                
            for message in recent_messages:
                role = "You" if message["role"] == "user" else "AI"
                content_preview = message["content"][:80] + ("..." if len(message["content"]) > 80 else "")
                st.markdown(f"**{role}:** {content_preview}")
                if "timestamp" in message:
                    st.caption(f"*{message['timestamp']}*")
        else:
            st.write("**Start a conversation:**")
            st.write("Ask the AI assistant any questions about Medicaid eligibility, coverage, or general inquiries.")
        
        # Chat input
        user_input = st.chat_input("Type your message here...")
        
        if user_input:
            # Add user message to history
            user_message = {
                "role": "user",
                "content": user_input,
                "timestamp": datetime.now().strftime("%H:%M:%S")
            }
            st.session_state.ai_chat_history.append(user_message)
            
            # Display user message immediately
            with st.chat_message("user"):
                st.write(user_input)
                st.caption(f"*{user_message['timestamp']}*")
            
            # Get AI response with better loading UX
            with st.spinner("Agent Bricks analyzing your question... (typically 10-30 seconds)"):
                try:
                    ai_service = AIService()
                    start_time = time.time()
                    ai_response = ai_service.get_response(user_input, customer)
                    response_time = time.time() - start_time
                    
                    # Add AI response to history
                    ai_message = {
                        "role": "assistant",
                        "content": ai_response,
                        "timestamp": datetime.now().strftime("%H:%M:%S")
                    }
                    st.session_state.ai_chat_history.append(ai_message)
                    
                    # Store interaction in session for later recording
                    if customer:
                        interaction = {
                            "timestamp": datetime.now(),
                            "type": "chat",
                            "user_question": user_input,
                            "ai_response": ai_response,
                            "response_time": response_time,
                            "member_id": customer.get('member_id', 'unknown')
                        }
                        st.session_state.session_interactions.append(interaction)
                    
                    # Display AI response
                    with st.chat_message("assistant"):
                        st.write(ai_response)
                        st.caption(f"*{ai_message['timestamp']}*")
                    
                except Exception as e:
                    error_message = f"Error getting AI response: {str(e)}"
                    st.error(error_message)
    
    # Back to Dashboard Button at the bottom of the page
    st.markdown("---")
    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        if st.button("← Back to Dashboard", use_container_width=True, type="secondary", key="back_to_dashboard_bottom"):
            st.session_state.current_page = "Dashboard & Member Search"
            st.success("Switching to Dashboard...")
            st.rerun()

def is_end_step(step_id):
    """Check if the current step is an END step (final decision)"""
    return step_id and step_id.startswith("END_")

def generate_final_reasoning():
    """Generate final AI reasoning with complete eligibility decision and next steps"""
    if not st.session_state.current_customer or not st.session_state.current_step:
        return
        
    try:
        from services.ai_service import AIService
        from services.eligibility_service import EligibilityService
        
        ai_service = AIService()
        eligibility_service = EligibilityService()
        
        # Get the final decision/outcome
        flow_config = eligibility_service.get_flow(st.session_state.eligibility_flow)
        if not flow_config:
            return
            
        current_step = eligibility_service.get_current_step(flow_config, st.session_state.current_step)
        final_decision = current_step.get('text', f'Decision: {st.session_state.current_step}')
        
        # Get comprehensive final reasoning
        reasoning = ai_service.get_final_eligibility_reasoning(
            st.session_state.current_step,
            final_decision,
            st.session_state.answers,
            st.session_state.current_customer
        )
        
        # Store final reasoning in session state
        st.session_state.final_reasoning = reasoning
        
        # Store final reasoning in session for later recording
        if st.session_state.current_customer:
            reasoning_interaction = {
                "timestamp": datetime.now(),
                "type": "eligibility_reasoning",
                "user_question": "Generate final eligibility reasoning and next steps",
                "ai_response": reasoning,
                "response_time": 0.0,
                "member_id": st.session_state.current_customer.get('member_id', 'unknown'),
                "eligibility_flow": st.session_state.get('eligibility_flow', 'unknown'),
                "final_decision": final_decision,
                "decision_step": st.session_state.current_step,
                "all_answers": st.session_state.answers
            }
            st.session_state.session_interactions.append(reasoning_interaction)
        
        # Rerun to display the reasoning
        st.rerun()
        
    except Exception as e:
        # Fallback reasoning on error
        fallback_msg = f"""
**Eligibility Decision:** {st.session_state.current_step.replace('END_', '').replace('_', ' ')}

**Summary:**
Based on the eligibility interview, a determination has been made regarding Medicaid coverage.

**Next Steps:**
• Review the decision with the member
• Provide information about appeal rights if applicable  
• Assist with enrollment if approved
• Schedule follow-up if needed

**Policy Context:**
All eligibility determinations follow federal and state Medicaid guidelines. Members have the right to appeal decisions they disagree with.
"""
        st.session_state.final_reasoning = fallback_msg
        st.rerun()

def render_eligibility_flow():
    """Render the eligibility flow questions"""
    try:
        eligibility_service = EligibilityService()
        
        # Load flow configuration
        flow_config = eligibility_service.get_flow(st.session_state.eligibility_flow)
        
        if not flow_config:
            st.error("Failed to load eligibility flow configuration")
            return
        
        # Get current step
        current_step = eligibility_service.get_current_step(flow_config, st.session_state.current_step)
        
        if not current_step:
            st.error("Failed to get current step")
            return
        
        # Display current step
        st.write(f"**Current Step:** {current_step.get('title', 'Unknown')}")
        
        if current_step.get('description'):
            st.write(current_step['description'])
        
        # Handle different step types
        question = current_step.get('question', {})
        step_type = question.get('type', 'radio')
        
        if step_type == 'radio':
            # Radio button question
            options = question.get('options', [])
            prompt = question.get('prompt', 'Please select an option:')
            if options:
                selected_option = st.radio(
                    prompt,
                    options,
                    key=f"step_{st.session_state.current_step}"
                )
                
                # Only show navigation buttons if not an END step
                if not is_end_step(st.session_state.current_step):
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        if st.button("Back", use_container_width=True):
                            # Handle back navigation
                            st.info("Back navigation not implemented yet")
                    
                    with col2:
                        if st.button("Next", type="primary", use_container_width=True):
                            # Store answer and evaluate step
                            st.session_state.answers[st.session_state.current_step] = selected_option
                            
                            # Calculate derived values
                            derived_values = eligibility_service.calculate_derived_values(st.session_state.answers)
                            for key, value in derived_values.items():
                                st.session_state.answers[f"derived:{key}"] = value
                            
                            # Evaluate step and move to next
                            next_step = eligibility_service.evaluate_step(
                                flow_config, 
                                st.session_state.current_step, 
                                st.session_state.answers,
                                derived_values
                            )
                            
                            if next_step:
                                st.session_state.current_step = next_step
                                st.success("Step completed!")
                                # Keep questionnaire in view
                                st.markdown("""
                                <script>
                                function smartScrollToEligibility() {
                                    let attempts = 0;
                                    const maxAttempts = 100; // Max 5 seconds (100 * 50ms)
                                    
                                    function tryScroll() {
                                        const target = document.getElementById('eligibility-section') || 
                                                     document.querySelector('.eligibility-container');
                                        if (target) {
                                            target.scrollIntoView({behavior: 'smooth', block: 'start'});
                                            return true;
                                        }
                                        
                                        attempts++;
                                        if (attempts < maxAttempts) {
                                            setTimeout(tryScroll, 50);
                                        }
                                        return false;
                                    }
                                    
                                    // Start after a brief delay to ensure DOM is ready
                                    setTimeout(tryScroll, 200);
                                }
                                
                                smartScrollToEligibility();
                                </script>
                                """, unsafe_allow_html=True)
                                st.rerun()
                            else:
                                st.error("Failed to evaluate step")
        
        elif step_type == 'select':
            # Select dropdown question
            options = question.get('options', [])
            prompt = question.get('prompt', 'Please select an option:')
            if options:
                selected_option = st.selectbox(
                    prompt,
                    options,
                    key=f"step_{st.session_state.current_step}"
                )
                
                # Only show navigation buttons if not an END step
                if not is_end_step(st.session_state.current_step):
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        if st.button("Back", use_container_width=True):
                            st.info("Back navigation not implemented yet")
                    
                    with col2:
                        if st.button("Next", type="primary", use_container_width=True):
                            # Store answer and evaluate step
                            st.session_state.answers[st.session_state.current_step] = selected_option
                            
                            # Calculate derived values
                            derived_values = eligibility_service.calculate_derived_values(st.session_state.answers)
                            for key, value in derived_values.items():
                                st.session_state.answers[f"derived:{key}"] = value
                            
                            # Evaluate step and move to next
                            next_step = eligibility_service.evaluate_step(
                                flow_config, 
                                st.session_state.current_step, 
                                st.session_state.answers,
                                derived_values
                            )
                            
                            if next_step:
                                st.session_state.current_step = next_step
                                st.success("Step completed!")
                                # Keep questionnaire in view
                                st.markdown("""
                                <script>
                                function smartScrollToEligibility() {
                                    let attempts = 0;
                                    const maxAttempts = 100; // Max 5 seconds (100 * 50ms)
                                    
                                    function tryScroll() {
                                        const target = document.getElementById('eligibility-section') || 
                                                     document.querySelector('.eligibility-container');
                                        if (target) {
                                            target.scrollIntoView({behavior: 'smooth', block: 'start'});
                                            return true;
                                        }
                                        
                                        attempts++;
                                        if (attempts < maxAttempts) {
                                            setTimeout(tryScroll, 50);
                                        }
                                        return false;
                                    }
                                    
                                    // Start after a brief delay to ensure DOM is ready
                                    setTimeout(tryScroll, 200);
                                }
                                
                                smartScrollToEligibility();
                                </script>
                                """, unsafe_allow_html=True)
                                st.rerun()
                            else:
                                st.error("Failed to evaluate step")
        
        elif step_type == 'form':
            # Form question
            fields = question.get('fields', [])
            prompt = question.get('prompt', 'Please fill out the form:')
            st.write(f"**{prompt}**")
            form_data = {}
            
            for field in fields:
                field_name = field.get('name', '')
                field_type = field.get('type', 'text')
                field_label = field.get('label', field_name)
                field_help = field.get('help', '')
                
                if field_type == 'text':
                    form_data[field_name] = st.text_input(field_label, key=f"form_{field_name}", help=field_help)
                elif field_type == 'number':
                    form_data[field_name] = st.number_input(field_label, key=f"form_{field_name}", help=field_help)
                elif field_type == 'date':
                    # Set appropriate date range for birth dates
                    min_date = datetime(1900, 1, 1).date()
                    max_date = datetime.now().date()
                    form_data[field_name] = st.date_input(
                        field_label, 
                        key=f"form_{field_name}", 
                        help=field_help,
                        min_value=min_date,
                        max_value=max_date
                    )
                elif field_type == 'select':
                    options = field.get('options', [])
                    form_data[field_name] = st.selectbox(field_label, options, key=f"form_{field_name}", help=field_help)
            
            # Only show navigation buttons if not an END step
            if not is_end_step(st.session_state.current_step):
                col1, col2 = st.columns([1, 1])
                with col1:
                    if st.button("Back", use_container_width=True):
                        st.info("Back navigation not implemented yet")
                
                with col2:
                    if st.button("Next", type="primary", use_container_width=True):
                        # Store form data and evaluate step
                        st.session_state.answers[st.session_state.current_step] = form_data
                        
                        # Calculate derived values
                        derived_values = eligibility_service.calculate_derived_values(st.session_state.answers)
                        for key, value in derived_values.items():
                            st.session_state.answers[f"derived:{key}"] = value
                        
                        # Evaluate step and move to next
                        next_step = eligibility_service.evaluate_step(
                            flow_config, 
                            st.session_state.current_step, 
                            st.session_state.answers,
                            derived_values
                        )
                        
                        if next_step:
                            st.session_state.current_step = next_step
                            st.success("Form submitted!")
                            # Keep questionnaire in view
                            st.markdown("""
                            <script>
                            function smartScrollToEligibility() {
                                let attempts = 0;
                                const maxAttempts = 100; // Max 5 seconds (100 * 50ms)
                                
                                function tryScroll() {
                                    const target = document.getElementById('eligibility-section') || 
                                                 document.querySelector('.eligibility-container');
                                    if (target) {
                                        target.scrollIntoView({behavior: 'smooth', block: 'start'});
                                        return true;
                                    }
                                    
                                    attempts++;
                                    if (attempts < maxAttempts) {
                                        setTimeout(tryScroll, 50);
                                    }
                                    return false;
                                }
                                
                                // Start after a brief delay to ensure DOM is ready
                                setTimeout(tryScroll, 200);
                            }
                            
                            smartScrollToEligibility();
                            </script>
                            """, unsafe_allow_html=True)
                            st.rerun()
                        else:
                            st.error("Failed to evaluate form")
        
        elif step_type == 'text':
            # Text/information step
            prompt = question.get('prompt', '')
            if prompt:
                st.markdown(prompt)
            
            # Only show navigation buttons if not an END step
            if not is_end_step(st.session_state.current_step):
                col1, col2 = st.columns([1, 1])
                with col1:
                    if st.button("Back", use_container_width=True):
                        st.info("Back navigation not implemented yet")
                
                with col2:
                    if st.button("Next", type="primary", use_container_width=True):
                        # Calculate derived values
                        derived_values = eligibility_service.calculate_derived_values(st.session_state.answers)
                        for key, value in derived_values.items():
                            st.session_state.answers[f"derived:{key}"] = value
                        
                        # Auto-advance for text steps
                        next_step = eligibility_service.evaluate_step(
                            flow_config, 
                            st.session_state.current_step, 
                            st.session_state.answers,
                            derived_values
                        )
                        
                        if next_step:
                            st.session_state.current_step = next_step
                            st.success("Step completed!")
                            # Add scroll management
                            st.markdown("""
                            <script>
                            setTimeout(function() {
                                const eligibilitySection = document.getElementById('eligibility-section');
                                if (eligibilitySection) {
                                    eligibilitySection.scrollIntoView({behavior: 'smooth', block: 'start'});
                                }
                            }, 200);
                            </script>
                            """, unsafe_allow_html=True)
                            st.rerun()
                        else:
                            st.error("Failed to evaluate step")
            
            # Show final actions for END steps
            if is_end_step(st.session_state.current_step):
                st.markdown("---")
                st.subheader("Eligibility Decision Complete")
                
                # Show interaction status
                if st.session_state.session_interactions:
                    interaction_count = len(st.session_state.session_interactions)
                    st.info(f"{interaction_count} interaction(s) ready to record to warehouse")
                else:
                    st.info("No interactions recorded yet")
                
                # Three-column layout for final actions
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button("Reason with AI", type="primary", use_container_width=True):
                        # Show enhanced loading indicator with realistic expectations
                        with st.spinner("Agent Bricks analyzing complete eligibility case... (typically 30-60 seconds)"):
                            # Display progress info
                            progress_placeholder = st.empty()
                            progress_placeholder.info("Reviewing all answers and policy requirements...")
                            
                            # Generate comprehensive reasoning with AI
                            generate_final_reasoning()
                            
                            # Clear progress info
                            progress_placeholder.empty()
                
                with col2:
                    if st.button("Record Interaction", use_container_width=True, 
                                help="Save all interactions and decisions to warehouse"):
                        if st.session_state.session_interactions:
                            with st.spinner("Recording interactions to warehouse..."):
                                success = record_interactions_to_warehouse()
                                if success:
                                    # Clear recorded interactions
                                    st.session_state.session_interactions = []
                        else:
                            st.info("No interactions to record yet. Chat with AI or complete eligibility reasoning first.")
                
                with col3:
                    if st.button("Start New Interview", use_container_width=True):
                        st.session_state.current_step = None
                        st.session_state.answers = {}
                        st.session_state.eligibility_flow = None
                        st.session_state.current_reasoning = None
                        st.session_state.final_reasoning = None
                        # Clear interactions for new session
                        st.session_state.session_interactions = []
                        st.session_state.session_start_time = datetime.now()
                        st.success("New interview started!")
                        st.rerun()
                
                # Show final reasoning if available
                if st.session_state.get('final_reasoning'):
                    st.markdown("---")
                    st.markdown("### AI Policy Analysis & Next Steps")
                    st.markdown(f"""
                    <div class="ai-reasoning-panel">
                        <div class="reasoning-content">
                            {st.session_state.final_reasoning}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        
        # Show progress
        if st.session_state.answers:
            st.markdown("---")
            st.write("**Interview Progress:**")
            for key, value in st.session_state.answers.items():
                if not key.startswith('derived:'):
                    st.write(f"• {key}: {value}")
    
    except Exception as e:
        st.error(f"Error rendering eligibility flow: {str(e)}")

def search_customer(search_type: str, search_value: str):
    """Search for customer in Databricks tables"""
    try:
        # Initialize CustomerService with Databricks configuration
        customer_service = CustomerService(
            catalog_name=DATABRICKS_CONFIG["catalog_name"],
            schema_name=DATABRICKS_CONFIG["schema_name"],
            table_name=DATABRICKS_CONFIG["table_name"]
        )
        
        # Update column mapping if needed
        customer_service.column_mapping.update(COLUMN_MAPPING)
        
        customer = customer_service.search_customer(search_type, search_value)
        
        if customer:
            st.session_state.current_customer = customer
            
            # Reset session interactions for new member
            st.session_state.session_interactions = []
            st.session_state.session_start_time = datetime.now()
            
            st.success(f"Member found: {customer.get('name', 'Unknown')}")
            st.rerun()
        else:
            st.error("Member not found. Please check your search criteria.")
            
    except Exception as e:
        st.error(f"Error searching member: {str(e)}")
        # For demo purposes, use sample data
        st.session_state.current_customer = get_sample_customer()
        
        # Reset session interactions for new member
        st.session_state.session_interactions = []
        st.session_state.session_start_time = datetime.now()
        
        st.success("Using sample member data for demo")
        st.rerun()


def get_sample_customer(name="John Smith"):
    """Get sample customer data for demo"""
    sample_data = {
        "John Smith": {
            "name": "John Smith",
            "member_id": "MEM123456789",
            "dob": "1985-03-15",
            "age": "39",
            "gender": "Male",
            "phone": "(555) 123-4567",
            "email": "john.smith@email.com",
            "address": "123 Main St",
            "city": "Baton Rouge",
            "state": "LA",
            "plan_type": "Medicaid Expansion",
            "plan_name": "Louisiana Medicaid",
            "effective_date": "2024-01-01",
            "monthly_premium": "0",
            "annual_income": "25000",
            "household_size": "2",
            "coverage_status": "Active",
            "last_update": "2024-12-15",
            "next_renewal": "2025-01-01"
        },
        "Jane Doe": {
            "name": "Jane Doe",
            "member_id": "MEM987654321",
            "dob": "1992-07-22",
            "age": "32",
            "gender": "Female",
            "phone": "(555) 987-6543",
            "email": "jane.doe@email.com",
            "address": "456 Oak Ave",
            "city": "New Orleans",
            "state": "LA",
            "plan_type": "Pregnancy Medicaid",
            "plan_name": "Louisiana Medicaid",
            "effective_date": "2024-11-01",
            "monthly_premium": "0",
            "annual_income": "18000",
            "household_size": "1",
            "coverage_status": "Active",
            "last_update": "2024-12-10",
            "next_renewal": "2025-02-01"
        },
        "Mike Johnson": {
            "name": "Mike Johnson",
            "member_id": "MEM456789123",
            "dob": "1978-11-08",
            "age": "46",
            "gender": "Male",
            "phone": "(555) 456-7890",
            "email": "mike.johnson@email.com",
            "address": "789 Pine St",
            "city": "Shreveport",
            "state": "LA",
            "plan_type": "ABD Medicaid",
            "plan_name": "Louisiana Medicaid",
            "effective_date": "2024-10-15",
            "monthly_premium": "0",
            "annual_income": "12000",
            "household_size": "1",
            "coverage_status": "Pending",
            "last_update": "2024-12-05",
            "next_renewal": "2025-01-15"
        }
    }
    
    return sample_data.get(name, sample_data["John Smith"])

def test_database_connection():
    """Test connection to Databricks table"""
    try:
        st.info("🧪 Testing Databricks connection...")
        
        # Initialize CustomerService to test connection
        customer_service = CustomerService(
            catalog_name=DATABRICKS_CONFIG["catalog_name"],
            schema_name=DATABRICKS_CONFIG["schema_name"],
            table_name=DATABRICKS_CONFIG["table_name"]
        )
        
        # Check connection type and results
        if customer_service.connection_type == "sql":
            st.success("Connection test completed successfully using SQL warehouse!")
            st.info("Check the connection status messages above for detailed results")
        elif customer_service.connection_type == "pyspark":
            st.success("Connection test completed successfully using PySpark!")
            st.info("Check the connection status messages above for detailed results")
        else:
            st.warning("No database connection available - using sample data")
            st.info("**For Databricks Apps:** Make sure you have:")
            st.info("• SQL warehouse or compute cluster configured")
            st.info("• Proper table permissions")
            st.info("• Correct catalog/schema/table names")
            
    except Exception as e:
        st.error(f"Connection test failed with error: {str(e)}")
        st.info("Possible causes:")
        st.info("• Table permissions issue")
        st.info("• Incorrect catalog/schema/table configuration")
        st.info("• SQL warehouse not configured in Databricks Apps")
        st.info("• Missing databricks-sql-connector dependency")

def export_chat_history():
    """Export chat history to text file"""
    if not st.session_state.ai_chat_history:
        st.warning("No chat history to export.")
        return
    
    # Create export content
    customer = st.session_state.current_customer or {"name": "Unknown", "member_id": "N/A"}
    export_content = f"Chat History for {customer.get('name', 'Unknown')} ({customer.get('member_id', 'N/A')})\n"
    export_content += f"Export Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    export_content += "=" * 50 + "\n\n"
    
    for message in st.session_state.ai_chat_history:
        role = "CSR" if message["role"] == "user" else "AI Assistant"
        export_content += f"[{message.get('timestamp', 'N/A')}] {role}: {message['content']}\n\n"
    
    # Create download button
    st.download_button(
        label="Download Chat History",
        data=export_content,
        file_name=f"chat_history_{customer.get('member_id', 'unknown')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        mime="text/plain"
    )

if __name__ == "__main__":
    main()
