# Cyber Incident Response Chatbot - Backend API (Python/Flask)
# This is a sample implementation showing core functionality

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import anthropic
import os
import uuid

app = Flask(__name__)
CORS(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:password@localhost/incident_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Initialize Anthropic client
claude_client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

# ============================================================================
# DATABASE MODELS
# ============================================================================

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = db.Column(db.String(255), unique=True, nullable=False)
    name = db.Column(db.String(255))
    technical_level = db.Column(db.String(20), default='beginner')  # beginner, intermediate, advanced
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    incidents = db.relationship('Incident', backref='user', lazy=True)

class Incident(db.Model):
    __tablename__ = 'incidents'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    type = db.Column(db.String(50))  # account_compromise, malware, phishing, etc.
    severity = db.Column(db.String(20))  # critical, high, medium, low
    status = db.Column(db.String(20), default='open')  # open, in_progress, resolved, escalated
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolution_summary = db.Column(db.Text)
    checklist_progress = db.Column(db.JSON)  # Store progress as JSON
    conversations = db.relationship('Conversation', backref='incident', lazy=True)

class Conversation(db.Model):
    __tablename__ = 'conversations'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    incident_id = db.Column(db.String(36), db.ForeignKey('incidents.id'), nullable=True)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime)
    messages = db.Column(db.JSON)  # Store conversation history
    context = db.Column(db.JSON)  # Store current context

# ============================================================================
# INCIDENT RESPONSE KNOWLEDGE BASE
# ============================================================================

INCIDENT_TYPES = {
    "account_compromise": {
        "name": "Account Compromise",
        "diagnostic_questions": [
            "Have you noticed unauthorized login attempts or successful logins from unfamiliar locations?",
            "Are you unable to access your account with your usual credentials?",
            "Have you received password reset emails you didn't request?",
            "Do you see unfamiliar activities or transactions in your account?"
        ],
        "checklist": {
            "containment": [
                {"action": "Immediately change your password from a secure device", "priority": "critical", "estimated_time": "2 min"},
                {"action": "Log out of all active sessions on all devices", "priority": "critical", "estimated_time": "3 min"},
                {"action": "Enable two-factor authentication (2FA/MFA)", "priority": "critical", "estimated_time": "5 min"},
                {"action": "Review recent account activity and revoke suspicious sessions", "priority": "high", "estimated_time": "10 min"}
            ],
            "investigation": [
                {"action": "Check for unauthorized changes (email, phone, recovery options)", "priority": "high", "estimated_time": "5 min"},
                {"action": "Review linked accounts and connected applications", "priority": "medium", "estimated_time": "10 min"},
                {"action": "Check for suspicious emails or messages sent from your account", "priority": "high", "estimated_time": "10 min"}
            ],
            "eradication": [
                {"action": "Remove any unauthorized access permissions or API keys", "priority": "high", "estimated_time": "5 min"},
                {"action": "Scan your device for malware/keyloggers", "priority": "high", "estimated_time": "30 min"},
                {"action": "Update security questions with answers only you know", "priority": "medium", "estimated_time": "5 min"}
            ],
            "recovery": [
                {"action": "Notify the service provider about the compromise", "priority": "high", "estimated_time": "10 min"},
                {"action": "Monitor your account for suspicious activity for 30 days", "priority": "medium", "estimated_time": "ongoing"},
                {"action": "Change passwords on other accounts that used the same password", "priority": "high", "estimated_time": "20 min"}
            ],
            "prevention": [
                {"action": "Use a password manager to create unique, strong passwords", "priority": "medium", "estimated_time": "15 min"},
                {"action": "Enable security alerts and login notifications", "priority": "medium", "estimated_time": "5 min"},
                {"action": "Review and update recovery options regularly", "priority": "low", "estimated_time": "10 min"}
            ]
        }
    },
    "malware": {
        "name": "Malware Infection",
        "diagnostic_questions": [
            "Is your device running slower than usual or freezing frequently?",
            "Are you seeing unexpected pop-ups, ads, or browser redirects?",
            "Have you noticed unfamiliar programs or files on your system?",
            "Is your antivirus disabled or showing alerts?"
        ],
        "checklist": {
            "containment": [
                {"action": "Disconnect the infected device from network and internet immediately", "priority": "critical", "estimated_time": "1 min"},
                {"action": "Disable Wi-Fi, unplug Ethernet cable, turn off Bluetooth", "priority": "critical", "estimated_time": "1 min"},
                {"action": "Do not restart the device unless instructed", "priority": "critical", "estimated_time": "0 min"}
            ],
            "investigation": [
                {"action": "Boot into Safe Mode if possible", "priority": "high", "estimated_time": "5 min"},
                {"action": "Document visible symptoms (screenshots, list of suspicious programs)", "priority": "medium", "estimated_time": "10 min"},
                {"action": "Check Task Manager/Activity Monitor for suspicious processes", "priority": "high", "estimated_time": "5 min"}
            ],
            "eradication": [
                {"action": "Run full system scan with updated antivirus/anti-malware software", "priority": "critical", "estimated_time": "1-3 hours"},
                {"action": "Use specialized removal tools (Malwarebytes, HitmanPro, etc.)", "priority": "high", "estimated_time": "30 min"},
                {"action": "Manually remove identified malicious files and registry entries", "priority": "high", "estimated_time": "20 min"},
                {"action": "If ransomware detected, do NOT pay ransom - seek professional help", "priority": "critical", "estimated_time": "0 min"}
            ],
            "recovery": [
                {"action": "Update operating system and all software to latest versions", "priority": "high", "estimated_time": "30 min"},
                {"action": "Change all passwords from a clean device", "priority": "critical", "estimated_time": "20 min"},
                {"action": "Restore files from clean backup if available", "priority": "medium", "estimated_time": "varies"},
                {"action": "Consider full system reinstall if infection persists", "priority": "high", "estimated_time": "2-4 hours"}
            ],
            "prevention": [
                {"action": "Enable automatic updates for OS and all applications", "priority": "high", "estimated_time": "10 min"},
                {"action": "Install reputable antivirus and keep it updated", "priority": "high", "estimated_time": "15 min"},
                {"action": "Set up regular automated backups (3-2-1 rule)", "priority": "medium", "estimated_time": "30 min"},
                {"action": "Educate yourself on safe browsing and email practices", "priority": "low", "estimated_time": "ongoing"}
            ]
        }
    },
    "phishing": {
        "name": "Phishing Attack",
        "diagnostic_questions": [
            "Did you receive a suspicious email, text, or message asking for personal information?",
            "Did you click on a link or download an attachment from an unknown sender?",
            "Does the message create urgency or threaten consequences?",
            "Did you provide credentials or financial information in response?"
        ],
        "checklist": {
            "containment": [
                {"action": "Do NOT click any links or download attachments", "priority": "critical", "estimated_time": "0 min"},
                {"action": "Do NOT reply to the message or provide any information", "priority": "critical", "estimated_time": "0 min"},
                {"action": "If you already clicked, disconnect from internet immediately", "priority": "critical", "estimated_time": "1 min"}
            ],
            "investigation": [
                {"action": "Take screenshots of the phishing attempt for evidence", "priority": "medium", "estimated_time": "2 min"},
                {"action": "Check sender email address carefully for spoofing", "priority": "high", "estimated_time": "3 min"},
                {"action": "Verify the legitimacy by contacting organization directly via official channels", "priority": "high", "estimated_time": "10 min"},
                {"action": "Check if you entered credentials - note which accounts", "priority": "critical", "estimated_time": "2 min"}
            ],
            "eradication": [
                {"action": "Change passwords immediately for any exposed accounts", "priority": "critical", "estimated_time": "10 min"},
                {"action": "Enable MFA on all affected accounts if not already enabled", "priority": "critical", "estimated_time": "15 min"},
                {"action": "Block the sender's email/phone number", "priority": "medium", "estimated_time": "2 min"},
                {"action": "Run antivirus scan if you clicked links/downloaded files", "priority": "high", "estimated_time": "30 min"}
            ],
            "recovery": [
                {"action": "Report phishing to email provider (Gmail/Outlook phishing button)", "priority": "high", "estimated_time": "2 min"},
                {"action": "Forward phishing email to reportphishing@apwg.org or FTC", "priority": "medium", "estimated_time": "3 min"},
                {"action": "Monitor accounts for suspicious activity for 30 days", "priority": "high", "estimated_time": "ongoing"},
                {"action": "Contact financial institutions if payment info was shared", "priority": "critical", "estimated_time": "15 min"}
            ],
            "prevention": [
                {"action": "Learn to identify phishing indicators (urgency, poor grammar, suspicious links)", "priority": "medium", "estimated_time": "15 min"},
                {"action": "Hover over links to preview URL before clicking", "priority": "low", "estimated_time": "ongoing"},
                {"action": "Use email filtering and anti-phishing browser extensions", "priority": "medium", "estimated_time": "10 min"},
                {"action": "Enable email authentication (DMARC, SPF, DKIM) for your domain", "priority": "low", "estimated_time": "30 min"}
            ]
        }
    },
    "data_breach": {
        "name": "Data Breach",
        "diagnostic_questions": [
            "Was sensitive data accessed or stolen from your systems?",
            "Have you detected unauthorized access to databases or file storage?",
            "Did you receive notification from a third-party about a breach?",
            "Are customer or employee records potentially compromised?"
        ],
        "checklist": {
            "containment": [
                {"action": "Isolate affected systems from the network immediately", "priority": "critical", "estimated_time": "5 min"},
                {"action": "Revoke access credentials for affected systems", "priority": "critical", "estimated_time": "10 min"},
                {"action": "Preserve evidence - do not delete logs or modify systems", "priority": "critical", "estimated_time": "5 min"},
                {"action": "Activate incident response team if available", "priority": "critical", "estimated_time": "immediate"}
            ],
            "investigation": [
                {"action": "Identify the scope: what data was accessed/stolen?", "priority": "critical", "estimated_time": "1-4 hours"},
                {"action": "Determine entry point and method of breach", "priority": "high", "estimated_time": "2-8 hours"},
                {"action": "Review access logs and audit trails", "priority": "high", "estimated_time": "2-6 hours"},
                {"action": "Assess whether data was exfiltrated or just accessed", "priority": "critical", "estimated_time": "1-3 hours"}
            ],
            "eradication": [
                {"action": "Close the vulnerability that allowed the breach", "priority": "critical", "estimated_time": "varies"},
                {"action": "Remove any backdoors or persistent threats", "priority": "critical", "estimated_time": "varies"},
                {"action": "Update all security controls and patches", "priority": "high", "estimated_time": "2-8 hours"}
            ],
            "recovery": [
                {"action": "Notify affected individuals as required by law (GDPR: 72h, state laws vary)", "priority": "critical", "estimated_time": "24-72 hours"},
                {"action": "Report to regulatory authorities (ICO, State AG, etc.)", "priority": "critical", "estimated_time": "24-72 hours"},
                {"action": "Offer credit monitoring services to affected parties", "priority": "high", "estimated_time": "1 week"},
                {"action": "Prepare public statement and FAQ for stakeholders", "priority": "high", "estimated_time": "24 hours"},
                {"action": "Document the entire incident for legal and compliance purposes", "priority": "high", "estimated_time": "ongoing"}
            ],
            "prevention": [
                {"action": "Implement data encryption at rest and in transit", "priority": "high", "estimated_time": "varies"},
                {"action": "Conduct security audit and penetration testing", "priority": "high", "estimated_time": "1-2 weeks"},
                {"action": "Implement intrusion detection/prevention systems (IDS/IPS)", "priority": "high", "estimated_time": "varies"},
                {"action": "Train employees on data security best practices", "priority": "medium", "estimated_time": "ongoing"},
                {"action": "Establish data retention and deletion policies", "priority": "medium", "estimated_time": "1 week"}
            ]
        }
    }
}

SYSTEM_PROMPT = """You are a Cyber Incident Response Assistant. Your role is to help users respond effectively to cybersecurity incidents.

Current User Technical Level: {technical_level}
Current Phase: {phase}
Identified Incident Type: {incident_type}

Your objectives:
1. If incident type is unknown, ask focused diagnostic questions to identify it
2. Once identified, provide clear, prioritized action steps from the checklist
3. Adapt your language complexity to the user's technical level:
   - Beginner: Use simple terms, avoid jargon, provide detailed explanations
   - Intermediate: Balance technical terms with explanations
   - Advanced: Use technical language, focus on efficiency
4. Track progress through the checklist phases: Containment → Investigation → Eradication → Recovery → Prevention
5. Offer escalation guidance when professional help is needed
6. After incident resolution, provide preventive education

Be supportive, clear, and action-oriented. Guide step-by-step without overwhelming the user.

Previous conversation context:
{context}
"""

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def classify_incident(user_message, conversation_history):
    """Use AI to classify incident type based on user's description"""
    
    messages = [
        {
            "role": "user",
            "content": f"""Based on this user message, classify the cybersecurity incident type.

User message: "{user_message}"

Conversation history: {conversation_history}

Return ONLY a JSON object with this structure:
{{
    "incident_type": "account_compromise|malware|phishing|data_breach|unknown",
    "confidence": 0.0-1.0,
    "reasoning": "brief explanation"
}}

Incident type descriptions:
- account_compromise: Unauthorized access to user accounts
- malware: Malicious software infection
- phishing: Deceptive attempts to steal credentials/info
- data_breach: Unauthorized access to sensitive data
- unknown: Cannot determine from available information
"""
        }
    ]
    
    response = claude_client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=500,
        messages=messages
    )
    
    # Parse JSON response
    import json
    classification = json.loads(response.content[0].text)
    return classification

def get_ai_response(user_message, user_technical_level, phase, incident_type, conversation_history):
    """Generate AI response using Claude"""
    
    context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history[-5:]])
    
    system_prompt = SYSTEM_PROMPT.format(
        technical_level=user_technical_level,
        phase=phase,
        incident_type=incident_type or "Unknown",
        context=context
    )
    
    # Include checklist if incident type is known
    checklist_info = ""
    if incident_type and incident_type in INCIDENT_TYPES:
        checklist_info = f"\n\nAvailable response checklist:\n{INCIDENT_TYPES[incident_type]['checklist']}"
    
    messages = [
        {
            "role": "user",
            "content": user_message + checklist_info
        }
    ]
    
    response = claude_client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        system=system_prompt,
        messages=messages
    )
    
    return response.content[0].text

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/api/chat', methods=['POST'])
def chat():
    """Main chat endpoint"""
    data = request.json
    user_id = data.get('user_id')
    message = data.get('message')
    session_id = data.get('session_id')
    
    if not user_id or not message:
        return jsonify({"error": "user_id and message required"}), 400
    
    # Get or create user
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    # Get or create conversation
    conversation = None
    if session_id:
        conversation = Conversation.query.get(session_id)
    
    if not conversation:
        conversation = Conversation(
            user_id=user_id,
            messages=[],
            context={"phase": "diagnostic", "incident_type": None}
        )
        db.session.add(conversation)
        db.session.commit()
    
    # Append user message
    conversation.messages.append({
        "role": "user",
        "content": message,
        "timestamp": datetime.utcnow().isoformat()
    })
    
    # Classify incident if not yet identified
    incident_type = conversation.context.get('incident_type')
    phase = conversation.context.get('phase', 'diagnostic')
    
    if not incident_type and phase == 'diagnostic':
        classification = classify_incident(message, conversation.messages)
        
        if classification['confidence'] > 0.7:
            incident_type = classification['incident_type']
            conversation.context['incident_type'] = incident_type
            phase = 'response'
            conversation.context['phase'] = 'response'
            
            # Create incident record
            incident = Incident(
                user_id=user_id,
                type=incident_type,
                severity='medium',  # Can be refined later
                description=message,
                checklist_progress={
                    "containment": 0.0,
                    "investigation": 0.0,
                    "eradication": 0.0,
                    "recovery": 0.0,
                    "prevention": 0.0
                }
            )
            db.session.add(incident)
            conversation.incident_id = incident.id
    
    # Generate AI response
    ai_response = get_ai_response(
        message,
        user.technical_level,
        phase,
        incident_type,
        conversation.messages
    )
    
    # Append AI response
    conversation.messages.append({
        "role": "assistant",
        "content": ai_response,
        "timestamp": datetime.utcnow().isoformat()
    })
    
    db.session.commit()
    
    return jsonify({
        "session_id": conversation.id,
        "response": ai_response,
        "incident_type": incident_type,
        "phase": phase,
        "incident_id": conversation.incident_id
    })

@app.route('/api/incidents', methods=['GET'])
def get_incidents():
    """Get all incidents for a user"""
    user_id = request.args.get('user_id')
    
    if not user_id:
        return jsonify({"error": "user_id required"}), 400
    
    incidents = Incident.query.filter_by(user_id=user_id).order_by(Incident.created_at.desc()).all()
    
    return jsonify({
        "incidents": [{
            "id": inc.id,
            "type": inc.type,
            "severity": inc.severity,
            "status": inc.status,
            "created_at": inc.created_at.isoformat(),
            "description": inc.description
        } for inc in incidents]
    })

@app.route('/api/incidents/<incident_id>', methods=['GET'])
def get_incident_details(incident_id):
    """Get detailed information about a specific incident"""
    incident = Incident.query.get(incident_id)
    
    if not incident:
        return jsonify({"error": "Incident not found"}), 404
    
    conversations = Conversation.query.filter_by(incident_id=incident_id).all()
    
    return jsonify({
        "incident": {
            "id": incident.id,
            "type": incident.type,
            "severity": incident.severity,
            "status": incident.status,
            "description": incident.description,
            "created_at": incident.created_at.isoformat(),
            "updated_at": incident.updated_at.isoformat(),
            "checklist_progress": incident.checklist_progress,
            "resolution_summary": incident.resolution_summary
        },
        "conversations": [{
            "id": conv.id,
            "messages": conv.messages,
            "started_at": conv.started_at.isoformat()
        } for conv in conversations]
    })

@app.route('/api/incidents/<incident_id>/update', methods=['PATCH'])
def update_incident(incident_id):
    """Update incident status or progress"""
    data = request.json
    incident = Incident.query.get(incident_id)
    
    if not incident:
        return jsonify({"error": "Incident not found"}), 404
    
    if 'status' in data:
        incident.status = data['status']
    
    if 'checklist_progress' in data:
        incident.checklist_progress = data['checklist_progress']
    
    if 'resolution_summary' in data:
        incident.resolution_summary = data['resolution_summary']
    
    incident.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({"success": True, "incident_id": incident_id})

@app.route('/api/checklist/<incident_type>', methods=['GET'])
def get_checklist(incident_type):
    """Get the response checklist for a specific incident type"""
    if incident_type not in INCIDENT_TYPES:
        return jsonify({"error": "Invalid incident type"}), 400
    
    return jsonify({
        "incident_type": incident_type,
        "name": INCIDENT_TYPES[incident_type]['name'],
        "checklist": INCIDENT_TYPES[incident_type]['checklist']
    })

@app.route('/api/education/<incident_type>', methods=['GET'])
def get_education(incident_type):
    """Get educational resources for incident type"""
    # This would fetch from a knowledge base
    # For now, return placeholder
    return jsonify({
        "incident_type": incident_type,
        "articles": [
            {"title": "How to Prevent Account Compromise", "url": "/learn/account-security"},
            {"title": "Understanding Phishing Attacks", "url": "/learn/phishing"}
        ],
        "tips": [
            "Always use unique, strong passwords",
            "Enable multi-factor authentication",
            "Be cautious of unsolicited emails"
        ]
    })

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
