# Implementation Guide - Cyber Incident Response AI Chatbot

## Quick Start Guide

This guide will walk you through setting up and deploying your AI-powered cyber incident response chatbot.

---

## Prerequisites

### Required Software
- **Python 3.9+** (for backend)
- **Node.js 16+** and npm (for frontend)
- **PostgreSQL 13+** (for database)
- **Redis 6+** (for caching)
- **Git** (for version control)

### Required API Keys
- **Anthropic API Key** (get from: https://console.anthropic.com/)
  - Alternative: OpenAI API key if using GPT-4

### Knowledge Required
- Basic Python and JavaScript
- RESTful API concepts
- React fundamentals
- Basic SQL

---

## Part 1: Backend Setup (Python/Flask)

### Step 1: Create Project Directory
```bash
mkdir cyber-incident-chatbot
cd cyber-incident-chatbot
mkdir backend frontend
```

### Step 2: Set Up Python Environment
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install flask flask-cors flask-sqlalchemy psycopg2-binary redis anthropic python-dotenv
```

Create `requirements.txt`:
```
flask==3.0.0
flask-cors==4.0.0
flask-sqlalchemy==3.1.1
psycopg2-binary==2.9.9
redis==5.0.1
anthropic==0.18.0
python-dotenv==1.0.0
```

### Step 4: Set Up Database
```bash
# Install PostgreSQL if not already installed
# macOS: brew install postgresql
# Ubuntu: sudo apt-get install postgresql
# Windows: Download from postgresql.org

# Start PostgreSQL service
# macOS: brew services start postgresql
# Ubuntu: sudo service postgresql start
# Windows: Use PostgreSQL Service

# Create database
psql postgres
CREATE DATABASE incident_db;
CREATE USER incident_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE incident_db TO incident_user;
\q
```

### Step 5: Configure Environment Variables
Create `.env` file in backend directory:
```env
FLASK_APP=app.py
FLASK_ENV=development
DATABASE_URL=postgresql://incident_user:your_secure_password@localhost/incident_db
REDIS_URL=redis://localhost:6379/0
ANTHROPIC_API_KEY=your_anthropic_api_key_here
SECRET_KEY=your_secret_key_for_sessions
```

### Step 6: Copy Backend Code
- Copy the `backend_api.py` file content
- Save as `app.py` in the backend directory
- Update database connection string in the code if needed

### Step 7: Initialize Database
```bash
python
>>> from app import app, db
>>> with app.app_context():
>>>     db.create_all()
>>> exit()
```

### Step 8: Run Backend Server
```bash
python app.py
# Server will start on http://localhost:5000
```

---

## Part 2: Frontend Setup (React)

### Step 1: Create React App
```bash
cd ../frontend
npx create-react-app .
```

### Step 2: Install Dependencies
```bash
npm install axios
```

### Step 3: Copy Frontend Files
- Create `src/components` directory
- Copy `IncidentChatbot.jsx` to `src/components/`
- Copy `IncidentChatbot.css` to `src/components/`

### Step 4: Update App.js
```javascript
// src/App.js
import React from 'react';
import IncidentChatbot from './components/IncidentChatbot';
import './App.css';

function App() {
  // In production, this would come from authentication
  const userId = 'user-123'; // Replace with actual user ID
  
  return (
    <div className="App">
      <IncidentChatbot userId={userId} technicalLevel="beginner" />
    </div>
  );
}

export default App;
```

### Step 5: Update App.css
```css
/* src/App.css */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.App {
  width: 100%;
  height: 100vh;
}
```

### Step 6: Configure Proxy for API
Update `package.json`:
```json
{
  "name": "cyber-incident-chatbot",
  "version": "0.1.0",
  "private": true,
  "proxy": "http://localhost:5000",
  ...
}
```

### Step 7: Run Frontend
```bash
npm start
# Application will open at http://localhost:3000
```

---

## Part 3: Testing the Application

### Test 1: Account Compromise
1. Start a conversation: "I think my email account was hacked"
2. Follow the diagnostic questions
3. Verify checklist appears with containment steps
4. Test checklist item completion

### Test 2: Phishing Detection
1. Start: "I received a suspicious email asking for my password"
2. Verify AI provides immediate containment advice
3. Check that response workflow is appropriate

### Test 3: Malware Infection
1. Start: "My computer is running very slow and showing pop-ups"
2. Verify diagnostic questions identify malware
3. Test disconnect network recommendation appears

---

## Part 4: Production Deployment

### Option A: Deploy to AWS

#### Backend (AWS Elastic Beanstalk)
```bash
# Install EB CLI
pip install awsebcli

# Initialize EB application
cd backend
eb init -p python-3.9 cyber-incident-backend

# Create environment
eb create production-env

# Deploy
eb deploy
```

#### Frontend (AWS Amplify or S3 + CloudFront)
```bash
# Build production version
npm run build

# Deploy to Amplify (or upload build folder to S3)
# Follow AWS Amplify console instructions
```

### Option B: Deploy to Heroku

#### Backend
```bash
cd backend

# Create Procfile
echo "web: python app.py" > Procfile

# Initialize git
git init
git add .
git commit -m "Initial commit"

# Create Heroku app
heroku create cyber-incident-backend

# Add PostgreSQL addon
heroku addons:create heroku-postgresql:hobby-dev

# Set environment variables
heroku config:set ANTHROPIC_API_KEY=your_key
heroku config:set SECRET_KEY=your_secret

# Deploy
git push heroku main
```

#### Frontend
```bash
cd frontend
npm run build

# Deploy to Netlify or Vercel
# Or use Heroku static buildpack
```

### Option C: Deploy to Google Cloud Platform

#### Backend (Cloud Run)
```bash
# Create Dockerfile in backend/
# Build and push
gcloud builds submit --tag gcr.io/PROJECT_ID/backend
gcloud run deploy --image gcr.io/PROJECT_ID/backend
```

#### Frontend (Firebase Hosting)
```bash
npm install -g firebase-tools
firebase init
firebase deploy
```

---

## Part 5: Advanced Features Implementation

### Feature 1: Add User Authentication

```python
# Install Flask-Login
pip install flask-login

# Add to app.py
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required

login_manager = LoginManager()
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)

@app.route('/api/login', methods=['POST'])
def login():
    # Implement login logic
    pass
```

### Feature 2: Add Email Notifications

```python
# Install SendGrid
pip install sendgrid

# Add notification function
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

def send_incident_alert(user_email, incident_type):
    message = Mail(
        from_email='alerts@yourapp.com',
        to_emails=user_email,
        subject=f'New {incident_type} Incident Detected',
        html_content=f'<strong>Action Required: {incident_type}</strong>'
    )
    try:
        sg = SendGridAPIClient(os.environ.get('SENDGRID_API_KEY'))
        response = sg.send(message)
    except Exception as e:
        print(e)
```

### Feature 3: Add Analytics Dashboard

```javascript
// Install Chart.js
npm install chart.js react-chartjs-2

// Create AnalyticsDashboard.jsx
import { Line, Bar } from 'react-chartjs-2';

const AnalyticsDashboard = ({ incidentData }) => {
  // Visualize incidents over time
  // Show common incident types
  // Display resolution times
};
```

### Feature 4: Integrate Threat Intelligence

```python
# Add VirusTotal API integration
pip install vt-py

import vt

def check_url_safety(url):
    client = vt.Client(os.environ.get('VT_API_KEY'))
    url_id = vt.url_id(url)
    url_info = client.get_object(f"/urls/{url_id}")
    return url_info.last_analysis_stats
```

---

## Part 6: Monitoring & Maintenance

### Set Up Logging
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Log all incidents
logger.info(f"New incident created: {incident_id}")
```

### Set Up Error Tracking
```bash
# Install Sentry
pip install sentry-sdk[flask]

# Add to app.py
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration

sentry_sdk.init(
    dsn="your_sentry_dsn",
    integrations=[FlaskIntegration()]
)
```

### Monitor API Usage
```python
from functools import wraps
import time

def track_api_usage(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        start_time = time.time()
        result = f(*args, **kwargs)
        duration = time.time() - start_time
        logger.info(f"API call to {f.__name__} took {duration:.2f}s")
        return result
    return decorated_function

@app.route('/api/chat', methods=['POST'])
@track_api_usage
def chat():
    # existing code
```

---

## Part 7: Testing & Quality Assurance

### Unit Tests
```python
# tests/test_incident_classification.py
import unittest
from app import classify_incident

class TestIncidentClassification(unittest.TestCase):
    def test_account_compromise_detection(self):
        message = "Someone logged into my account from Russia"
        result = classify_incident(message, [])
        self.assertEqual(result['incident_type'], 'account_compromise')
        self.assertGreater(result['confidence'], 0.7)
```

### Integration Tests
```javascript
// frontend/src/tests/Chatbot.test.js
import { render, screen, fireEvent } from '@testing-library/react';
import IncidentChatbot from '../components/IncidentChatbot';

test('sends message and receives response', async () => {
  render(<IncidentChatbot userId="test-user" />);
  const input = screen.getByPlaceholderText('Describe what happened...');
  fireEvent.change(input, { target: { value: 'Test message' } });
  const sendButton = screen.getByText('Send');
  fireEvent.click(sendButton);
  // Assert response appears
});
```

---

## Part 8: Cost Optimization

### Reduce AI API Costs
1. **Implement Response Caching**
   - Cache common questions and responses in Redis
   - Cache incident classification results

2. **Use Streaming for Long Responses**
   ```python
   response = claude_client.messages.create(
       model="claude-sonnet-4-20250514",
       max_tokens=2000,
       stream=True,
       messages=messages
   )
   for chunk in response:
       # Send chunks to frontend via WebSocket
   ```

3. **Implement Rate Limiting**
   ```python
   from flask_limiter import Limiter
   
   limiter = Limiter(app, key_func=lambda: request.remote_addr)
   
   @app.route('/api/chat')
   @limiter.limit("20 per minute")
   def chat():
       pass
   ```

---

## Part 9: Security Hardening

### Essential Security Measures
1. **Enable HTTPS** (use Let's Encrypt for free SSL)
2. **Sanitize User Input**
   ```python
   import bleach
   
   def sanitize_input(text):
       return bleach.clean(text, strip=True)
   ```
3. **Implement CORS Properly**
   ```python
   CORS(app, resources={
       r"/api/*": {
           "origins": ["https://yourdomain.com"],
           "methods": ["GET", "POST", "PATCH"]
       }
   })
   ```
4. **Use Environment Variables for Secrets**
5. **Implement Rate Limiting**
6. **Add Request Validation**

---

## Part 10: Scaling Guidelines

### Horizontal Scaling
- Use load balancer (AWS ALB, nginx)
- Deploy multiple backend instances
- Use managed database (AWS RDS, Google Cloud SQL)

### Database Optimization
- Add indexes on frequently queried fields
- Implement connection pooling
- Use read replicas for analytics queries

### Caching Strategy
- Cache incident checklists (rarely change)
- Cache AI responses for common questions
- Use CDN for static assets

---

## Troubleshooting Common Issues

### Issue 1: "Connection refused" when frontend calls backend
**Solution**: Check CORS settings and ensure backend is running on correct port

### Issue 2: AI responses are slow
**Solution**: 
- Use streaming responses
- Implement response caching
- Consider using Claude Haiku for faster responses

### Issue 3: Database connection errors
**Solution**: 
- Verify PostgreSQL is running
- Check connection string in .env
- Ensure database user has correct permissions

### Issue 4: High API costs
**Solution**:
- Implement aggressive caching
- Use shorter prompts
- Batch similar requests
- Consider self-hosted LLM for common queries

---

## Next Steps & Roadmap

### Phase 1 (Weeks 1-4): MVP
- ✅ Basic chatbot functionality
- ✅ Core incident types
- ✅ Simple response checklists
- ✅ Incident logging

### Phase 2 (Weeks 5-8): Enhanced Features
- [ ] User authentication
- [ ] Advanced analytics dashboard
- [ ] Email notifications
- [ ] Export incident reports (PDF)
- [ ] Multi-language support

### Phase 3 (Weeks 9-12): Enterprise Features
- [ ] Multi-tenant support
- [ ] Team collaboration features
- [ ] SIEM integrations
- [ ] Custom workflow builder
- [ ] Compliance reporting (SOC 2, GDPR)

### Phase 4 (Ongoing): Advanced AI
- [ ] Automated threat detection
- [ ] Predictive analytics
- [ ] Voice interface
- [ ] Mobile apps (iOS/Android)

---

## Support & Resources

### Documentation
- Anthropic Claude API: https://docs.anthropic.com
- Flask Documentation: https://flask.palletsprojects.com
- React Documentation: https://react.dev

### Community
- GitHub Issues: [Create repository and add link]
- Discord Server: [Set up community]
- Email Support: support@yourapp.com

### Contributing
See CONTRIBUTING.md for guidelines on:
- Adding new incident types
- Improving AI prompts
- Submitting bug fixes
- Proposing new features

---

## License & Legal

This implementation guide is for educational purposes. When deploying:
- Ensure compliance with data protection laws (GDPR, CCPA)
- Add appropriate terms of service
- Include privacy policy
- Consider liability insurance for security advice
- Consult legal counsel for enterprise deployments

---

## Contact Information

**Developer**: [Your Name]
**Email**: [your-email@example.com]
**Website**: [yourwebsite.com]
**GitHub**: [github.com/yourusername]

---

**Last Updated**: February 2026
**Version**: 1.0.0
