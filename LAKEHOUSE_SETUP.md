# CSR Dashboard Lakehouse Integration Setup

This guide helps you set up the lakehouse integration to capture AI interactions and eligibility decisions in your Databricks environment.

## 🎯 Overview

The CSR Dashboard now automatically captures:
- **AI Chat Interactions**: Every question and response between CSR and AI agent
- **Eligibility Decisions**: Complete decision flow with answers and AI reasoning  
- **Member Sessions**: Session tracking for audit and analytics

## 📊 Database Tables Created

### 1. `ai_interactions` table
Captures all AI chat interactions and final reasoning.

```sql
CREATE TABLE IF NOT EXISTS {catalog}.{schema}.ai_interactions (
    interaction_id STRING,           -- Unique interaction ID
    member_id STRING,               -- Member ID from customer context
    session_id STRING,              -- Session ID for grouping interactions
    timestamp TIMESTAMP,            -- When interaction occurred
    user_question STRING,           -- Question asked by CSR
    ai_response STRING,             -- Response from Agent Bricks
    response_time_seconds DOUBLE,   -- Time taken for AI response
    interaction_type STRING,        -- 'chat', 'eligibility_reasoning'
    customer_context STRING,        -- JSON of customer information
    created_at TIMESTAMP            -- Record creation time
) USING DELTA
PARTITIONED BY (DATE(timestamp))
```

### 2. `eligibility_decisions` table
Captures complete eligibility determinations.

```sql
CREATE TABLE IF NOT EXISTS {catalog}.{schema}.eligibility_decisions (
    decision_id STRING,             -- Unique decision ID
    member_id STRING,               -- Member ID
    session_id STRING,              -- Session ID
    timestamp TIMESTAMP,            -- Decision timestamp
    eligibility_flow STRING,        -- 'pre_obbba' or 'post_obbba'
    final_decision STRING,          -- Final eligibility decision text
    decision_step STRING,           -- Final step ID (e.g., 'END_ELIGIBLE')
    all_answers STRING,             -- JSON of all questionnaire answers
    ai_reasoning STRING,            -- AI reasoning for decision
    customer_context STRING,        -- JSON of customer information
    created_at TIMESTAMP            -- Record creation time
) USING DELTA
PARTITIONED BY (DATE(timestamp))
```

### 3. `member_sessions` table
Tracks member sessions for analytics.

```sql
CREATE TABLE IF NOT EXISTS {catalog}.{schema}.member_sessions (
    session_id STRING,              -- Unique session ID
    member_id STRING,               -- Member ID
    session_start TIMESTAMP,        -- Session start time
    session_end TIMESTAMP,          -- Session end time
    total_interactions INT,         -- Number of AI interactions
    customer_context STRING,        -- JSON of customer information
    created_at TIMESTAMP            -- Record creation time
) USING DELTA
PARTITIONED BY (DATE(session_start))
```

## ⚙️ Configuration

### 1. Update Configuration in `main_app.py`

```python
DATABRICKS_CONFIG = {
    "catalog_name": "your_catalog",     # Update this
    "schema_name": "your_schema",       # Update this  
    "table_name": "members",            # Your existing member table
}
```

### 2. Update Token in `lakehouse_service.py`

```python
# Line ~94 in lakehouse_service.py
access_token = "your-lakehouse-token-here"  # Update with your token
```

## 🚀 Setup Steps

### Step 1: Create Schema (if not exists)
```sql
CREATE SCHEMA IF NOT EXISTS your_catalog.your_schema;
```

### Step 2: Grant Permissions
```sql
-- Grant permissions to your service principal or user
GRANT CREATE TABLE ON SCHEMA your_catalog.your_schema TO `your_service_principal`;
GRANT SELECT, INSERT ON TABLE your_catalog.your_schema.ai_interactions TO `your_service_principal`;
GRANT SELECT, INSERT ON TABLE your_catalog.your_schema.eligibility_decisions TO `your_service_principal`;
GRANT SELECT, INSERT ON TABLE your_catalog.your_schema.member_sessions TO `your_service_principal`;
```

### Step 3: Test Connection
1. Start the CSR Dashboard app
2. Select a member from the demo list
3. Ask a question in the AI chat
4. Complete an eligibility questionnaire
5. Check the tables for data

## 📈 Analytics Queries

### AI Interaction Analysis
```sql
SELECT 
    DATE(timestamp) as date,
    interaction_type,
    COUNT(*) as interaction_count,
    AVG(response_time_seconds) as avg_response_time,
    MAX(response_time_seconds) as max_response_time
FROM your_catalog.your_schema.ai_interactions
WHERE timestamp >= current_date() - INTERVAL 7 DAYS
GROUP BY DATE(timestamp), interaction_type
ORDER BY date DESC, interaction_type;
```

### Eligibility Decision Analysis
```sql
SELECT 
    DATE(timestamp) as date,
    eligibility_flow,
    decision_step,
    COUNT(*) as decision_count
FROM your_catalog.your_schema.eligibility_decisions
WHERE timestamp >= current_date() - INTERVAL 7 DAYS
GROUP BY DATE(timestamp), eligibility_flow, decision_step
ORDER BY date DESC, decision_count DESC;
```

### Session Analytics
```sql
SELECT 
    DATE(session_start) as date,
    COUNT(DISTINCT session_id) as total_sessions,
    COUNT(DISTINCT member_id) as unique_members,
    AVG(total_interactions) as avg_interactions_per_session
FROM your_catalog.your_schema.member_sessions
WHERE session_start >= current_date() - INTERVAL 7 DAYS
GROUP BY DATE(session_start)
ORDER BY date DESC;
```

## 🔧 Connection Methods

The lakehouse service automatically tries multiple connection methods:

1. **PySpark** (for Databricks Compute Clusters)
   - Automatically available in Databricks environments
   - Uses Delta Lake for optimal performance

2. **SQL Warehouse** (for Databricks SQL Warehouses)  
   - Uses `databricks.sql` connector
   - Requires SQL warehouse configuration

3. **Local Logging** (fallback)
   - Logs to Streamlit interface when connections fail
   - Useful for development and testing

## 🛠️ Troubleshooting

### Issue: "Failed to initialize lakehouse service"
- **Solution**: Check your catalog and schema names in `DATABRICKS_CONFIG`
- **Check**: Verify permissions on the schema

### Issue: "SQL warehouse connection failed"
- **Solution**: Update the token in `lakehouse_service.py`
- **Check**: Verify SQL warehouse is running
- **Check**: Confirm warehouse endpoint and path are correct

### Issue: "Table creation failed"
- **Solution**: Grant `CREATE TABLE` permission on the schema
- **Check**: Verify Unity Catalog is enabled
- **Check**: Ensure schema exists

### Issue: Data not appearing in tables
- **Solution**: Check Databricks Apps compute configuration
- **Check**: Verify the app has access to the compute cluster or SQL warehouse
- **Check**: Look for error messages in the Streamlit interface

## 📋 Data Retention & Privacy

### Recommended Data Retention Policies
```sql
-- Create retention policy for AI interactions (90 days)
ALTER TABLE your_catalog.your_schema.ai_interactions 
SET TBLPROPERTIES ('delta.logRetentionDuration' = '90 days');

-- Create retention policy for eligibility decisions (7 years for compliance)
ALTER TABLE your_catalog.your_schema.eligibility_decisions
SET TBLPROPERTIES ('delta.logRetentionDuration' = '2555 days');

-- Create retention policy for sessions (1 year)
ALTER TABLE your_catalog.your_schema.member_sessions
SET TBLPROPERTIES ('delta.logRetentionDuration' = '365 days');
```

### Data Privacy Considerations
- **PII Protection**: Customer context is stored as JSON - consider encryption
- **Access Control**: Use Databricks RBAC to control access to sensitive tables
- **Audit Trail**: All tables include `created_at` timestamps for audit purposes
- **Compliance**: Retention policies help meet healthcare compliance requirements

## 🔄 Monitoring & Maintenance

### Monitor Table Growth
```sql
DESCRIBE EXTENDED your_catalog.your_schema.ai_interactions;
DESCRIBE EXTENDED your_catalog.your_schema.eligibility_decisions;
DESCRIBE EXTENDED your_catalog.your_schema.member_sessions;
```

### Vacuum Old Data (run monthly)
```sql
VACUUM your_catalog.your_schema.ai_interactions RETAIN 168 HOURS;
VACUUM your_catalog.your_schema.eligibility_decisions RETAIN 168 HOURS;
VACUUM your_catalog.your_schema.member_sessions RETAIN 168 HOURS;
```

## 📊 Dashboard Integration

The captured data can be used for:
- **Performance Analytics**: AI response times and usage patterns
- **Compliance Reporting**: Complete audit trail of eligibility decisions
- **Quality Assurance**: Review AI responses and decision accuracy
- **Usage Analytics**: Member engagement and session patterns
- **Business Intelligence**: Decision outcomes and trends

Connect your BI tools (Power BI, Tableau, Databricks Dashboards) to these tables for comprehensive reporting.
