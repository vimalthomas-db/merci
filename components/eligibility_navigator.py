import streamlit as st
import yaml
from datetime import datetime
from services.eligibility_service import EligibilityService

def render_eligibility_navigator():
    """Render the eligibility navigator for CSR-guided interviews"""
    # Check if customer is selected
    if not st.session_state.current_customer:
        st.warning("Please select a member first.")
        return
    
    customer = st.session_state.current_customer
    st.info(f"Eligibility interview for: **{customer.get('name', 'Unknown')}** (Member ID: {customer.get('member_id', 'N/A')})")
    
    # Program selection
    st.subheader("Select Medicaid Program")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Current Medicaid Program", use_container_width=True, type="primary"):
            st.session_state.eligibility_flow = "current"
            st.session_state.current_step = "start"
            st.session_state.answers = {}
            st.success("Current Medicaid Program selected!")
            st.rerun()
    
    with col2:
        if st.button("Future Medicaid Program", use_container_width=True, type="secondary"):
            st.session_state.eligibility_flow = "future"
            st.session_state.current_step = "start"
            st.session_state.answers = {}
            st.success("Future Medicaid Program selected!")
            st.rerun()
    
    # Eligibility flow
    if st.session_state.eligibility_flow and st.session_state.current_step:
        render_eligibility_flow()
    
    # Interview controls
    if st.session_state.answers or st.session_state.current_step:
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("Start New Interview"):
                st.session_state.current_step = None
                st.session_state.answers = {}
                st.session_state.eligibility_flow = None
                st.success("New interview started!")
                st.rerun()
        
        with col2:
            if st.button("Save Progress"):
                save_interview_progress()
        
        with col3:
            if st.button("View Results"):
                show_interview_results()
        
        # Interview progress
        if st.session_state.answers:
            st.markdown("---")
            st.subheader("Interview Progress")
            
            total_questions = len(st.session_state.answers)
            st.write(f"**Questions Answered:** {total_questions}")
            
            if st.session_state.current_step:
                st.write(f"**Current Step:** {st.session_state.current_step}")
            
            # Show answered questions
            st.write("**Answered Questions:**")
            for key, value in st.session_state.answers.items():
                if not key.startswith('derived:'):
                    st.write(f"• {key}: {value}")

def render_eligibility_flow():
    """Render the eligibility flow questions"""
    try:
        eligibility_service = EligibilityService()
        flow_data = eligibility_service.get_flow(st.session_state.eligibility_flow)
        
        if not flow_data:
            st.error("Could not load eligibility flow. Please try again.")
            return
        
        # Get current step
        current_step = eligibility_service.get_current_step(flow_data, st.session_state.current_step)
        
        if not current_step:
            st.error("Invalid step in eligibility flow.")
            return
        
        # Display step information
        st.markdown("---")
        st.subheader(f"Step: {current_step.get('title', 'Question')}")
        
        if current_step.get('description'):
            st.write(current_step['description'])
        
        # Show derived values and calculations
        show_derived_values()
        
        # Render question based on type
        question_type = current_step.get('question', {}).get('type', 'text')
        
        if question_type == 'radio':
            render_radio_question(current_step)
        elif question_type == 'form':
            render_form_question(current_step)
        elif question_type == 'text':
            render_text_step(current_step)
        else:
            st.error(f"Unknown question type: {question_type}")
        
        # Navigation buttons
        render_navigation_buttons(current_step)
        
    except Exception as e:
        st.error(f"Error rendering eligibility flow: {str(e)}")

def render_radio_question(step):
    """Render radio button question"""
    question = step.get('question', {})
    options = question.get('options', [])
    
    if not options:
        st.error("No options provided for radio question.")
        return
    
    # Display question
    st.write(f"**{question.get('prompt', 'Please select an option:')}**")
    
    # Radio buttons
    selected_option = st.radio(
        "Select your answer:",
        options,
        key=f"radio_{step['id']}"
    )
    
    # Store answer
    st.session_state.answers[step['id']] = selected_option

def render_form_question(step):
    """Render form question with multiple fields"""
    question = step.get('question', {})
    fields = question.get('fields', [])
    
    if not fields:
        st.error("No fields provided for form question.")
        return
    
    st.write(f"**{question.get('prompt', 'Please fill out the form:')}**")
    
    # Render form fields
    form_data = {}
    
    for field in fields:
        field_type = field.get('type', 'text')
        field_name = field.get('name', '')
        field_label = field.get('label', field_name)
        field_required = field.get('required', False)
        
        if field_type == 'text':
            value = st.text_input(
                f"{field_label}{' *' if field_required else ''}",
                key=f"form_{step['id']}_{field_name}",
                help=field.get('help', '')
            )
        elif field_type == 'number':
            value = st.number_input(
                f"{field_label}{' *' if field_required else ''}",
                key=f"form_{step['id']}_{field_name}",
                help=field.get('help', '')
            )
        elif field_type == 'date':
            value = st.date_input(
                f"{field_label}{' *' if field_required else ''}",
                key=f"form_{step['id']}_{field_name}",
                help=field.get('help', '')
            )
        elif field_type == 'select':
            options = field.get('options', [])
            value = st.selectbox(
                f"{field_label}{' *' if field_required else ''}",
                options,
                key=f"form_{step['id']}_{field_name}",
                help=field.get('help', '')
            )
        else:
            st.error(f"Unknown field type: {field_type}")
            continue
        
        form_data[field_name] = value
    
    # Store form data
    st.session_state.answers[step['id']] = form_data

def render_text_step(step):
    """Render text step (information display)"""
    question = step.get('question', {})
    prompt = question.get('prompt', '')
    
    if prompt:
        st.markdown(prompt)
    
    # Auto-advance text steps
    if step.get('auto_advance', True):
        st.info("This step will auto-advance...")
        
        # Simulate auto-advance
        if st.button("Continue", key=f"continue_{step['id']}"):
            advance_to_next_step(step)

def render_navigation_buttons(step):
    """Render navigation buttons"""
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("Back", key=f"back_{step['id']}"):
            go_back()
    
    with col2:
        if step.get('question', {}).get('type') != 'text':
            if st.button("Next", key=f"next_{step['id']}", type="primary"):
                advance_to_next_step(step)
    
    with col3:
        if st.button("Home", key=f"home_{step['id']}"):
            st.session_state.current_step = None
            st.session_state.eligibility_flow = None
            st.rerun()

def advance_to_next_step(current_step):
    """Advance to the next step in the flow"""
    try:
        eligibility_service = EligibilityService()
        flow_data = eligibility_service.get_flow(st.session_state.eligibility_flow)
        
        if not flow_data:
            st.error("Could not load flow data.")
            return
        
        # Calculate derived values
        derived_values = eligibility_service.calculate_derived_values(st.session_state.answers)
        
        # Store derived values in session state
        for key, value in derived_values.items():
            st.session_state.answers[f"derived:{key}"] = value
        
        # Evaluate next step
        next_step = eligibility_service.evaluate_step(
            flow_data,
            current_step['id'],
            st.session_state.answers,
            derived_values
        )
        
        if next_step:
            st.session_state.current_step = next_step
            st.success("Advanced to next step!")
            st.rerun()
        else:
            st.success("Eligibility determination complete!")
            show_eligibility_results()
            
    except Exception as e:
        st.error(f"Error advancing to next step: {str(e)}")

def go_back():
    """Go back to previous step"""
    # Simple implementation - could be enhanced with step history
    st.info("Back functionality - implement step history for full functionality")
    st.session_state.current_step = "start"
    st.rerun()

def save_interview_progress():
    """Save interview progress"""
    if not st.session_state.answers:
        st.warning("No interview progress to save.")
        return
    
    # Create progress summary
    customer = st.session_state.current_customer
    progress_data = {
        "customer": customer.get('member_id', 'Unknown'),
        "flow": st.session_state.eligibility_flow,
        "current_step": st.session_state.current_step,
        "answers": st.session_state.answers,
        "timestamp": datetime.now().isoformat()
    }
    
    st.success("Interview progress saved!")
    st.json(progress_data)

def show_interview_results():
    """Show interview results"""
    if not st.session_state.answers:
        st.warning("No interview results to show.")
        return
    
    st.subheader("Interview Results")
    
    # Display answers
    st.write("**Interview Answers:**")
    for key, value in st.session_state.answers.items():
        if not key.startswith('derived:'):
            st.write(f"• **{key}:** {value}")
    
    # Show derived values
    derived_values = {k: v for k, v in st.session_state.answers.items() if k.startswith('derived:')}
    if derived_values:
        st.write("**Calculated Values:**")
        for key, value in derived_values.items():
            st.write(f"• **{key.replace('derived:', '')}:** {value}")

def show_derived_values():
    """Show calculated derived values and reasoning"""
    derived_values = {k: v for k, v in st.session_state.answers.items() if k.startswith('derived:')}
    
    if derived_values:
        with st.expander("Calculations & Reasoning", expanded=True):
            st.markdown("**Calculated Values:**")
            
            # Show age calculation
            if 'derived:age' in derived_values:
                age = derived_values['derived:age']
                st.write(f"• **Calculated Age:** {age} years old")
            
            # Show FPL calculation
            if 'derived:fpl_percentage' in derived_values:
                fpl_percentage = derived_values['derived:fpl_percentage']
                fpl_base = derived_values.get('derived:fpl_base_monthly', 0)
                st.write(f"• **FPL Percentage:** {fpl_percentage:.1f}%")
                st.write(f"• **FPL Base (monthly):** ${fpl_base:,.2f}")
            
            # Show personal info summary
            initial_details = st.session_state.answers.get('InitialDetails', {})
            if initial_details:
                st.markdown("**Personal Information:**")
                if 'monthly_income' in initial_details:
                    st.write(f"• **Monthly Income:** ${initial_details['monthly_income']:,.2f}")
                if 'household_size' in initial_details:
                    st.write(f"• **Household Size:** {initial_details['household_size']}")
                if 'pregnant' in initial_details:
                    st.write(f"• **Pregnant:** {initial_details['pregnant']}")
                if 'disabled' in initial_details:
                    st.write(f"• **Disabled:** {initial_details['disabled']}")
            
            # Show current routing logic
            if st.session_state.current_step:
                st.markdown("**Current Step:**")
                st.write(f"• **Step ID:** {st.session_state.current_step}")
                
                # Show recent answers
                recent_answers = {k: v for k, v in st.session_state.answers.items() 
                               if not k.startswith('derived:') and k != 'InitialDetails'}
                if recent_answers:
                    st.markdown("**Recent Answers:**")
                    for key, value in recent_answers.items():
                        st.write(f"• **{key}:** {value}")

def show_eligibility_results():
    """Show final eligibility results"""
    st.markdown("---")
    st.subheader("Eligibility Results")
    
    # This would integrate with the actual eligibility determination logic
    st.success("Eligibility determination complete!")
    st.info("Results will be displayed here based on the eligibility flow logic.")
    
    # Reset for new interview
    if st.button("Start New Interview"):
        st.session_state.current_step = None
        st.session_state.answers = {}
        st.session_state.eligibility_flow = None
        st.rerun()
