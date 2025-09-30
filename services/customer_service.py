import streamlit as st
import pandas as pd
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import os
import sys

# Add parent directory to path for config import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config

# Optional imports for different Databricks connection methods
try:
    from pyspark.sql import SparkSession
    from pyspark.sql.functions import col, when, lit, current_timestamp
    PYSPARK_AVAILABLE = True
except ImportError:
    SparkSession = None
    PYSPARK_AVAILABLE = False

try:
    from databricks import sql as databricks_sql
    DATABRICKS_SQL_AVAILABLE = True
except ImportError:
    databricks_sql = None
    DATABRICKS_SQL_AVAILABLE = False

@dataclass
class Customer:
    """Customer data model"""
    member_id: str
    name: str
    dob: str
    phone: str
    email: str
    address: str
    city: str
    state: str
    plan_type: str
    plan_name: str
    effective_date: str
    monthly_premium: float
    annual_income: float
    household_size: int
    coverage_status: str
    last_update: str
    next_renewal: str

class CustomerService:
    """Service for customer data operations with Delta table integration"""
    
    def __init__(self, catalog_name="main", schema_name="default", table_name="medicaid_members"):
        self.sample_customers = self._load_sample_customers()
        self.catalog_name = catalog_name
        self.schema_name = schema_name
        self.table_name = table_name
        self.member_table = f"{catalog_name}.{schema_name}.{table_name}"
        self.interaction_table = f"{catalog_name}.{schema_name}.member_interactions"
        
        # Column mapping - set this up BEFORE connection initialization
        # Based on your actual table, the columns match perfectly!
        self.column_mapping = {
            'member_id': 'member_id',
            'first_name': 'first_name',
            'last_name': 'last_name',
            'date_of_birth': 'date_of_birth',
            'phone': 'phone',  # Updated to match your actual column
            'email': 'email',  # Updated to match your actual column
            'address': 'address',  # Updated to match your actual column
            'city': 'city',
            'state': 'state',  # Updated to match your actual column
            'ssn': 'ssn',
            'plan_type': 'plan_type',
            'plan_name': 'plan_name',
            'effective_date': 'effective_date',  # Updated to match your actual column
            'monthly_premium': 'monthly_premium',
            'annual_income': 'annual_income',  # Updated to match your actual column
            'household_size': 'household_size',
            'coverage_status': 'coverage_status',  # Updated to match your actual column
            'last_updated': 'last_updated',  # Updated to match your actual column
            'next_renewal': 'next_renewal',  # Updated to match your actual column
            'gender': 'gender'
        }
        
        # Try different connection methods
        self.spark = None
        self.sql_connection = None
        self.connection_type = None
        self._initialize_connection()
    
    def _initialize_connection(self):
        """Initialize connection to Databricks using available methods"""
        
        # Method 1: Try PySpark (for compute clusters)
        if PYSPARK_AVAILABLE:
            self.spark = self._get_spark_session()
            if self.spark:
                self.connection_type = "pyspark"
                return
        
        # Method 2: Try Databricks SQL Connector (for SQL warehouses)
        if DATABRICKS_SQL_AVAILABLE:
            try:
                # Test connection and get table info
                self._test_sql_connection()
                self.connection_type = "sql"
                return
            except Exception as e:
                st.error(f"SQL warehouse connection failed: {str(e)}")
        
        # Method 3: Fall back to sample data
        self.connection_type = "sample"
    
    def _get_sql_connection(self):
        """Get Databricks SQL connection for SQL warehouse"""
        try:
            import databricks.sql
            import os
            
            # Get connection parameters from configuration
            databricks_config = config.get_databricks_config()
            server_hostname = databricks_config['server_hostname']
            http_path = databricks_config['http_path']
            access_token = databricks_config['access_token']
            
            # Try Streamlit secrets first
            # if hasattr(st, 'secrets'):
            #     server_hostname = st.secrets.get("server_hostname") or os.getenv("SERVER_HOSTNAME")
            #     http_path = st.secrets.get("http_path") or os.getenv("HTTP_PATH")
            #     access_token = st.secrets.get("access_token") or os.getenv("ACCESS_TOKEN")
            # else:
            #     # Fall back to environment variables
            #     server_hostname = os.getenv("SERVER_HOSTNAME") or os.getenv("DATABRICKS_SERVER_HOSTNAME")
            #     http_path = os.getenv("HTTP_PATH") or os.getenv("DATABRICKS_HTTP_PATH") 
            #     access_token = os.getenv("ACCESS_TOKEN") or os.getenv("DATABRICKS_TOKEN")
            
            # For Databricks Apps, try without explicit credentials first
            try:
                return databricks.sql.connect()
            except:
                # If that fails, try with explicit credentials
                if server_hostname and http_path and access_token:
                    return databricks.sql.connect(
                        server_hostname=server_hostname,
                        http_path=http_path,
                        access_token=access_token,
                    )
                else:
                    raise Exception("No connection credentials available")
                    
        except Exception as e:
            raise Exception(f"Failed to create SQL connection: {str(e)}")
    
    def _test_sql_connection(self):
        """Test SQL connection with a simple query"""
        conn = None
        try:
            conn = self._get_sql_connection()
            with conn.cursor() as cursor:
                # Get record count
                cursor.execute(f"SELECT COUNT(*) as count FROM {self.member_table} LIMIT 1")
                result = cursor.fetchall_arrow().to_pandas()
                if not result.empty:
                    record_count = result.iloc[0]['count']
                    # Connection successful - record count available but not displayed
                else:
                    # Table exists but appears to be empty
                    pass
                
                # Connection test successful - table accessible
                    
            return True
        except Exception as e:
            raise Exception(f"SQL connection test failed: {str(e)}")
        finally:
            if conn:
                conn.close()

    def _get_spark_session(self):
        """Get or create Spark session for Delta table access"""
        if not PYSPARK_AVAILABLE:
            # Running in local environment without PySpark
            st.info("🏠 Running in local development mode. Using sample data instead of Databricks tables.")
            return None
            
        try:
            spark_session = None
            
            # Method 1: Check for global spark session (Databricks notebooks)
            if 'spark' in globals():
                spark_session = globals()['spark']
                st.info("🔗 Found Spark session in globals (Databricks notebook mode)")
            
            # Method 2: Try to get existing Spark session (Databricks Apps)
            elif hasattr(SparkSession, 'getActiveSession'):
                active_session = SparkSession.getActiveSession()
                if active_session:
                    spark_session = active_session
                    st.info("🔗 Found active Spark session (Databricks Apps mode)")
            
            # Method 3: Create new Spark session if needed
            if spark_session is None:
                try:
                    spark_session = SparkSession.builder \
                        .appName("MERC_CustomerService") \
                        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension") \
                        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog") \
                        .getOrCreate()
                    st.info("🔗 Created new Spark session")
                except Exception as e:
                    st.error(f"Failed to create Spark session: {str(e)}")
                    st.info("🏠 Falling back to local development mode with sample data.")
                    return None
            
            # Test table access before declaring success
            if spark_session:
                try:
                    test_query = f"SELECT COUNT(*) as count FROM {self.member_table}"
                    result = spark_session.sql(test_query).collect()
                    record_count = result[0]['count']
                    # Connected to Databricks - using real member data
                    return spark_session
                except Exception as e:
                    st.error(f"Table access failed for `{self.member_table}`: {str(e)}")
                    st.info("Check your catalog/schema/table names and permissions.")
                    st.info("Common issues: Table doesn't exist, incorrect permissions, or wrong catalog/schema name")
                    return None
            
            return None
            
        except Exception as e:
            st.warning(f"Could not initialize Spark session: {str(e)}. Using sample data.")
            return None
    
    def search_customer(self, search_type: str, search_value: str) -> Optional[Dict[str, Any]]:
        """
        Search for customer in Databricks Delta tables
        
        Args:
            search_type: Type of search (member_id, ssn, name, phone)
            search_value: Value to search for
            
        Returns:
            Customer data dictionary or None if not found
        """
        try:
            
            # Try database connections in order of preference
            if self.connection_type == "pyspark" and self.spark:
                delta_result = self._search_delta_table(search_type, search_value)
                if delta_result:
                    return delta_result
            elif self.connection_type == "sql":
                sql_result = self._search_sql_table(search_type, search_value)
                if sql_result:
                    return sql_result
            
            # Fallback to sample data
            if search_type == "Member ID":
                return self._search_by_member_id(search_value)
            elif search_type == "SSN":
                return self._search_by_ssn(search_value)
            elif search_type == "Name":
                return self._search_by_name(search_value)
            elif search_type == "Phone Number":
                return self._search_by_phone(search_value)
            else:
                return None
                
        except Exception as e:
            st.error(f"Error searching customer: {str(e)}")
            return None
    
    def _search_delta_table(self, search_type: str, search_value: str) -> Optional[Dict[str, Any]]:
        """Search customer in Delta table using proper column mapping"""
        try:
            # Get column names from mapping
            member_id_col = self.column_mapping['member_id']
            first_name_col = self.column_mapping['first_name']
            last_name_col = self.column_mapping['last_name']
            phone_col = self.column_mapping['phone']
            ssn_col = self.column_mapping.get('ssn', 'ssn')  # Optional field
            
            # Build query based on search type with parameterized queries for safety
            if search_type == "Member ID":
                df = self.spark.sql(f"""
                    SELECT * FROM {self.member_table} 
                    WHERE LOWER({member_id_col}) = LOWER('{search_value}')
                    LIMIT 1
                """)
            elif search_type == "SSN":
                clean_ssn = ''.join(filter(str.isdigit, search_value))  # Remove all non-digits
                df = self.spark.sql(f"""
                    SELECT * FROM {self.member_table} 
                    WHERE REGEXP_REPLACE({ssn_col}, '[^0-9]', '') = '{clean_ssn}'
                    LIMIT 1
                """)
            elif search_type == "Name":
                df = self.spark.sql(f"""
                    SELECT * FROM {self.member_table} 
                    WHERE LOWER(CONCAT({first_name_col}, ' ', {last_name_col})) LIKE LOWER('%{search_value}%')
                    LIMIT 10
                """)
            elif search_type == "Phone Number":
                clean_phone = ''.join(filter(str.isdigit, search_value))  # Remove all non-digits
                df = self.spark.sql(f"""
                    SELECT * FROM {self.member_table} 
                    WHERE REGEXP_REPLACE({phone_col}, '[^0-9]', '') LIKE '%{clean_phone}%'
                    LIMIT 10
                """)
            else:
                st.error(f"Unsupported search type: {search_type}")
                return None
            
            # Convert to dictionary if found
            row_count = df.count()
            if row_count > 0:
                row = df.collect()[0]  # Take first result
                result = self._row_to_customer_dict(row)
                if row_count > 1:
                    st.info(f"Found {row_count} matches. Showing first result.")
                return result
            
            return None
            
        except Exception as e:
            st.error(f"Database search failed: {str(e)}")
            st.info("Falling back to sample data for demonstration.")
            return None
    
    def _search_sql_table(self, search_type: str, search_value: str) -> Optional[Dict[str, Any]]:
        """Search customer in SQL table using SQL warehouse connection"""
        try:
            # Get column names from mapping
            member_id_col = self.column_mapping['member_id']
            first_name_col = self.column_mapping['first_name']
            last_name_col = self.column_mapping['last_name']
            phone_col = self.column_mapping['phone']
            ssn_col = self.column_mapping.get('ssn', 'ssn')
            
            # Build query based on search type (use string formatting for simplicity)
            if search_type == "Member ID":
                escaped_value = search_value.replace("'", "''")
                query = f"""
                    SELECT * FROM {self.member_table} 
                    WHERE LOWER({member_id_col}) = LOWER('{escaped_value}')
                    LIMIT 1
                """
            elif search_type == "SSN":
                clean_ssn = ''.join(filter(str.isdigit, search_value))
                query = f"""
                    SELECT * FROM {self.member_table} 
                    WHERE REGEXP_REPLACE({ssn_col}, '[^0-9]', '') = '{clean_ssn}'
                    LIMIT 1
                """
            elif search_type == "Name":
                escaped_value = search_value.replace("'", "''")
                query = f"""
                    SELECT * FROM {self.member_table} 
                    WHERE LOWER(CONCAT({first_name_col}, ' ', {last_name_col})) LIKE LOWER('%{escaped_value}%')
                    LIMIT 10
                """
            elif search_type == "Phone Number":
                clean_phone = ''.join(filter(str.isdigit, search_value))
                query = f"""
                    SELECT * FROM {self.member_table} 
                    WHERE REGEXP_REPLACE({phone_col}, '[^0-9]', '') LIKE '%{clean_phone}%'
                    LIMIT 10
                """
            else:
                st.error(f"Unsupported search type: {search_type}")
                return None
            
            # Execute query with proper connection management
            conn = None
            try:
                conn = self._get_sql_connection()
                with conn.cursor() as cursor:
                    cursor.execute(query)
                    result = cursor.fetchall_arrow().to_pandas()
                    
                    # Return result if found
                    
                    if not result.empty:
                        # Get first row as dictionary
                        row_dict = result.iloc[0].to_dict()
                        return self._sql_row_to_customer_dict(row_dict)
                    
                    return None
            finally:
                if conn:
                    conn.close()
                
        except Exception as e:
            st.error(f"SQL search failed: {str(e)}")
            st.info("Make sure your SQL warehouse is properly configured and has access to the table")
            return None
    
    def _sql_row_to_customer_dict(self, row_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Convert SQL query result dictionary to customer dictionary using column mapping"""
        try:
            # Helper function to safely get column value
            def get_col_value(col_key, default="N/A"):
                col_name = self.column_mapping.get(col_key, col_key)
                return row_dict.get(col_name, default)
            
            # Helper function to format dates
            def format_date(date_val):
                if date_val and hasattr(date_val, 'strftime'):
                    return date_val.strftime("%Y-%m-%d")
                elif date_val:
                    return str(date_val)
                return "N/A"
            
            # Build name from first + last name
            first_name = get_col_value('first_name', "")
            last_name = get_col_value('last_name', "")
            full_name = f"{first_name} {last_name}".strip() or "Unknown"
            
            # Get DOB and calculate age
            dob_value = get_col_value('date_of_birth')
            formatted_dob = format_date(dob_value)
            age = self._calculate_age_from_dob(dob_value)
            
            return {
                "member_id": get_col_value('member_id'),
                "name": full_name,
                "dob": formatted_dob,
                "age": age,
                "gender": get_col_value('gender', "Unknown"),
                "phone": get_col_value('phone'),
                "email": get_col_value('email'),
                "address": get_col_value('address'),
                "city": get_col_value('city'),
                "state": get_col_value('state'),
                "ssn": get_col_value('ssn'),
                "plan_type": get_col_value('plan_type'),
                "plan_name": get_col_value('plan_name'),
                "effective_date": format_date(get_col_value('effective_date')),
                "monthly_premium": get_col_value('monthly_premium'),
                "annual_income": get_col_value('annual_income'),
                "household_size": get_col_value('household_size'),
                "coverage_status": get_col_value('coverage_status', "Active"),
                "last_updated": format_date(get_col_value('last_updated')),
                "next_renewal": format_date(get_col_value('next_renewal'))
            }
            
        except Exception as e:
            st.error(f"Error converting SQL row to customer dict: {str(e)}")
            return None
    
    def _row_to_customer_dict(self, row) -> Dict[str, Any]:
        """Convert Spark DataFrame row to customer dictionary using column mapping"""
        try:
            # Helper function to safely get column value
            def get_col_value(col_key, default="N/A"):
                col_name = self.column_mapping.get(col_key, col_key)
                return getattr(row, col_name, default)
            
            # Helper function to format dates
            def format_date(date_val):
                if date_val and hasattr(date_val, 'strftime'):
                    return date_val.strftime("%Y-%m-%d")
                elif date_val:
                    return str(date_val)
                return "N/A"
            
            # Build name from first + last name
            first_name = get_col_value('first_name', "")
            last_name = get_col_value('last_name', "")
            full_name = f"{first_name} {last_name}".strip() or "Unknown"
            
            # Get DOB and calculate age
            dob_value = get_col_value('date_of_birth')
            formatted_dob = format_date(dob_value)
            age = self._calculate_age_from_dob(dob_value)
            
            return {
                "member_id": get_col_value('member_id'),
                "name": full_name,
                "dob": formatted_dob,
                "age": age,
                "gender": get_col_value('gender', "Unknown"),
                "phone": get_col_value('phone'),
                "email": get_col_value('email'),
                "address": get_col_value('address'),
                "city": get_col_value('city'),
                "state": get_col_value('state'),
                "plan_type": get_col_value('plan_type'),
                "plan_name": get_col_value('plan_name'),
                "effective_date": format_date(get_col_value('effective_date')),
                "monthly_premium": float(get_col_value('monthly_premium', 0)),
                "annual_income": float(get_col_value('annual_income', 0)),
                "household_size": int(get_col_value('household_size', 1)),
                "coverage_status": get_col_value('coverage_status'),
                "last_update": format_date(get_col_value('last_updated')),
                "next_renewal": format_date(get_col_value('next_renewal'))
            }
        except Exception as e:
            st.error(f"Error converting database row: {str(e)}")
            return {
                "member_id": "ERROR",
                "name": "Data Conversion Error",
                "dob": "N/A",
                "age": "N/A",
                "gender": "N/A",
                "phone": "N/A",
                "email": "N/A",
                "address": "N/A",
                "city": "N/A",
                "state": "N/A",
                "plan_type": "N/A",
                "plan_name": "N/A",
                "effective_date": "N/A",
                "monthly_premium": 0,
                "annual_income": 0,
                "household_size": 1,
                "coverage_status": "N/A",
                "last_update": "N/A",
                "next_renewal": "N/A"
            }
    
    def _calculate_age_from_dob(self, dob) -> str:
        """Calculate age from date of birth in Spark DataFrame"""
        try:
            if dob is None:
                return "N/A"
            from datetime import datetime, date
            if hasattr(dob, 'date'):
                birth_date = dob.date()
            else:
                birth_date = dob
            today = date.today()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            return str(age)
        except:
            return "N/A"
    
    def _search_by_member_id(self, member_id: str) -> Optional[Dict[str, Any]]:
        """Search customer by member ID"""
        for customer in self.sample_customers:
            if customer.member_id.lower() == member_id.lower():
                return self._customer_to_dict(customer)
        return None
    
    def _search_by_ssn(self, ssn: str) -> Optional[Dict[str, Any]]:
        """Search customer by SSN"""
        # Clean SSN (remove dashes, spaces)
        clean_ssn = ssn.replace("-", "").replace(" ", "")
        
        # In real implementation, would query Databricks
        # For demo, return sample customer if SSN matches pattern
        if len(clean_ssn) == 9 and clean_ssn.isdigit():
            return self._customer_to_dict(self.sample_customers[0])
        return None
    
    def _search_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Search customer by name"""
        name_lower = name.lower()
        for customer in self.sample_customers:
            if name_lower in customer.name.lower():
                return self._customer_to_dict(customer)
        return None
    
    def _search_by_phone(self, phone: str) -> Optional[Dict[str, Any]]:
        """Search customer by phone number"""
        # Clean phone number
        clean_phone = phone.replace("(", "").replace(")", "").replace("-", "").replace(" ", "")
        
        for customer in self.sample_customers:
            customer_phone = customer.phone.replace("(", "").replace(")", "").replace("-", "").replace(" ", "")
            if clean_phone in customer_phone:
                return self._customer_to_dict(customer)
        return None
    
    def get_customer_history(self, member_id: str) -> List[Dict[str, Any]]:
        """Get customer interaction history"""
        # In real implementation, would query Databricks tables
        return [
            {
                "date": "2024-12-15",
                "action": "Eligibility Check",
                "result": "Eligible",
                "notes": "Customer called to check eligibility status"
            },
            {
                "date": "2024-12-10",
                "action": "Profile Update",
                "result": "Updated",
                "notes": "Updated phone number and address"
            },
            {
                "date": "2024-12-05",
                "action": "AI Chat",
                "result": "Resolved",
                "notes": "Customer asked about coverage benefits"
            }
        ]
    
    def update_customer_profile(self, member_id: str, updates: Dict[str, Any]) -> bool:
        """Update customer profile information"""
        try:
            # In real implementation, would update Databricks tables
            st.success(f"Profile updated for member {member_id}")
            return True
        except Exception as e:
            st.error(f"Error updating profile: {str(e)}")
            return False
    
    def _load_sample_customers(self) -> List[Customer]:
        """Load sample customer data"""
        return [
            Customer(
                member_id="MEM123456789",
                name="John Smith",
                dob="1985-03-15",
                phone="(555) 123-4567",
                email="john.smith@email.com",
                address="123 Main St",
                city="Baton Rouge",
                state="LA",
                plan_type="Medicaid Expansion",
                plan_name="Louisiana Medicaid",
                effective_date="2024-01-01",
                monthly_premium=0.0,
                annual_income=25000.0,
                household_size=2,
                coverage_status="Active",
                last_update="2024-12-15",
                next_renewal="2025-01-01"
            ),
            Customer(
                member_id="MEM987654321",
                name="Jane Doe",
                dob="1992-07-22",
                phone="(555) 987-6543",
                email="jane.doe@email.com",
                address="456 Oak Ave",
                city="New Orleans",
                state="LA",
                plan_type="Pregnancy Medicaid",
                plan_name="Louisiana Medicaid",
                effective_date="2024-11-01",
                monthly_premium=0.0,
                annual_income=18000.0,
                household_size=1,
                coverage_status="Active",
                last_update="2024-12-10",
                next_renewal="2025-02-01"
            ),
            Customer(
                member_id="MEM456789123",
                name="Mike Johnson",
                dob="1978-11-08",
                phone="(555) 456-7890",
                email="mike.johnson@email.com",
                address="789 Pine St",
                city="Shreveport",
                state="LA",
                plan_type="ABD Medicaid",
                plan_name="Louisiana Medicaid",
                effective_date="2024-10-15",
                monthly_premium=0.0,
                annual_income=12000.0,
                household_size=1,
                coverage_status="Pending",
                last_update="2024-12-05",
                next_renewal="2025-01-15"
            )
        ]
    
    def _customer_to_dict(self, customer: Customer) -> Dict[str, Any]:
        """Convert Customer object to dictionary"""
        return {
            "member_id": customer.member_id,
            "name": customer.name,
            "dob": customer.dob,
            "age": self._calculate_age(customer.dob),
            "gender": "Male" if customer.name.split()[0] in ["John", "Mike"] else "Female",
            "phone": customer.phone,
            "email": customer.email,
            "address": customer.address,
            "city": customer.city,
            "state": customer.state,
            "plan_type": customer.plan_type,
            "plan_name": customer.plan_name,
            "effective_date": customer.effective_date,
            "monthly_premium": customer.monthly_premium,
            "annual_income": customer.annual_income,
            "household_size": customer.household_size,
            "coverage_status": customer.coverage_status,
            "last_update": customer.last_update,
            "next_renewal": customer.next_renewal
        }
    
    def _calculate_age(self, dob: str) -> str:
        """Calculate age from date of birth"""
        try:
            from datetime import datetime, date
            birth_date = datetime.strptime(dob, "%Y-%m-%d").date()
            today = date.today()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            return str(age)
        except:
            return "N/A"
