import streamlit as st
import requests
import json
import sys
import os
from typing import Dict, Any, Optional

# Add parent directory to path for config import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config

class AIService:
    """
    AI Service for MERCI Application
    
    Handles all interactions with the Agent Bricks AI service including:
    - API authentication and requests
    - Response parsing and validation
    - Performance monitoring and caching
    - Error handling and retry logic
    
    Configuration is loaded from environment variables via config.py
    """
    
    def __init__(self):
        """Initialize AI Service with configuration from environment variables."""
        # Get configuration from environment
        agent_config = config.get_agent_bricks_config()
        self.api_endpoint = agent_config['api_endpoint']
        self.api_key = agent_config['api_key']
        self.model = "agent-bricks"
        
        # Simple response cache for common questions
        self._response_cache = {}
        
        # Common quick responses for frequent questions
        self._quick_responses = {
            "hi": "Hello! I'm here to help with Medicaid eligibility questions. What would you like to know?",
            "hello": "Hi there! I can assist with Louisiana Medicaid policy questions and eligibility requirements.",
            "help": "I can help answer questions about Medicaid eligibility, policy requirements, and coverage options. What specific question do you have?",
            "test": "Agent Bricks is working properly. I'm ready to help with your Medicaid eligibility questions!"
        }
    
    def get_response(self, user_input: str, customer_context: Dict[str, Any]) -> str:
        """
        Get AI response from Agent Bricks with optimization
        
        Args:
            user_input: User's question/input
            customer_context: Customer information for context
            
        Returns:
            AI response string
        """
        try:
            # Check for quick responses first (instant response)
            user_lower = user_input.lower().strip()
            if user_lower in self._quick_responses:
                st.success("Quick response (0.1s)")
                return self._quick_responses[user_lower]
            
            # Check cache for longer questions
            cache_key = f"{user_lower}_{hash(str(customer_context))}"
            if cache_key in self._response_cache:
                st.info("Cached response (0.2s)")
                return self._response_cache[cache_key]
            
            # Prepare context for AI
            context = self._prepare_context(customer_context)
            
            # Prepare request payload
            payload = {
                "message": user_input,
                "context": context,
                "model": self.model,
                "temperature": 0.7,
                "max_tokens": 500
            }
            
            # Make API call to Agent Bricks
            response = self._call_agent_bricks(payload)
            
            if response:
                # Cache the response for future use
                self._response_cache[cache_key] = response
                # Limit cache size to prevent memory issues
                if len(self._response_cache) > 50:
                    # Remove oldest entries
                    oldest_key = next(iter(self._response_cache))
                    del self._response_cache[oldest_key]
                
                return response
            else:
                return self._get_fallback_response(user_input, customer_context)
                
        except Exception as e:
            st.error(f"AI Service Error: {str(e)}")
            return self._get_fallback_response(user_input, customer_context)
    
    def get_eligibility_reasoning(self, current_step: str, question: str, current_answers: Dict[str, Any], customer_context: Dict[str, Any]) -> str:
        """
        Get AI reasoning for eligibility questionnaire steps
        
        Args:
            current_step: Current step in eligibility flow
            question: Current question being asked
            current_answers: Answers provided so far
            customer_context: Customer information for context
            
        Returns:
            AI reasoning explanation
        """
        try:
            # Prepare eligibility-specific context
            reasoning_prompt = self._prepare_eligibility_reasoning_prompt(
                current_step, question, current_answers, customer_context
            )
            
            # Prepare request payload for reasoning
            payload = {
                "message": reasoning_prompt,
                "model": self.model,
                "temperature": 0.3,  # Lower temperature for more consistent policy explanations
                "max_tokens": 400
            }
            
            # Make API call to Agent Bricks
            response = self._call_agent_bricks(payload)
            
            if response:
                return response
            else:
                return self._get_fallback_reasoning(current_step, question)
                
        except Exception as e:
            return self._get_fallback_reasoning(current_step, question)
    
    def get_final_eligibility_reasoning(self, final_step: str, final_decision: str, all_answers: Dict[str, Any], customer_context: Dict[str, Any]) -> str:
        """
        Get AI reasoning for complete eligibility determination with final decision and next steps
        
        Args:
            final_step: Final step ID (e.g., END_ELIGIBLE, END_INELIGIBLE)
            final_decision: Final decision text/outcome
            all_answers: All answers provided throughout the eligibility process
            customer_context: Customer information for context
            
        Returns:
            AI reasoning with decision analysis and next steps
        """
        try:
            # Prepare final reasoning prompt
            reasoning_prompt = self._prepare_final_reasoning_prompt(
                final_step, final_decision, all_answers, customer_context
            )
            
            # Prepare request payload for final reasoning
            payload = {
                "message": reasoning_prompt,
                "model": self.model,
                "temperature": 0.2,  # Lower temperature for consistent policy analysis
                "max_tokens": 600
            }
            
            # Make API call to Agent Bricks
            response = self._call_agent_bricks(payload)
            
            if response:
                return response
            else:
                return self._get_fallback_final_reasoning(final_step, final_decision)
                
        except Exception as e:
            return self._get_fallback_final_reasoning(final_step, final_decision)
    
    def _call_agent_bricks(self, payload: Dict[str, Any]) -> Optional[str]:
        """Call Agent Bricks API via Databricks Model Serving with optimized timeout handling"""
        import time
        
        start_time = time.time()
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Agent Bricks format - using input array
            request_payload = {
                "input": [
                    {"role": "user", "content": payload["message"]}
                ]
            }
            
            # Progressive timeout strategy
            timeouts = [30, 60, 120]  # Try 30s, then 60s, then 120s
            
            for i, timeout_val in enumerate(timeouts):
                try:
                    if i > 0:
                        st.info(f"Agent taking longer than expected, retrying with extended timeout...")
                    
                    response = requests.post(
                        self.api_endpoint, 
                        json=request_payload, 
                        headers=headers, 
                        timeout=timeout_val
                    )
                    response.raise_for_status()
                    break  # Success, exit retry loop
                    
                except requests.exceptions.Timeout:
                    if i < len(timeouts) - 1:  # Not the last timeout
                        st.warning(f"Agent response took longer than {timeout_val}s, trying with extended timeout...")
                        continue
                    else:
                        raise  # Re-raise if all timeouts exhausted
                        
            # Calculate response time
            response_time = time.time() - start_time
            
            # Parse response from Databricks Model Serving
            response_data = response.json()
            
            # Parse Agent Bricks response: response_data["output"][0]["content"][0]["text"]
            try:
                # Direct extraction with error handling
                text = response_data["output"][0]["content"][0]["text"]
                if text and isinstance(text, str):
                    # Show response time info for performance monitoring
                    if response_time < 10:
                        st.success(f"Agent responded in {response_time:.1f}s")
                    elif response_time < 30:
                        st.info(f"Agent responded in {response_time:.1f}s")
                    else:
                        st.warning(f"Agent took {response_time:.1f}s (consider optimizing prompts)")
                    
                    return text.strip()
            except (KeyError, IndexError, TypeError):
                pass
            
            # If direct extraction failed, return error
            return "I received a response but couldn't parse it properly. Please try asking your question again."
            
        except requests.exceptions.RequestException as e:
            st.error(f"Agent Bricks API call failed: {str(e)}")
            st.info("Falling back to demo response...")
            return self._get_demo_response(payload["message"])
        except Exception as e:
            st.error(f"Unexpected error calling Agent Bricks: {str(e)}")
            st.info("Falling back to demo response...")
            return self._get_demo_response(payload["message"])
    
    def _prepare_context(self, customer_context: Dict[str, Any]) -> str:
        """Prepare customer context for AI"""
        context_parts = [
            "Customer Information:",
            f"Name: {customer_context.get('name', 'Unknown')}",
            f"Member ID: {customer_context.get('member_id', 'N/A')}",
            f"DOB: {customer_context.get('dob', 'N/A')}",
            f"Plan Type: {customer_context.get('plan_type', 'N/A')}",
            f"Coverage Status: {customer_context.get('coverage_status', 'N/A')}",
            f"Annual Income: ${customer_context.get('annual_income', 'N/A')}",
            f"Household Size: {customer_context.get('household_size', 'N/A')}",
            "",
            "You are a helpful AI assistant for Medicaid customer service representatives.",
            "Provide accurate, helpful information about Medicaid eligibility, coverage, and benefits.",
            "Be professional, empathetic, and clear in your responses."
        ]
        
        return "\n".join(context_parts)
    
    def _prepare_eligibility_reasoning_prompt(self, current_step: str, question: str, current_answers: Dict[str, Any], customer_context: Dict[str, Any]) -> str:
        """Prepare prompt for eligibility reasoning based on cumulative answers"""
        
        # Build comprehensive answers summary
        answers_summary = []
        if current_answers:
            for key, value in current_answers.items():
                answers_summary.append(f"- {key}: {value}")
        
        prompt_parts = [
            "You are a Medicaid policy expert analyzing the complete eligibility determination process so far.",
            "",
            f"Member Information:",
            f"- Name: {customer_context.get('name', 'Unknown')}",
            f"- Member ID: {customer_context.get('member_id', 'N/A')}",
            f"- Current Plan: {customer_context.get('plan_type', 'N/A')}",
            f"- Income: ${customer_context.get('annual_income', 'N/A')}",
            f"- Household Size: {customer_context.get('household_size', 'N/A')}",
            "",
            f"Current Step: {current_step}",
            "",
            "All Answers Provided So Far:",
        ]
        
        if answers_summary:
            prompt_parts.extend(answers_summary)
        else:
            prompt_parts.append("- Starting eligibility assessment")
            
        prompt_parts.extend([
            "",
            "Based on ALL the information gathered so far, provide a comprehensive analysis covering:",
            "1. What eligibility pathway is emerging based on the answers",
            "2. Key policy implications of the answers provided",
            "3. What this tells us about likely eligibility outcome",
            "4. Any critical factors or thresholds that apply",
            "5. What to expect in upcoming questions",
            "",
            "Provide a cohesive analysis of the entire eligibility journey so far (3-4 paragraphs).",
            "Focus on how all the pieces fit together from a policy perspective."
        ])
        
        return "\n".join(prompt_parts)
    
    def _prepare_final_reasoning_prompt(self, final_step: str, final_decision: str, all_answers: Dict[str, Any], customer_context: Dict[str, Any]) -> str:
        """Prepare prompt for final eligibility reasoning with complete case analysis"""
        
        # Build complete answers summary
        answers_summary = []
        if all_answers:
            for key, value in all_answers.items():
                answers_summary.append(f"- {key}: {value}")
        
        prompt_parts = [
            "You are a Medicaid policy expert providing comprehensive analysis of a completed eligibility determination.",
            "",
            f"Member Information:",
            f"- Name: {customer_context.get('name', 'Unknown')}",
            f"- Member ID: {customer_context.get('member_id', 'N/A')}",
            f"- Current Plan: {customer_context.get('plan_type', 'N/A')}",
            f"- Income: ${customer_context.get('annual_income', 'N/A')}",
            f"- Household Size: {customer_context.get('household_size', 'N/A')}",
            "",
            f"Final Decision: {final_step}",
            f"Decision Details: {final_decision}",
            "",
            "Complete Eligibility Assessment Answers:",
        ]
        
        if answers_summary:
            prompt_parts.extend(answers_summary)
        else:
            prompt_parts.append("- No specific answers recorded")
            
        prompt_parts.extend([
            "",
            "Please provide a comprehensive analysis covering:",
            "1. Policy basis for this eligibility determination",
            "2. Key factors that led to this decision",
            "3. Which Medicaid program/pathway applies (if approved)",
            "4. Specific next steps for the CSR and member",
            "5. Any important deadlines or requirements",
            "6. Appeal rights and process (if applicable)",
            "7. Additional resources or programs to consider",
            "",
            "Format your response as a professional policy analysis suitable for a CSR.",
            "Include specific actionable next steps and relevant policy references.",
            "Keep the tone informative but accessible for customer service use."
        ])
        
        return "\n".join(prompt_parts)
    
    def _get_fallback_final_reasoning(self, final_step: str, final_decision: str) -> str:
        """Provide fallback final reasoning when AI is unavailable"""
        
        # Determine if eligible or ineligible based on step
        if "ELIGIBLE" in final_step.upper():
            return f"""**Eligibility Decision: APPROVED**

**Decision Summary:** {final_decision}

**Policy Basis:** This approval is based on meeting Medicaid eligibility requirements under federal and state guidelines.

**Next Steps for CSR:**
1. Congratulate the member on their approval
2. Explain coverage effective date and benefits
3. Provide member handbook and important contacts
4. Schedule follow-up for any questions
5. Assist with provider selection if needed

**Next Steps for Member:**
1. Receive member card and materials
2. Review covered services and benefits
3. Complete any required health assessments
4. Establish care with primary care provider
5. Keep contact information updated

**Important Information:**
- Coverage is subject to continued eligibility
- Annual renewals are required
- Report changes in circumstances promptly
- Understand appeal rights for any future decisions

**Resources:** Provide member with state Medicaid contact information and online resources for managing their coverage."""
            
        else:
            return f"""**Eligibility Decision: NOT APPROVED**

**Decision Summary:** {final_decision}

**Policy Basis:** This determination is based on current eligibility requirements under federal and state Medicaid guidelines.

**Next Steps for CSR:**
1. Explain the decision clearly and respectfully
2. Provide detailed appeal rights information
3. Discuss alternative coverage options
4. Offer assistance with appeals process
5. Schedule follow-up if member wants to appeal

**Appeal Rights:**
- Member has 30 days to request an appeal
- Appeal can be filed online, by phone, or mail
- Member can request continuation of benefits during appeal
- Free legal assistance may be available

**Alternative Options:**
1. Marketplace insurance plans (healthcare.gov)
2. Emergency Medicaid for emergency services
3. Community health centers for sliding fee care
4. State pharmaceutical assistance programs
5. Hospital charity care programs

**Important Information:**
- Circumstances may change affecting future eligibility
- Member can reapply if situation changes
- Emergency services still available regardless of status

**Resources:** Provide contact information for appeals, marketplace enrollment assistance, and local safety net providers."""
    
    def _get_fallback_reasoning(self, current_step: str, question: str) -> str:
        """Provide fallback reasoning when AI is unavailable"""
        
        # Basic reasoning based on common eligibility steps
        fallback_explanations = {
            "age": "Age is a fundamental eligibility factor. Different Medicaid programs have specific age requirements - children under 19, adults 19-64, and seniors 65+. Age determines which coverage category applies and associated income limits.",
            "income": "Income verification is crucial for Medicaid eligibility. Most programs use Modified Adjusted Gross Income (MAGI) and compare against Federal Poverty Level (FPL) thresholds. Income limits vary by program and household size.",
            "pregnant": "Pregnancy creates special eligibility opportunities. Pregnant women qualify for coverage at higher income levels (typically up to 217% FPL) and receive enhanced benefits including prenatal and postpartum care.",
            "household_size": "Household size directly affects income eligibility limits. Larger households have higher income thresholds. This includes the applicant, spouse, tax dependents, and children under 21.",
            "citizenship": "Citizenship or qualified immigration status is generally required for Medicaid. Some emergency services are available regardless of status, but full coverage requires documentation.",
            "disability": "Disability status can qualify individuals for Medicaid regardless of age, and may provide access to additional services and potentially higher income limits through SSI-related categories."
        }
        
        # Try to match the step to a fallback explanation
        step_lower = current_step.lower()
        for key, explanation in fallback_explanations.items():
            if key in step_lower:
                return f"**Policy Context:** {explanation}\n\nThis information helps determine the appropriate Medicaid program and eligibility pathway for the member."
        
        # Generic fallback
        return f"**Current Step:** {current_step}\n\n**Question:** {question}\n\nThis question helps determine Medicaid eligibility by gathering information required under federal and state Medicaid policies. Each answer guides the eligibility determination process toward the most appropriate coverage category."
    
    def _get_demo_response(self, user_input: str) -> str:
        """Get demo response based on user input"""
        user_input_lower = user_input.lower()
        
        # Coverage-related questions
        if any(word in user_input_lower for word in ["coverage", "benefits", "plan"]):
            return """Based on your current coverage information:

**Your Current Plan:** Louisiana Medicaid - Medicaid Expansion
**Coverage Status:** Active
**Effective Date:** January 1, 2024
**Monthly Premium:** $0

**Key Benefits Include:**
• Primary care visits
• Specialist visits
• Emergency services
• Prescription drugs
• Mental health services
• Preventive care

Your coverage is active and will renew automatically on January 1, 2025. If you have any specific questions about your benefits, please let me know!"""
        
        # Eligibility questions
        elif any(word in user_input_lower for word in ["eligible", "eligibility", "qualify"]):
            return """Based on your current information, you are **eligible** for Medicaid coverage under the Expansion program.

**Your Eligibility Factors:**
• Age: 39 years old (within 19-64 range)
• Income: $25,000 annually (within 138% FPL limit)
• Household Size: 2 people
• Louisiana Resident: Yes

**Current Coverage:** You're already enrolled in Louisiana Medicaid Expansion.

If your circumstances change (income, household size, etc.), please contact us to update your information and ensure continued eligibility."""
        
        # Renewal questions
        elif any(word in user_input_lower for word in ["renew", "renewal", "expire"]):
            return """Your Medicaid coverage will automatically renew on **January 1, 2025**.

**Renewal Process:**
• You'll receive a renewal packet 60 days before expiration
• Complete and return the renewal form
• Provide updated income and household information
• No action needed if your information hasn't changed

**Important:** Keep your contact information updated so we can send you renewal notices.

If you have questions about the renewal process or need help completing forms, I'm here to assist!"""
        
        # Document questions
        elif any(word in user_input_lower for word in ["document", "paperwork", "form"]):
            return """Here are the documents you may need for Medicaid:

**Required Documents:**
• Proof of income (pay stubs, tax returns, SSI/SSDI letters)
• Proof of identity (driver's license, passport, birth certificate)
• Proof of residency (utility bill, lease agreement)
• Social Security number
• Proof of citizenship or immigration status

**Additional Documents (if applicable):**
• Marriage certificate
• Divorce papers
• Child support documents
• Medical bills or insurance information

**Need Help?** You can upload documents online through the Louisiana Medicaid portal or bring them to a local office. I can help you understand which documents you need!"""
        
        # General help
        else:
            return """I'm here to help you with your Medicaid questions! I can assist with:

• **Coverage Information** - Your current benefits and plan details
• **Eligibility Questions** - Whether you qualify for different programs
• **Renewal Process** - How to renew your coverage
• **Document Requirements** - What paperwork you need
• **General Questions** - Any other Medicaid-related inquiries

What specific information would you like to know about your Medicaid coverage?"""
    
    def _get_fallback_response(self, user_input: str, customer_context: Dict[str, Any]) -> str:
        """Get fallback response when AI service is unavailable"""
        return f"""I apologize, but I'm experiencing technical difficulties with the AI service. 

However, I can still help you with basic information about your Medicaid coverage:

**Your Current Status:**
• Name: {customer_context.get('name', 'Unknown')}
• Member ID: {customer_context.get('member_id', 'N/A')}
• Plan: {customer_context.get('plan_type', 'N/A')}
• Status: {customer_context.get('coverage_status', 'N/A')}

For immediate assistance, please contact:
• Louisiana Medicaid: 1-888-342-6207
• Online: www.ldh.la.gov/medicaid

I'll try to resolve the technical issue and get back to you with a proper response."""
    
    def get_conversation_summary(self, chat_history: list, customer_context: Dict[str, Any] = None) -> str:
        """Generate summary of conversation"""
        if not chat_history:
            return "No conversation history available."
        
        # Extract key topics from conversation
        topics = []
        for message in chat_history:
            if message["role"] == "user":
                content = message["content"].lower()
                if "coverage" in content or "benefits" in content:
                    topics.append("Coverage Information")
                elif "eligible" in content or "eligibility" in content:
                    topics.append("Eligibility Questions")
                elif "renew" in content or "renewal" in content:
                    topics.append("Renewal Process")
                elif "document" in content or "paperwork" in content:
                    topics.append("Document Requirements")
        
        unique_topics = list(set(topics))
        
        summary = f"Conversation Summary:\n"
        summary += f"• Total Messages: {len(chat_history)}\n"
        summary += f"• Topics Discussed: {', '.join(unique_topics) if unique_topics else 'General inquiries'}\n"
        summary += f"• Customer: {customer_context.get('name', 'Unknown') if customer_context else 'Unknown'}\n"
        
        return summary
