import streamlit as st
import pandas as pd
from datetime import datetime
from services.customer_service import CustomerService

def render_customer_profile():
    """Render the customer profile section"""
    st.header("Customer Profile")
    
    # Customer search section
    st.subheader("Customer Search")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        search_type = st.selectbox(
            "Search By",
            ["Member ID", "SSN", "Name", "Phone Number"]
        )
        
        if search_type == "Member ID":
            search_value = st.text_input("Enter Member ID", placeholder="e.g., MEM123456789")
        elif search_type == "SSN":
            search_value = st.text_input("Enter SSN", placeholder="e.g., 123-45-6789")
        elif search_type == "Name":
            search_value = st.text_input("Enter Name", placeholder="e.g., John Smith")
        else:  # Phone Number
            search_value = st.text_input("Enter Phone Number", placeholder="e.g., (555) 123-4567")
    
    with col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        if st.button("Search Customer", type="primary", use_container_width=True):
            if search_value:
                search_customer(search_type, search_value)
            else:
                st.error("Please enter a search value")
    
    # Display customer information if found
    if st.session_state.current_customer:
        display_customer_details()
    else:
        # Show sample customer data for demo
        show_sample_customers()

def search_customer(search_type: str, search_value: str):
    """Search for customer in Databricks tables"""
    try:
        customer_service = CustomerService()
        customer = customer_service.search_customer(search_type, search_value)
        
        if customer:
            st.session_state.current_customer = customer
            st.success(f"Customer found: {customer.get('name', 'Unknown')}")
            st.rerun()
        else:
            st.error("Customer not found. Please check your search criteria.")
            
    except Exception as e:
        st.error(f"Error searching customer: {str(e)}")
        # For demo purposes, use sample data
        st.session_state.current_customer = get_sample_customer()
        st.success("Using sample customer data for demo")
        st.rerun()

def display_customer_details():
    """Display detailed customer information"""
    customer = st.session_state.current_customer
    
    st.markdown("---")
    st.subheader("Customer Details")
    
    # Basic Information
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Basic Information**")
        st.write(f"**Name:** {customer.get('name', 'N/A')}")
        st.write(f"**Member ID:** {customer.get('member_id', 'N/A')}")
        st.write(f"**DOB:** {customer.get('dob', 'N/A')}")
        st.write(f"**Age:** {customer.get('age', 'N/A')}")
        st.write(f"**Gender:** {customer.get('gender', 'N/A')}")
    
    with col2:
        st.markdown("**Contact Information**")
        st.write(f"**Phone:** {customer.get('phone', 'N/A')}")
        st.write(f"**Email:** {customer.get('email', 'N/A')}")
        st.write(f"**Address:** {customer.get('address', 'N/A')}")
        st.write(f"**City:** {customer.get('city', 'N/A')}")
        st.write(f"**State:** {customer.get('state', 'N/A')}")
    
    # Coverage Information
    st.markdown("---")
    st.subheader("Coverage Information")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Current Coverage**")
        st.write(f"**Plan Type:** {customer.get('plan_type', 'N/A')}")
        st.write(f"**Plan Name:** {customer.get('plan_name', 'N/A')}")
        st.write(f"**Effective Date:** {customer.get('effective_date', 'N/A')}")
    
    with col2:
        st.markdown("**Financial Information**")
        st.write(f"**Monthly Premium:** ${customer.get('monthly_premium', 'N/A')}")
        st.write(f"**Annual Income:** ${customer.get('annual_income', 'N/A')}")
        st.write(f"**Household Size:** {customer.get('household_size', 'N/A')}")
    
    with col3:
        st.markdown("**Status Information**")
        st.write(f"**Coverage Status:** {customer.get('coverage_status', 'N/A')}")
        st.write(f"**Last Update:** {customer.get('last_update', 'N/A')}")
        st.write(f"**Next Renewal:** {customer.get('next_renewal', 'N/A')}")
    
    # Action buttons
    st.markdown("---")
    st.subheader("Quick Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("Start AI Chat", use_container_width=True):
            st.session_state.ai_chat_history = []
            st.success("AI Assistant ready for this customer!")
    
    with col2:
        if st.button("Check Eligibility", use_container_width=True):
            st.session_state.current_step = "start"
            st.success("Eligibility Navigator ready!")
    
    with col3:
        if st.button("Update Profile", use_container_width=True):
            st.info("Profile update feature coming soon!")
    
    with col4:
        if st.button("View History", use_container_width=True):
            st.info("Customer history feature coming soon!")

def show_sample_customers():
    """Show sample customers for demo purposes"""
    st.markdown("---")
    st.subheader("Sample Customers (Demo)")
    
    sample_customers = [
        {
            "name": "John Smith",
            "member_id": "MEM123456789",
            "dob": "1985-03-15",
            "phone": "(555) 123-4567",
            "status": "Active"
        },
        {
            "name": "Jane Doe", 
            "member_id": "MEM987654321",
            "dob": "1992-07-22",
            "phone": "(555) 987-6543",
            "status": "Active"
        },
        {
            "name": "Mike Johnson",
            "member_id": "MEM456789123",
            "dob": "1978-11-08",
            "phone": "(555) 456-7890",
            "status": "Pending"
        }
    ]
    
    for i, customer in enumerate(sample_customers):
        with st.expander(f"{customer['name']} - {customer['member_id']}"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Member ID:** {customer['member_id']}")
                st.write(f"**DOB:** {customer['dob']}")
            with col2:
                st.write(f"**Phone:** {customer['phone']}")
                st.write(f"**Status:** {customer['status']}")
            
            if st.button(f"Select {customer['name']}", key=f"select_{i}"):
                st.session_state.current_customer = get_sample_customer(customer['name'])
                st.success(f"Selected {customer['name']}")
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
