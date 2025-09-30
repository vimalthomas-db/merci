"""
MERCI - Medicaid Eligibility Review and Connect Intelligence
Configuration Management Module

This module handles all configuration settings for the MERCI application,
including database connections, API endpoints, and application settings.

Author: Healthcare AI Team
Version: 1.0.0
"""

import os
from typing import Dict, Any

class Config:
    """
    Configuration class for MERCI application.
    
    This class manages all configuration settings including:
    - Databricks SQL Warehouse connections
    - Agent Bricks AI service endpoints
    - Application settings and metadata
    """
    
    def __init__(self):
        """Initialize configuration with environment variables or defaults."""
        
        # Databricks SQL Warehouse Configuration
        self.DATABRICKS_SERVER_HOSTNAME = os.getenv(
            'DATABRICKS_SERVER_HOSTNAME', 
            'your-databricks-server-hostname'
        )
        self.DATABRICKS_HTTP_PATH = os.getenv(
            'DATABRICKS_HTTP_PATH', 
            '/sql/1.0/warehouses/your-warehouse-id'
        )
        self.DATABRICKS_ACCESS_TOKEN = os.getenv(
            'DATABRICKS_ACCESS_TOKEN', 
            'your-databricks-access-token'
        )
        
        # Agent Bricks AI Configuration
        self.AGENT_BRICKS_API_ENDPOINT = os.getenv(
            'AGENT_BRICKS_API_ENDPOINT',
            'https://your-databricks-server/serving-endpoints/your-endpoint/invocations'
        )
        self.AGENT_BRICKS_API_KEY = os.getenv(
            'AGENT_BRICKS_API_KEY',
            'your-agent-bricks-api-key'
        )
        
        # Database Configuration
        self.DATABRICKS_CATALOG_NAME = os.getenv('DATABRICKS_CATALOG_NAME', 'main')
        self.DATABRICKS_SCHEMA_NAME = os.getenv('DATABRICKS_SCHEMA_NAME', 'default')
        
        # Application Configuration
        self.APP_TITLE = "MERCI - Medicaid Eligibility Review and Connect Intelligence"
        self.APP_VERSION = "1.0.0"
        self.DEBUG_MODE = os.getenv('DEBUG_MODE', 'false').lower() == 'true'
        
        # Streamlit Configuration
        self.PAGE_TITLE = "MERCI Healthcare Platform"
        self.PAGE_ICON = "🏥"
        self.LAYOUT = "wide"
        
    def get_databricks_config(self) -> Dict[str, str]:
        """
        Get Databricks connection configuration.
        
        Returns:
            Dict[str, str]: Dictionary containing Databricks connection parameters
        """
        return {
            'server_hostname': self.DATABRICKS_SERVER_HOSTNAME,
            'http_path': self.DATABRICKS_HTTP_PATH,
            'access_token': self.DATABRICKS_ACCESS_TOKEN,
            'catalog_name': self.DATABRICKS_CATALOG_NAME,
            'schema_name': self.DATABRICKS_SCHEMA_NAME
        }
    
    def get_agent_bricks_config(self) -> Dict[str, str]:
        """
        Get Agent Bricks AI service configuration.
        
        Returns:
            Dict[str, str]: Dictionary containing Agent Bricks configuration
        """
        return {
            'api_endpoint': self.AGENT_BRICKS_API_ENDPOINT,
            'api_key': self.AGENT_BRICKS_API_KEY
        }
    
    def get_app_config(self) -> Dict[str, Any]:
        """
        Get application configuration.
        
        Returns:
            Dict[str, Any]: Dictionary containing application settings
        """
        return {
            'title': self.APP_TITLE,
            'version': self.APP_VERSION,
            'debug_mode': self.DEBUG_MODE,
            'page_title': self.PAGE_TITLE,
            'page_icon': self.PAGE_ICON,
            'layout': self.LAYOUT
        }
    
    def validate_config(self) -> bool:
        """
        Validate that all required configuration is present.
        
        Returns:
            bool: True if configuration is valid, False otherwise
        """
        required_configs = [
            self.DATABRICKS_SERVER_HOSTNAME,
            self.DATABRICKS_HTTP_PATH,
            self.DATABRICKS_ACCESS_TOKEN,
            self.AGENT_BRICKS_API_ENDPOINT,
            self.AGENT_BRICKS_API_KEY
        ]
        
        # Check if any required config contains placeholder values
        placeholder_values = [
            'your-databricks-server-hostname',
            'your-warehouse-id',
            'your-databricks-access-token',
            'your-databricks-server',
            'your-endpoint',
            'your-agent-bricks-api-key'
        ]
        
        for config in required_configs:
            if not config or any(placeholder in config for placeholder in placeholder_values):
                return False
        
        return True


# Global configuration instance
config = Config()

# For backward compatibility - TODO: Remove after migration
DATABRICKS_CONFIG = config.get_databricks_config()
