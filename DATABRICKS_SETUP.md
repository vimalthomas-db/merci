# Databricks Table Setup Guide

## Important: Databricks Apps Configuration

**⚠️ If you're getting "PySpark not available" in Databricks Apps:**

### Configure Compute Resources

1. **Edit App Configuration:**
   - Go to your Databricks workspace
   - Find your deployed app 
   - Click **"Configure"** or **"Settings"**

2. **Attach Compute:**
   - Select **"Compute"** or **"Cluster"** tab
   - Choose one of:
     - **Existing cluster** (with Spark runtime)
     - **SQL warehouse** (for SQL queries)
     - **Create new cluster** (recommended: ML runtime or Standard)

3. **Restart App:**
   - Save configuration
   - Restart the app
   - PySpark should now be available

---

## Required Table Schema

Create your Databricks table with the following expected columns. You can customize the column names by updating the `COLUMN_MAPPING` in `main_app.py`.

### Unity Catalog Structure
Databricks uses the following hierarchy:
- **Catalog** (e.g., `main`, `hive_metastore`)
- **Schema** (e.g., `default`, `healthcare_db`)
- **Table** (e.g., `medicaid_members`)

Full table path: `catalog.schema.table`

### Table: `main.default.medicaid_members`

```sql
CREATE TABLE main.default.medicaid_members (
    member_id STRING,
    first_name STRING,
    last_name STRING, 
    date_of_birth DATE,
    phone_number STRING,
    email_address STRING,
    street_address STRING,
    city STRING,
    state_code STRING,
    ssn STRING,
    plan_type STRING,
    plan_name STRING,
    coverage_start_date DATE,
    monthly_premium DECIMAL(10,2),
    annual_household_income DECIMAL(12,2),
    household_size INTEGER,
    enrollment_status STRING,
    last_modified_date TIMESTAMP,
    next_renewal_date DATE,
    gender STRING
) USING DELTA;
```

## Configuration Steps

### 1. Update Database Configuration
In `main_app.py`, update lines 12-16:

```python
DATABRICKS_CONFIG = {
    "catalog_name": "your_catalog_name",   # e.g., "main", "hive_metastore"
    "schema_name": "your_schema_name",     # e.g., "healthcare_db", "default"
    "table_name": "your_table_name",      # e.g., "medicaid_members"
}
```

### Common Catalog Options:
- **`main`** - Default Unity Catalog
- **`hive_metastore`** - Legacy Hive metastore
- **Custom catalogs** - Your organization's catalog name

### 2. Update Column Mapping
If your column names are different, update the `COLUMN_MAPPING` in `main_app.py` (lines 19-40):

```python
COLUMN_MAPPING = {
    'member_id': 'your_member_id_column',
    'first_name': 'your_first_name_column', 
    'last_name': 'your_last_name_column',
    # ... update other mappings as needed
}
```

## Sample Data Insert

```sql
INSERT INTO main.default.medicaid_members VALUES
('MEM123456789', 'John', 'Smith', '1985-03-15', '555-123-4567', 'john.smith@email.com', 
 '123 Main St', 'Baton Rouge', 'LA', '123-45-6789', 'Medicaid Expansion', 
 'Louisiana Medicaid', '2024-01-01', 0.00, 25000.00, 2, 'Active', 
 current_timestamp(), '2025-01-01', 'Male'),
 
('MEM987654321', 'Jane', 'Doe', '1992-07-22', '555-987-6543', 'jane.doe@email.com',
 '456 Oak Ave', 'New Orleans', 'LA', '987-65-4321', 'Pregnancy Medicaid',
 'Louisiana Medicaid', '2024-11-01', 0.00, 18000.00, 1, 'Active',
 current_timestamp(), '2025-02-01', 'Female');
```

## Search Functionality

The app supports searching by:
- **Member ID**: Exact match on member_id column
- **Name**: Partial match on first_name + last_name
- **Phone**: Partial match on phone_number (digits only)
- **SSN**: Exact match on ssn column (digits only)

## Features

✅ **Real-time database search**  
✅ **Configurable column mapping**  
✅ **Safe SQL queries** with proper escaping  
✅ **Error handling** with fallback to sample data  
✅ **Multiple result handling**  
✅ **Data type conversion** (dates, numbers, etc.)

## Troubleshooting

### Databricks Apps Issues

#### "PySpark not available" Error
**Cause:** Databricks Apps doesn't have compute resources attached.

**Solution:**
1. In Databricks workspace, go to **Apps** section
2. Find your app and click **Configure**
3. Go to **Compute** tab
4. Select or create a cluster:
   - **Recommended:** ML runtime or Standard runtime
   - **Alternative:** SQL warehouse for basic queries
5. **Save** and **restart** the app

#### Compute Cluster Recommendations
- **Runtime:** 
  - Databricks Runtime 13.0+ (includes PySpark)
  - ML Runtime (best for data apps)
- **Node type:** Standard_DS3_v2 or similar (cost-effective)
- **Workers:** 1-2 (sufficient for CSR dashboard)

### Connection Issues
- Ensure your Databricks app has access to the catalog/schema/table
- Check available catalogs: `SHOW CATALOGS`
- Check available schemas: `SHOW SCHEMAS IN your_catalog`
- Check that the table exists: `SHOW TABLES IN your_catalog.your_schema`
- Verify column names: `DESCRIBE your_catalog.your_schema.your_table`
- Test table access: `SELECT COUNT(*) FROM your_catalog.your_schema.your_table`

### Unity Catalog Permissions
- Ensure you have `USE CATALOG` permission on the catalog
- Ensure you have `USE SCHEMA` permission on the schema  
- Ensure you have `SELECT` permission on the table
- Check permissions: `SHOW GRANT ON TABLE your_catalog.your_schema.your_table`

### App Configuration Checklist
- ✅ App has compute cluster attached
- ✅ Cluster has Spark/PySpark runtime
- ✅ Cluster is running
- ✅ Table exists with correct name
- ✅ Permissions are granted
- ✅ App configuration matches table schema

### Search Not Working
- Check column mapping in `COLUMN_MAPPING`
- Verify data exists: `SELECT COUNT(*) FROM your_catalog.your_schema.your_table`
- Check error messages in the Streamlit app

### Performance
- Consider adding indexes on frequently searched columns:
  ```sql
  -- Note: Index syntax may vary depending on your Databricks setup
  CREATE INDEX idx_member_id ON your_catalog.your_schema.your_table (member_id);
  CREATE INDEX idx_name ON your_catalog.your_schema.your_table (first_name, last_name);
  ```
- For Delta tables, consider Z-ordering for better performance:
  ```sql
  OPTIMIZE your_catalog.your_schema.your_table ZORDER BY (member_id, first_name, last_name);
  ```

## Security Notes

- ✅ The app uses parameterized queries to prevent SQL injection
- ✅ Search results are limited (10 max for name/phone searches)
- ✅ Sensitive data like SSN is handled securely
- ⚠️  Ensure proper access controls on your Databricks table
- ⚠️  Consider data masking for sensitive fields in production

---

Once your table is set up, the CSR Dashboard will automatically connect to your real member data instead of using sample data!
