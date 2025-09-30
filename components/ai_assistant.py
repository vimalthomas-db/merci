import streamlit as st
from datetime import datetime
from services.ai_service import AIService

def render_ai_assistant():
    """Render the AI assistant chat interface"""
    st.header("AI Assistant")
    
    # Check if customer is selected
    if not st.session_state.current_customer:
        st.warning("Please select a member first from the Member Services section.")
        return
    
    # Display current customer context
    customer = st.session_state.current_customer
    st.info(f"AI Assistant for: **{customer.get('name', 'Unknown')}** (Member ID: {customer.get('member_id', 'N/A')})")
    
    # Chat interface
    st.markdown("---")
    
    # Display chat history
    if st.session_state.ai_chat_history:
        st.subheader("Current Conversation")
        
        for message in st.session_state.ai_chat_history:
            with st.chat_message(message["role"]):
                st.write(message["content"])
                if "timestamp" in message:
                    st.caption(f"*{message['timestamp']}*")
    else:
        st.subheader("Start a Conversation")
        st.write("Ask the AI assistant any questions about Medicaid eligibility, coverage, or general inquiries.")
    
    # Chat input
    st.markdown("---")
    
    # User input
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
        
        # Get AI response
        with st.spinner("AI Assistant is thinking..."):
            try:
                ai_service = AIService()
                ai_response = ai_service.get_response(user_input, customer)
                
                # Add AI response to history
                ai_message = {
                    "role": "assistant",
                    "content": ai_response,
                    "timestamp": datetime.now().strftime("%H:%M:%S")
                }
                st.session_state.ai_chat_history.append(ai_message)
                
                # Display AI response
                with st.chat_message("assistant"):
                    st.write(ai_response)
                    st.caption(f"*{ai_message['timestamp']}*")
                
            except Exception as e:
                error_message = f"Error getting AI response: {str(e)}"
                st.error(error_message)
                
                # Add error to history
                error_msg = {
                    "role": "assistant",
                    "content": error_message,
                    "timestamp": datetime.now().strftime("%H:%M:%S")
                }
                st.session_state.ai_chat_history.append(error_msg)
    
    
    # Chat controls
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.ai_chat_history = []
            st.success("Chat cleared!")
            st.rerun()
    
    with col2:
        if st.button("Export Chat", use_container_width=True):
            export_chat_history()
    
    with col3:
        if st.button("View History", use_container_width=True):
            st.info("Go to Conversation History section to view all conversations.")

def export_chat_history():
    """Export chat history to text file"""
    if not st.session_state.ai_chat_history:
        st.warning("No chat history to export.")
        return
    
    # Create export content
    customer = st.session_state.current_customer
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
