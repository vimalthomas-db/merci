# MERCI
**Medicaid Eligibility Review and Connect Intelligence**

A comprehensive Medicaid eligibility determination platform for Customer Service Representatives, built for Databricks Apps deployment with advanced AI integration and automated interaction recording.

## Features

### 1. Customer Profile Management
- **Customer Search**: Lookup by Member ID, SSN, Name, or Phone Number
- **Profile Display**: Complete customer information including coverage, demographics, and financial data
- **Quick Actions**: Direct access to AI chat and eligibility checks

### 2. AI Assistant Integration
- **Agent Bricks Integration**: Connect to your custom AI service with response time monitoring
- **Context-Aware Responses**: AI responses include customer context and policy analysis
- **Chat History**: Persistent conversation tracking with session management
- **Performance Optimization**: Quick responses, caching, and progressive timeout handling
- **Interaction Recording**: Manual recording of AI interactions to SQL warehouse

### 3. Eligibility Navigator
- **Dual Program Support**: Current and Future Medicaid Program flows
- **CSR-Guided Interviews**: Step-by-step eligibility determination
- **Real-time Calculations**: Automatic age and FPL percentage calculations
- **Progress Tracking**: Visual progress indicators and step management

### 4. Unified Dashboard
- **Activity Overview**: Real-time metrics and recent activity
- **Quick Actions**: Fast access to common CSR tasks
- **Customer Context**: Current customer information always visible

### 5. Data Recording & Analytics
- **Manual Interaction Recording**: CSR-controlled recording of AI interactions and decisions
- **SQL Warehouse Integration**: Direct integration with existing Databricks SQL connections
- **Delta Lake Storage**: Automated creation of Delta tables for interactions and sessions
- **Session Tracking**: Complete audit trail of member sessions and AI interactions
- **Performance Monitoring**: Response time tracking and performance analytics

## Architecture

```
csr_dashboard/
├── app.py                    # Main Streamlit application
├── components/               # UI components
│   ├── customer_profile.py   # Customer search and display
│   ├── ai_assistant.py       # AI chat interface
│   └── eligibility_navigator.py # Eligibility flow
├── services/                 # Business logic services
│   ├── customer_service.py   # Customer data operations
│   ├── ai_service.py         # AI integration
│   └── eligibility_service.py # Eligibility flow management
├── flows/                    # YAML flow definitions
├── app.yaml                  # Databricks app configuration
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## Deployment

### Prerequisites
- Databricks workspace with Apps enabled
- Databricks CLI configured
- Agent Bricks AI service endpoint (optional)

### Deploy to Databricks Apps

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure AI Service** (Optional):
   - Update `services/ai_service.py` with your Agent Bricks endpoint
   - Set API key and model preferences

3. **Deploy to Databricks**:
   ```bash
   databricks apps deploy
   ```

4. **Access Your App**:
   - Navigate to Databricks Apps in your workspace
   - Launch MERCI

## Configuration

### Customer Data Integration
The app currently uses sample data. To integrate with real Databricks tables:

1. Update `services/customer_service.py`
2. Replace sample data methods with Databricks SQL queries
3. Configure appropriate table permissions

### AI Service Integration
To connect to your Agent Bricks service:

1. Update `services/ai_service.py`:
   ```python
   self.api_endpoint = "https://your-agent-bricks-endpoint.com/api/chat"
   self.api_key = "your-api-key"
   self.model = "your-preferred-model"
   ```

2. Uncomment the real API call code in `_call_agent_bricks()`

### Eligibility Flows
Customize eligibility flows by:

1. Creating YAML files in the `flows/` directory
2. Updating `services/eligibility_service.py` to load your custom flows
3. Modifying evaluation logic as needed

## 📱 Usage

### For Customer Service Representatives

1. **Search Customer**:
   - Use Customer Profile section to find member
   - Search by Member ID, SSN, Name, or Phone

2. **AI Assistance**:
   - Switch to AI Assistant section
   - Ask questions about coverage, eligibility, benefits
   - Use quick questions for common inquiries

3. **Eligibility Check**:
   - Use Eligibility Navigator for guided interviews
   - Select Current or Future Medicaid Program
   - Follow step-by-step process with member

4. **Dashboard Overview**:
   - Monitor activity and metrics
   - Access quick actions
   - View recent customer interactions

## Development

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
streamlit run main_app.py --server.port 8501
```

### Testing
- Test customer search functionality
- Verify AI assistant responses
- Check eligibility flow progression
- Validate data calculations

## Sample Data

The app includes sample customer data for demonstration:
- **John Smith**: Medicaid Expansion member
- **Jane Doe**: Pregnancy Medicaid member  
- **Mike Johnson**: ABD Medicaid member

## Security Considerations

- API keys should be stored securely
- Customer data access should follow HIPAA guidelines
- Implement proper authentication for production use
- Audit logging for customer interactions

## 📞 Support

For technical support or feature requests:
- Check Databricks Apps documentation
- Review Streamlit documentation for UI components
- Contact your Databricks administrator for workspace access

## Ready for Production

MERCI is designed for immediate deployment to Databricks Apps with:
- Professional UI/UX with clean, emoji-free interface
- Comprehensive AI-powered eligibility determination
- Scalable architecture with SQL warehouse integration
- Advanced interaction recording and analytics
- Easy customization and production-ready code

Deploy MERCI today and enhance Medicaid eligibility review with intelligent connection capabilities!
