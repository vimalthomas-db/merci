# 🏥 MERCI - Medicaid Eligibility Review and Connect Intelligence

![MERCI Logo](https://img.shields.io/badge/MERCI-Healthcare%20Platform-blue?style=for-the-badge&logo=healthcare&logoColor=white)
![Version](https://img.shields.io/badge/version-1.0.0-green?style=flat-square)
![Python](https://img.shields.io/badge/python-3.8+-blue?style=flat-square)
![Streamlit](https://img.shields.io/badge/streamlit-1.28+-red?style=flat-square)

A comprehensive, AI-powered Streamlit dashboard for Louisiana Customer Service Representatives (CSRs) to determine Medicaid eligibility through an intelligent questionnaire system powered by Agent Bricks AI.

## 🎯 Overview

MERCI revolutionizes Medicaid eligibility determination by providing CSRs with:

- 🔍 **Smart Member Search**: Find members instantly by ID, name, phone, or email
- 📋 **Intelligent Questionnaire**: Dynamic, rule-based eligibility assessment
- 🤖 **AI-Powered Assistance**: Agent Bricks integration for policy guidance
- 📊 **Dual Rule Support**: Both current (Pre-OBBBA) and future (Post-OBBBA) rules
- 💾 **Session Recording**: Complete interaction logging for quality assurance
- ⚡ **Real-time Decisions**: Instant eligibility determinations with explanations

## 🏥 Key Features

### 1. **Member Management Dashboard**
- **Universal Search**: Search across member ID, name, phone, email
- **Quick Selection**: Dropdown interface with member details sidebar
- **Profile Overview**: Comprehensive member information display
- **Session Continuity**: Maintains selected member across pages

### 2. **Smart Eligibility Questionnaire**
- **Pre-OBBBA Flow**: Current Louisiana Medicaid eligibility rules
- **Post-OBBBA Flow**: Future rules under proposed legislation
- **Dynamic Routing**: Questions adapt based on previous responses
- **Progress Tracking**: Clear step-by-step progression
- **Auto-scroll**: Smooth navigation experience

### 3. **Agent Bricks AI Assistant**
- **Context-Aware**: Understands current member and eligibility status
- **Policy Expert**: Trained on Louisiana Medicaid regulations
- **Real-time Analysis**: Live reasoning about eligibility decisions
- **Performance Monitoring**: Response time tracking and optimization
- **Quick Responses**: Cached answers for common questions

### 4. **Comprehensive Decision Categories**
- **Child Medicaid**: Under 19 years old
- **Adult Expansion**: Ages 19-64 with income qualifications
- **Pregnancy Medicaid**: Coverage for pregnant women
- **ABD Medicaid**: Aged, Blind, and Disabled coverage
- **Long-Term Care**: Nursing home and community care
- **Work Requirements**: Post-OBBBA employment evaluations

### 5. **Data Management & Quality Assurance**
- **Session Tracking**: Complete user journey recording
- **Interaction Logging**: AI conversations and decisions
- **Manual Recording**: "Record Interaction" button for quality control
- **Delta Lake Integration**: Secure data storage in Databricks

## 🚀 Quick Start

### Prerequisites

```bash
# System Requirements
Python 3.8 or higher
Databricks workspace with SQL Warehouse
Agent Bricks endpoint access
Git (for version control)
```

### Installation

1. **Clone the repository**:
   ```bash
   git clone [your-repo-url]
   cd csr_dashboard
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   ```bash
   # Copy the template and fill in your values
   cp environment_template.txt .env
   # Edit .env with your actual Databricks and Agent Bricks credentials
   ```

4. **Run the application**:
   ```bash
   streamlit run main_app.py
   ```

5. **Access MERCI**:
   - Open your browser to `http://localhost:8501`
   - Select a member and start the eligibility assessment!

## ⚙️ Configuration Guide

MERCI uses a secure configuration system that loads settings from environment variables. **Never commit actual credentials to version control.**

### Environment Variables Setup

Create a `.env` file in your project root:

```bash
# === DATABRICKS SQL WAREHOUSE ===
DATABRICKS_SERVER_HOSTNAME=your-databricks-hostname.azuredatabricks.net
DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/your-warehouse-id
DATABRICKS_ACCESS_TOKEN=your-databricks-access-token

# === AGENT BRICKS AI SERVICE ===
AGENT_BRICKS_API_ENDPOINT=https://your-databricks-hostname.azuredatabricks.net/serving-endpoints/your-endpoint/invocations
AGENT_BRICKS_API_KEY=your-agent-bricks-api-key

# === DATABASE SETTINGS (Optional) ===
DATABRICKS_CATALOG_NAME=main
DATABRICKS_SCHEMA_NAME=default

# === APPLICATION SETTINGS (Optional) ===
DEBUG_MODE=false
```

### Getting Your Credentials

**For detailed instructions, see `environment_template.txt`**

1. **Databricks Server Hostname**: From your workspace URL
2. **HTTP Path**: SQL Warehouses → Your Warehouse → Connection Details
3. **Access Token**: User Settings → Access Tokens → Generate New Token
4. **Agent Bricks Endpoint**: Machine Learning → Serving → Your Endpoint

### Configuration Validation

MERCI automatically validates your configuration on startup and will show helpful error messages if something is missing or incorrect.

## 🏗️ Architecture & Project Structure

### File Structure

```
csr_dashboard/
├── 📱 main_app.py                    # Main Streamlit application
├── ⚙️ config.py                     # Configuration management
├── 🔧 services/
│   ├── 🤖 ai_service.py             # Agent Bricks AI integration
│   ├── 👥 customer_service.py       # Member data management  
│   └── 📋 eligibility_service.py    # Core eligibility logic
├── 🎨 components/
│   └── 💬 ai_assistant.py           # AI chat interface
├── 📄 flows/
│   ├── 📋 current_medicaid.yaml     # Pre-OBBBA eligibility rules
│   └── 📋 future_medicaid.yaml      # Post-OBBBA eligibility rules
├── 📚 README.md                     # This documentation
├── 🛠️ requirements.txt              # Python dependencies
├── 🌍 environment_template.txt      # Configuration template
├── 🚫 .gitignore                    # Git ignore rules
└── 📊 app.yaml                      # Databricks App config
```

### Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Frontend** | Streamlit | Web application framework |
| **AI Engine** | Agent Bricks | Policy-aware AI assistant |
| **Database** | Databricks SQL Warehouse | Member data & logging |
| **Storage** | Delta Lake | Structured data tables |
| **Config** | YAML + Python | Eligibility rules & settings |
| **Deployment** | Databricks Apps | Cloud hosting platform |

### Data Flow

```
Member Search → Eligibility Assessment → AI Analysis → Decision Recording
     ↓               ↓                      ↓              ↓
Customer Service → Eligibility Service → AI Service → Database Logging
```

## 📋 Usage Guide

### For Customer Service Representatives

#### Step 1: Select a Member
1. On the **Dashboard & Member Search** page
2. Use the dropdown to search and select a member
3. Review member details in the sidebar
4. Navigate to **AI Assistant & Eligibility**

#### Step 2: Choose Eligibility Flow
- **Pre-OBBBA**: Current Louisiana Medicaid rules
- **Post-OBBBA**: Future rules under proposed legislation
- **Start Over**: Reset and begin new assessment

#### Step 3: Complete the Questionnaire
1. Answer questions step-by-step
2. Questions adapt based on your responses
3. Page automatically scrolls to keep questionnaire in view
4. Progress through residency → citizenship → income → category-specific questions

#### Step 4: Review the Decision
- Get immediate eligibility determination
- See concise decision summary (under 100 words)
- Understand next steps for the member

#### Step 5: Get AI Analysis (Optional)
- Click **"Reason with AI"** for detailed policy analysis
- AI provides context-aware explanations
- Ask follow-up questions in the AI assistant

#### Step 6: Record the Interaction
- Click **"Record Interaction"** to save session data
- All conversations and decisions are logged
- Data is stored securely in Databricks SQL Warehouse

### For Administrators

#### Monitoring Usage
- Review session logs in the SQL warehouse
- Monitor AI response times and performance
- Track eligibility decision patterns

#### Updating Eligibility Rules
1. Edit YAML files in the `flows/` directory
2. Test changes thoroughly
3. Deploy updates to production

#### Managing Data
- Access member data through SQL warehouse
- Run quality assurance reports
- Monitor system performance metrics

## 🔧 Development Guide

### Setting Up Development Environment

```bash
# Clone and setup
git clone [your-repo-url]
cd csr_dashboard
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Setup environment
cp environment_template.txt .env
# Edit .env with your development credentials

# Run in development mode
export DEBUG_MODE=true
streamlit run main_app.py
```

### Code Standards

- **Docstrings**: Use comprehensive docstrings for all functions and classes
- **Type Hints**: Include type annotations for better code clarity
- **Error Handling**: Implement robust error handling with user-friendly messages
- **Configuration**: Use the config system, never hardcode credentials
- **Logging**: Use Streamlit's built-in messaging for user feedback

### Adding New Features

#### 1. New Eligibility Rules
```yaml
# Edit flows/current_medicaid.yaml or flows/future_medicaid.yaml
- id: NEW_STEP
  title: "New Eligibility Check"
  question:
    type: select
    prompt: "New eligibility question?"
    options: ["Yes", "No"]
  next:
    "Yes": NEXT_STEP
    "No": DIFFERENT_STEP
```

#### 2. New AI Features
```python
# In services/ai_service.py
def new_ai_feature(self, context: Dict[str, Any]) -> str:
    """Add new AI functionality"""
    # Implementation here
```

#### 3. New Database Tables
```python
# In main_app.py or customer_service.py
cursor.execute(f"""
    CREATE TABLE IF NOT EXISTS {catalog_schema}.new_table (
        id STRING,
        data STRING,
        created_at TIMESTAMP
    ) USING DELTA
""")
```

## 🚀 Deployment Options

### Option 1: Databricks Apps (Recommended)

```yaml
# app.yaml configuration
name: merci-eligibility-platform
description: MERCI - Medicaid Eligibility Review and Connect Intelligence
```

1. Upload code to Databricks workspace
2. Configure environment variables in app settings
3. Deploy and access via Databricks URL

### Option 2: Streamlit Cloud

1. Connect GitHub repository to Streamlit Cloud
2. Add secrets in Streamlit Cloud dashboard
3. Deploy with automatic updates from main branch

## 📊 Monitoring & Analytics

### Real-time Metrics
- AI response times (displayed in UI)
- Eligibility decision patterns
- Session completion rates
- Error rates and types

### Database Tables Created
| Table | Purpose | Key Fields |
|-------|---------|------------|
| `ai_interactions` | AI conversation logs | session_id, user_question, ai_response, timestamp |
| `member_sessions` | Session tracking | session_id, member_id, start_time, total_interactions |

## 🔒 Security & Compliance

### Data Protection
- Environment-based configuration (no hardcoded credentials)
- Secure token management
- Delta Lake encryption at rest
- HTTPS-only communication with APIs

### Access Control
- Databricks workspace-based authentication
- Token-based API access with proper scoping
- Session-based user tracking
- Audit trail through interaction logging

## 🤝 Contributing

We welcome contributions to MERCI! Please follow these guidelines:

### Development Workflow
1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature/new-feature`
3. **Follow** coding standards and add tests
4. **Update** documentation as needed
5. **Submit** a pull request with detailed description

## 📞 Support & Troubleshooting

### Common Issues

**Issue**: "Configuration validation failed"
**Solution**: Check your environment variables match the template exactly

**Issue**: "Agent Bricks API call failed: 403 Forbidden"
**Solution**: Verify your API key and endpoint URL are correct

**Issue**: "Failed to connect to Databricks SQL Warehouse"
**Solution**: Check server hostname, HTTP path, and access token

### Getting Help
1. Check the `environment_template.txt` for configuration guidance
2. Review error messages in the Streamlit interface
3. Examine browser console for JavaScript errors
4. Verify Databricks workspace permissions

## 📜 License

**MERCI - Medicaid Eligibility Review and Connect Intelligence**
Healthcare AI Platform v1.0.0

Built with ❤️ for Louisiana Medicaid Customer Service Representatives

---

*"Making Medicaid eligibility determination intelligent, efficient, and accurate."*

![Built with Streamlit](https://img.shields.io/badge/Built%20with-Streamlit-red?style=flat-square&logo=streamlit)
![Powered by Databricks](https://img.shields.io/badge/Powered%20by-Databricks-orange?style=flat-square)
![AI by Agent Bricks](https://img.shields.io/badge/AI%20by-Agent%20Bricks-blue?style=flat-square)
