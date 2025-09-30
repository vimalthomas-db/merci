# 🚀 MERCI Deployment Guide

This guide will help you deploy MERCI (Medicaid Eligibility Review and Connect Intelligence) to various platforms.

## Pre-Deployment Checklist

### 1. Configuration Validation
- [ ] All environment variables are set correctly
- [ ] Databricks SQL Warehouse connection tested
- [ ] Agent Bricks endpoint accessible
- [ ] All hardcoded credentials removed from code

### 2. Testing
- [ ] All eligibility flows tested (Pre-OBBBA and Post-OBBBA)
- [ ] AI assistant responding correctly
- [ ] Member search and selection working
- [ ] Database interactions functioning
- [ ] Session recording operational

### 3. Security
- [ ] No sensitive data in version control
- [ ] Environment variables properly configured
- [ ] Access tokens have appropriate scopes
- [ ] .gitignore includes all sensitive files

## Deployment Options

### Option 1: Databricks Apps (Recommended for Enterprise)

#### Prerequisites
- Databricks workspace with appropriate permissions
- SQL Warehouse running
- Agent Bricks endpoint deployed

#### Steps
1. **Prepare the code**:
   ```bash
   # Ensure all dependencies are in requirements.txt
   # Update app.yaml with correct configuration
   ```

2. **Upload to Databricks**:
   - Create a new Databricks App
   - Upload all project files
   - Configure environment variables in app settings

3. **Configure environment**:
   ```yaml
   # In Databricks App settings
   DATABRICKS_SERVER_HOSTNAME: your-hostname
   DATABRICKS_HTTP_PATH: your-warehouse-path
   DATABRICKS_ACCESS_TOKEN: your-token
   AGENT_BRICKS_API_ENDPOINT: your-endpoint
   AGENT_BRICKS_API_KEY: your-api-key
   ```

4. **Deploy and test**:
   - Deploy the app
   - Test all functionality
   - Monitor logs for any issues

### Option 2: Streamlit Cloud

#### Prerequisites
- GitHub repository with MERCI code
- Streamlit Cloud account

#### Steps
1. **Push to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial MERCI deployment"
   git push origin main
   ```

2. **Connect to Streamlit Cloud**:
   - Log into Streamlit Cloud
   - Connect your GitHub repository
   - Select the main branch

3. **Configure secrets**:
   ```toml
   # In Streamlit Cloud secrets
   [general]
   DATABRICKS_SERVER_HOSTNAME = "your-hostname"
   DATABRICKS_HTTP_PATH = "your-warehouse-path"
   DATABRICKS_ACCESS_TOKEN = "your-token"
   AGENT_BRICKS_API_ENDPOINT = "your-endpoint"
   AGENT_BRICKS_API_KEY = "your-api-key"
   ```

4. **Deploy**:
   - Deploy the app
   - Test functionality
   - Set up automatic deployments from main branch

### Option 3: Local/Server Deployment

#### Prerequisites
- Server with Python 3.8+ installed
- Network access to Databricks services
- Port 8501 accessible (or configure different port)

#### Steps
1. **Setup environment**:
   ```bash
   # Clone repository
   git clone [repository-url]
   cd csr_dashboard
   
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   ```bash
   # Copy template and edit
   cp environment_template.txt .env
   # Edit .env with your actual credentials
   ```

3. **Run application**:
   ```bash
   # Development
   streamlit run main_app.py
   
   # Production (with custom port)
   streamlit run main_app.py --server.port 8080 --server.address 0.0.0.0
   ```

4. **Setup as service** (Linux):
   ```bash
   # Create systemd service file
   sudo nano /etc/systemd/system/merci.service
   ```
   
   ```ini
   [Unit]
   Description=MERCI Healthcare Platform
   After=network.target
   
   [Service]
   Type=exec
   User=your-user
   WorkingDirectory=/path/to/csr_dashboard
   ExecStart=/path/to/venv/bin/streamlit run main_app.py --server.port 8080
   Restart=always
   
   [Install]
   WantedBy=multi-user.target
   ```
   
   ```bash
   # Enable and start service
   sudo systemctl enable merci.service
   sudo systemctl start merci.service
   ```

## Environment Configuration

### Development Environment
```bash
# .env.development
DEBUG_MODE=true
DATABRICKS_CATALOG_NAME=dev
DATABRICKS_SCHEMA_NAME=development
```

### Production Environment
```bash
# .env.production
DEBUG_MODE=false
DATABRICKS_CATALOG_NAME=main
DATABRICKS_SCHEMA_NAME=production
```

### Staging Environment
```bash
# .env.staging
DEBUG_MODE=false
DATABRICKS_CATALOG_NAME=staging
DATABRICKS_SCHEMA_NAME=test
```

## Monitoring and Maintenance

### Health Checks
- Monitor AI response times
- Check database connection status
- Verify eligibility flow completion rates
- Review error logs regularly

### Performance Optimization
- Monitor memory usage
- Check database query performance
- Optimize AI response caching
- Review session data storage

### Updates and Maintenance
1. **Regular Updates**:
   - Update Python dependencies monthly
   - Review and update eligibility rules as needed
   - Monitor Databricks service updates

2. **Backup Strategy**:
   - Regular database backups
   - Code versioning through Git
   - Configuration backup

3. **Security Maintenance**:
   - Rotate access tokens quarterly
   - Review user access permissions
   - Monitor for security updates

## Troubleshooting

### Common Deployment Issues

#### Issue: "Module not found" errors
**Solution**: Ensure all dependencies in requirements.txt are installed

#### Issue: Configuration validation fails
**Solution**: Check environment variable names match exactly

#### Issue: Databricks connection fails
**Solution**: Verify network access and credentials

#### Issue: AI responses not working
**Solution**: Check Agent Bricks endpoint and API key

### Performance Issues

#### Issue: Slow page loading
**Solution**: 
- Check database connection pooling
- Review AI response caching
- Optimize member search queries

#### Issue: High memory usage
**Solution**:
- Review session state usage
- Check for memory leaks in long-running sessions
- Consider connection cleanup

### Rollback Procedures

#### If deployment fails:
1. **Rollback to previous version**:
   ```bash
   git checkout [previous-commit-hash]
   # Or use your deployment platform's rollback feature
   ```

2. **Emergency fixes**:
   - Disable problematic features via configuration
   - Use feature flags if implemented
   - Contact support team

## Post-Deployment Validation

### Functionality Tests
- [ ] Member search works correctly
- [ ] Both eligibility flows complete successfully
- [ ] AI assistant responds appropriately
- [ ] Data recording functions properly
- [ ] All page navigation works smoothly

### Performance Tests
- [ ] Page load times under 3 seconds
- [ ] AI responses under 30 seconds
- [ ] Database queries optimized
- [ ] Memory usage stable

### Security Tests
- [ ] No sensitive data exposed in logs
- [ ] API endpoints properly secured
- [ ] User sessions handled correctly
- [ ] Data encryption working

## Support and Maintenance

### Regular Tasks
- Daily: Monitor error logs and system health
- Weekly: Review usage analytics and performance metrics
- Monthly: Update dependencies and security patches
- Quarterly: Review and update eligibility rules

### Emergency Contacts
- Technical Lead: [contact info]
- Databricks Support: [support channel]
- System Administrator: [contact info]

---

**MERCI Deployment Guide v1.0.0**
*Last updated: [current date]*
