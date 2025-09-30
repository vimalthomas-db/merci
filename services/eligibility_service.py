"""
MERCI - Medicaid Eligibility Review and Connect Intelligence
Eligibility Service Module

This module handles the core eligibility determination logic for the MERCI application.
It processes eligibility flows, evaluates member data against Medicaid criteria,
and manages the step-by-step eligibility questionnaire process.

Key Features:
- YAML-based eligibility flow definitions
- Dynamic step evaluation with Louisiana Medicaid rules
- Income and asset limit calculations
- Federal Poverty Level (FPL) determinations
- Pre/Post-OBBBA (One Big Beautiful Bill Act) support

Author: Healthcare AI Team
Version: 1.0.0
"""

import streamlit as st
import yaml
import os
from typing import Dict, Any, Optional, List
from datetime import datetime, date

class EligibilityService:
    """
    Eligibility Service for MERCI Application
    
    Manages the entire eligibility determination process including:
    - Loading and parsing YAML eligibility flow definitions
    - Evaluating eligibility criteria step by step
    - Calculating derived values (age, FPL percentage, asset limits)
    - Routing through decision trees based on member characteristics
    - Supporting both current and future Medicaid rules
    
    Eligibility Flows Supported:
    - Pre-OBBBA (Current Louisiana Medicaid rules)
    - Post-OBBBA (Future rules under proposed legislation)
    
    Decision Categories:
    - Child Medicaid (under 19)
    - Adult Expansion Medicaid (19-64, income qualified)
    - Pregnancy Medicaid (pregnant women)
    - ABD Medicaid (Aged, Blind, Disabled)
    - Long-Term Care Medicaid
    - Work requirement evaluations (Post-OBBBA)
    """
    
    def __init__(self):
        self.flows_dir = "flows"
        self.current_flow = None
        self.current_step = None
    
    def get_flow(self, flow_type: str) -> Optional[Dict[str, Any]]:
        """
        Load eligibility flow from YAML file
        
        Args:
            flow_type: 'current' or 'future'
            
        Returns:
            Flow data dictionary or None if error
        """
        try:
            # Map flow types to actual file names
            flow_file_mapping = {
                'current': 'current_medicaid.yaml',
                'future': 'future_medicaid.yaml',
                'pre_obbba': 'current_medicaid.yaml',
                'post_obbba': 'future_medicaid.yaml'
            }
            
            flow_file = flow_file_mapping.get(flow_type)
            if not flow_file:
                st.error(f"Unknown flow type: {flow_type}")
                return None
                
            flow_path = os.path.join(self.flows_dir, flow_file)
            
            if os.path.exists(flow_path):
                with open(flow_path, 'r') as file:
                    flow_data = yaml.safe_load(file)
                return flow_data
            else:
                st.error(f"Flow file not found: {flow_path}")
                return None
                
        except Exception as e:
            st.error(f"Error loading flow: {str(e)}")
            return None
    
    def get_current_step(self, flow_data: Dict[str, Any], step_id: str) -> Optional[Dict[str, Any]]:
        """Get current step data from flow"""
        try:
            if step_id == "start":
                # Get the start step from the flow
                start_step_id = flow_data.get("start")
                if start_step_id:
                    # Update the current step to the actual first step
                    st.session_state.current_step = start_step_id
                    return self.get_current_step(flow_data, start_step_id)
                return None
            
            steps = flow_data.get("steps", [])
            for step in steps:
                if step.get("id") == step_id:
                    return step
            
            return None
            
        except Exception as e:
            st.error(f"Error getting current step: {str(e)}")
            return None
    
    def evaluate_step(self, flow_data: Dict[str, Any], step_id: str, answers: Dict[str, Any], derived_values: Dict[str, Any] = None) -> Optional[str]:
        """
        Evaluate current step and determine next step
        
        Args:
            flow_data: Flow configuration data
            step_id: Current step ID
            answers: User answers
            derived_values: Calculated values (age, FPL, etc.)
            
        Returns:
            Next step ID or None if flow complete
        """
        try:
            # Get current step
            current_step = self.get_current_step(flow_data, step_id)
            if not current_step:
                return None
            
            # Handle special step types first (before checking routing)
            if step_id == "InitialDetails":
                # Auto-advance to AgeOrCategory after form submission
                return "AgeOrCategory"
            
            elif step_id == "AgeOrCategory":
                # Complex age category routing with validation
                age_category = answers.get("AgeOrCategory")
                personal_info = answers.get("InitialDetails", {})
                derived = derived_values or {}
                
                # Age validation
                calculated_age = derived.get("age", 0)
                if calculated_age and age_category:
                    # Validate age matches category
                    if age_category == "Under 19" and calculated_age >= 19:
                        st.error("Age validation failed: You selected 'Under 19' but your calculated age is 19 or older.")
                        return None
                    elif age_category == "19-64" and (calculated_age < 19 or calculated_age >= 65):
                        st.error("Age validation failed: You selected '19-64' but your calculated age is outside this range.")
                        return None
                    elif age_category == "65+ or Disabled" and calculated_age < 65:
                        st.error("Age validation failed: You selected '65+ or Disabled' but your calculated age is under 65.")
                        return None
                
                # Check pregnancy first (overrides age)
                if personal_info.get("pregnant") == "Yes":
                    return "PregnancyMedicaid"
                
                # Check disability
                if personal_info.get("disabled") == "Yes":
                    return "ABD_Disabled"
                
                # Route based on age category
                if age_category == "Under 19":
                    return "ChildMedicaid"
                elif age_category == "19-64":
                    return "Expansion_MAGI"
                elif age_category == "65+ or Disabled":
                    return "ABD_Disabled"
                else:
                    return None
            
            elif step_id == "Expansion_MAGI":
                # FPL-based routing for Adult Expansion Medicaid
                derived = derived_values or {}
                fpl_percentage = derived.get("fpl_percentage", 0)
                
                # Debug info (can be disabled in production)
                if st.session_state.get('debug_mode', False):
                    st.write(f"Debug: Expansion_MAGI - FPL: {fpl_percentage:.1f}%")
                
                if fpl_percentage <= 138:
                    # Check if this is post-OBBBA flow and work requirement needed
                    if st.session_state.get('eligibility_flow') in ['post_obbba', 'future']:
                        return "Work_Requirement"
                    else:
                        return "END_Adult_Expansion"
                else:
                    return "END_Refer_Marketplace"
            
            elif step_id == "Work_Requirement":
                # Handle OBBBA work requirement step (Future Medicaid only)
                work_answer = answers.get("Work_Requirement")
                if work_answer == "Yes":
                    return "END_Adult_Expansion"
                else:
                    return "END_Not_Eligible_Work_Requirement"
            
            elif step_id == "PregnancyMedicaid":
                # Handle pregnancy-specific routing
                derived = derived_values or {}
                personal_info = answers.get("InitialDetails", {})
                household_size = personal_info.get("household_size", 1)
                monthly_income = personal_info.get("monthly_income", 0)
                
                # For pregnancy Medicaid, count unborn child in household size (+1 for FPL calculation)
                pregnancy_fpl = self._calculate_fpl_percentage(monthly_income, household_size + 1)
                
                # Update derived values with pregnancy FPL
                if derived_values:
                    derived_values["pregnancy_fpl_percentage"] = pregnancy_fpl
                
                # Pregnancy Medicaid has 138% FPL limit (same as expansion but with +1 household size)
                if pregnancy_fpl <= 138:
                    return "END_Pregnancy_Medicaid"
                else:
                    return "END_Refer_Marketplace"
            
            elif step_id == "ChildMedicaid":
                # Handle Child Medicaid FPL check
                derived = derived_values or {}
                fpl_percentage = derived.get("fpl_percentage", 0)
                
                # Child Medicaid has 217% FPL limit
                if fpl_percentage <= 217:
                    return "END_Child_Medicaid"
                else:
                    return "ChildMedicaid_CHIP"
            
            elif step_id == "ChildMedicaid_CHIP":
                # Handle CHIP eligibility check
                derived = derived_values or {}
                fpl_percentage = derived.get("fpl_percentage", 0)
                personal_info = answers.get("InitialDetails", {})
                child_uninsured = personal_info.get("child_uninsured", "No")
                
                # CHIP has 255% FPL limit AND child must be uninsured
                if fpl_percentage <= 255 and child_uninsured == "Yes":
                    return "END_CHIP"
                else:
                    return "ChildMedicaid_FOA"
            
            elif step_id == "ChildMedicaid_FOA":
                # Handle FOA Medicaid eligibility check
                derived = derived_values or {}
                fpl_percentage = derived.get("fpl_percentage", 0)
                personal_info = answers.get("InitialDetails", {})
                disabled = personal_info.get("disabled", "No")
                
                # FOA has 300% FPL limit AND child must have federal disability determination
                if fpl_percentage <= 300 and disabled == "Yes":
                    return "END_FOA_Medicaid"
                else:
                    return "END_Refer_Marketplace"
            
            # Get routing rules for standard steps
            routing = current_step.get("next", {})
            if not routing:
                if st.session_state.get('debug_mode', False):
                    st.write(f"Debug: No routing defined for step {step_id}")
                return None
            
            elif step_id == "LTC":
                # LTC form step - directly route to evaluation
                return "LTC_Evaluation"
            
            elif step_id == "ABD_AssetIncome":
                # ABD form step - directly route to evaluation
                return "ABD_Evaluation"
            
            elif step_id in ["LTC_Evaluation", "ABD_Evaluation"]:
                # Auto-advance evaluation steps
                if step_id == "LTC_Evaluation":
                    return "LTC_Result"
                elif step_id == "ABD_Evaluation":
                    return "ABD_Result"
            
            elif step_id == "LTC_Result":
                # LTC eligibility evaluation based on financial limits
                initial_details = answers.get("InitialDetails", {})
                ltc_financial = answers.get("LTC", {})
                
                monthly_income = initial_details.get("monthly_income", 0)
                countable_assets = ltc_financial.get("countable_assets", 0)
                home_equity = ltc_financial.get("home_equity", 0)
                
                # 2025 LTC Medicaid limits
                income_limit = 2829  # Monthly limit for LTC
                asset_limit = 2000   # Countable assets limit
                home_equity_limit = 688000  # Home equity limit
                
                # Check eligibility  
                income_eligible = monthly_income <= income_limit
                asset_eligible = countable_assets <= asset_limit
                home_eligible = home_equity <= home_equity_limit
                
                # Optional debug info
                if st.session_state.get('debug_mode', False):
                    st.write(f"**LTC Financial Review:**")
                    st.write(f"- Income: ${monthly_income:,.0f}/month (limit: ${income_limit:,.0f}) - {'✅ Eligible' if income_eligible else '❌ Exceeds'}")
                    st.write(f"- Assets: ${countable_assets:,.0f} (limit: ${asset_limit:,.0f}) - {'✅ Eligible' if asset_eligible else '❌ Exceeds'}")
                    st.write(f"- Home Equity: ${home_equity:,.0f} (limit: ${home_equity_limit:,.0f}) - {'✅ Eligible' if home_eligible else '❌ Exceeds'}")
                
                if income_eligible and asset_eligible and home_eligible:
                    return "END_LTC_Medicaid"
                else:
                    return "END_Not_Eligible"
            
            elif step_id == "ABD_Result":
                # ABD eligibility evaluation based on financial limits
                initial_details = answers.get("InitialDetails", {})
                abd_financial = answers.get("ABD_AssetIncome", {})
                
                monthly_income = initial_details.get("monthly_income", 0)
                countable_assets = abd_financial.get("countable_assets", 0)
                marital_status = abd_financial.get("marital_status", "Single")
                
                # 2025 ABD Medicaid limits
                income_limit = 1563  # Monthly limit for individuals
                asset_limit = 2000 if marital_status == "Single" else 3000  # Asset limits
                
                # Check eligibility
                income_eligible = monthly_income <= income_limit
                asset_eligible = countable_assets <= asset_limit
                
                # Optional debug info
                if st.session_state.get('debug_mode', False):
                    st.write(f"**ABD Financial Review:**")
                    st.write(f"- Income: ${monthly_income:,.0f}/month (limit: ${income_limit:,.0f}) - {'✅ Eligible' if income_eligible else '❌ Exceeds'}")
                    st.write(f"- Assets: ${countable_assets:,.0f} (limit: ${asset_limit:,.0f}) - {'✅ Eligible' if asset_eligible else '❌ Exceeds'}")
                
                if income_eligible and asset_eligible:
                    return "END_ABD_Medicaid"
                else:
                    return "END_Not_Eligible"
            
            # Handle conditional questions
            elif step_id == "Child_Uninsured":
                personal_info = answers.get("InitialDetails", {})
                derived = derived_values or {}
                age = derived.get("age", 0)
                
                # Only show if under 19
                if age < 19:
                    child_uninsured = answers.get("Child_Uninsured")
                    if child_uninsured == "Yes":
                        return "ChildMedicaid"
                    else:
                        return "END_Child_Not_Eligible"
                else:
                    # Skip this step if not under 19
                    return "ChildMedicaid"
            
            # Standard routing based on answers
            if isinstance(routing, dict):
                answer = answers.get(step_id)
                
                if st.session_state.get('debug_mode', False):
                    st.write(f"Debug: Step {step_id}, Answer: {answer}, Routing: {routing}")
                
                if answer in routing:
                    next_step = routing[answer]
                    if st.session_state.get('debug_mode', False):
                        st.write(f"Debug: Found direct match, next step: {next_step}")
                    return next_step
                else:
                    # Try string conversion
                    if str(answer) in routing:
                        next_step = routing[str(answer)]
                        if st.session_state.get('debug_mode', False):
                            st.write(f"Debug: Found string match, next step: {next_step}")
                        return next_step
                    
                    # Try Yes/No to True/False conversion
                    if answer == "Yes" and True in routing:
                        next_step = routing[True]
                        if st.session_state.get('debug_mode', False):
                            st.write(f"Debug: Found Yes->True match, next step: {next_step}")
                        return next_step
                    elif answer == "No" and False in routing:
                        next_step = routing[False]
                        if st.session_state.get('debug_mode', False):
                            st.write(f"Debug: Found No->False match, next step: {next_step}")
                        return next_step
                    
                    # Try boolean conversion
                    if isinstance(answer, bool):
                        bool_answer = "Yes" if answer else "No"
                        if bool_answer in routing:
                            next_step = routing[bool_answer]
                            if st.session_state.get('debug_mode', False):
                                st.write(f"Debug: Found boolean match, next step: {next_step}")
                            return next_step
                
                if st.session_state.get('debug_mode', False):
                    st.write(f"Debug: No routing found for answer: {answer}")
            
            return None
                
        except Exception as e:
            st.error(f"Error evaluating step: {str(e)}")
            return None
    
    def calculate_derived_values(self, answers: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate derived values from user answers"""
        derived = {}
        
        try:
            # Calculate age from DOB
            initial_details = answers.get("InitialDetails", {})
            if "dob" in initial_details:
                dob = initial_details["dob"]
                if isinstance(dob, date):
                    age = self._calculate_age(dob)
                    derived["age"] = age
            
            # Calculate FPL percentage
            if "monthly_income" in initial_details and "household_size" in initial_details:
                income = initial_details["monthly_income"]
                household_size = initial_details["household_size"]
                fpl_percentage = self._calculate_fpl_percentage(income, household_size)
                derived["fpl_percentage"] = fpl_percentage
                
                # Calculate FPL base for display
                annual_fpl = 15060 + (household_size - 1) * 5380
                monthly_fpl = annual_fpl / 12
                derived["fpl_base_monthly"] = monthly_fpl
                
                # Calculate pregnancy-adjusted FPL if applicable
                if initial_details.get("pregnant") == "Yes":
                    pregnancy_fpl = self._calculate_fpl_percentage(income, household_size + 1)
                    derived["pregnancy_fpl_percentage"] = pregnancy_fpl
                    
                    # Pregnancy FPL base
                    pregnancy_annual_fpl = 15060 + household_size * 5380  # +1 for unborn child
                    pregnancy_monthly_fpl = pregnancy_annual_fpl / 12
                    derived["pregnancy_fpl_base_monthly"] = pregnancy_monthly_fpl
                
                # Calculate various FPL thresholds for display
                derived["fpl_138_limit"] = monthly_fpl * 1.38
                derived["fpl_217_limit"] = monthly_fpl * 2.17  # Child Medicaid
                derived["fpl_255_limit"] = monthly_fpl * 2.55  # CHIP
                derived["fpl_300_limit"] = monthly_fpl * 3.00  # FOA
            
            return derived
            
        except Exception as e:
            st.error(f"Error calculating derived values: {str(e)}")
            return {}
    
    def _calculate_age(self, dob: date) -> int:
        """Calculate age from date of birth"""
        today = date.today()
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    
    def _calculate_fpl_percentage(self, monthly_income: float, household_size: int) -> float:
        """Calculate FPL percentage"""
        if household_size <= 0:
            household_size = 1
        
        # 2025 FPL: $15,060 for 1 person, add $5,380 per additional person
        annual_fpl = 15060 + (household_size - 1) * 5380
        monthly_fpl = annual_fpl / 12
        
        return (monthly_income / monthly_fpl) * 100
    
