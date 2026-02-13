python -m venv venv
venv\Scripts\activate
pip install flask flask-cors flask-sqlalchemy psycopg2-binary redis anthropic python-dotenvpython -m venv venv
venv\Scripts\activate
pip install flask flask-cors flask-sqlalchemy psycopg2-binary redis anthropic python-dotenv# Database Schema & API Documentation

## Database Schema

### Table: users
Primary table for storing user information and preferences.

```sql
CREATE TABLE users (
    id VARCHAR(36) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255),
    organization VARCHAR(255),
    technical_level VARCHAR(20) DEFAULT 'beginner',
    preferences JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_active TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_last_active ON users(last_active);
```

### Table: incidents
Core table for tracking security incidents.

```sql
CREATE TABLE incidents (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) REFERENCES users(id),
    type VARCHAR(50),
    severity VARCHAR(20),
    status VARCHAR(20) DEFAULT 'open',
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP,
    resolution_summary TEXT,
    checklist_progress JSONB,
    metadata JSONB,
    escalated_to VARCHAR(255),
    assigned_to VARCHAR(36) REFERENCES users(id)
);

CREATE INDEX idx_incidents_user_id ON incidents(user_id);
CREATE INDEX idx_incidents_type ON incidents(type);
CREATE INDEX idx_incidents_status ON incidents(status);
CREATE INDEX idx_incidents_created_at ON incidents(created_at);

-- Trigger to update updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_incidents_updated_at 
    BEFORE UPDATE ON incidents 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();
```

### Table: conversations
Stores chat conversations and session data.

```sql
CREATE TABLE conversations (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) REFERENCES users(id),
    incident_id VARCHAR(36) REFERENCES incidents(id),
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP,
    messages JSONB,
    context JSONB,
    metadata JSONB
);

CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_incident_id ON conversations(incident_id);
CREATE INDEX idx_conversations_started_at ON conversations(started_at);
```

### Table: incident_timeline
Detailed timeline of events for each incident.

```sql
CREATE TABLE incident_timeline (
    id SERIAL PRIMARY KEY,
    incident_id VARCHAR(36) REFERENCES incidents(id),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    event_type VARCHAR(50),
    description TEXT,
    actor VARCHAR(255),
    metadata JSONB
);

CREATE INDEX idx_timeline_incident_id ON incident_timeline(incident_id);
CREATE INDEX idx_timeline_timestamp ON incident_timeline(timestamp);
```

### Table: incident_artifacts
Store files, screenshots, and evidence related to incidents.

```sql
CREATE TABLE incident_artifacts (
    id VARCHAR(36) PRIMARY KEY,
    incident_id VARCHAR(36) REFERENCES incidents(id),
    file_name VARCHAR(255),
    file_type VARCHAR(50),
    file_size INTEGER,
    storage_path TEXT,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    uploaded_by VARCHAR(36) REFERENCES users(id),
    description TEXT,
    metadata JSONB
);

CREATE INDEX idx_artifacts_incident_id ON incident_artifacts(incident_id);
```

### Table: educational_content
Store educational resources and preventive tips.

```sql
CREATE TABLE educational_content (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255),
    content TEXT,
    content_type VARCHAR(50),
    related_incident_type VARCHAR(50),
    difficulty_level VARCHAR(20),
    tags TEXT[],
    views INTEGER DEFAULT 0,
    helpful_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_education_incident_type ON educational_content(related_incident_type);
CREATE INDEX idx_education_tags ON educational_content USING GIN(tags);
```

### Table: notifications
Track notifications sent to users.

```sql
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(36) REFERENCES users(id),
    incident_id VARCHAR(36) REFERENCES incidents(id),
    type VARCHAR(50),
    title VARCHAR(255),
    message TEXT,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    read_at TIMESTAMP,
    delivery_method VARCHAR(20),
    metadata JSONB
);

CREATE INDEX idx_notifications_user_id ON notifications(user_id);
CREATE INDEX idx_notifications_read_at ON notifications(read_at);
```

### Table: analytics_events
Track user interactions for analytics.

```sql
CREATE TABLE analytics_events (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(36) REFERENCES users(id),
    incident_id VARCHAR(36) REFERENCES incidents(id),
    event_type VARCHAR(50),
    event_data JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_analytics_user_id ON analytics_events(user_id);
CREATE INDEX idx_analytics_timestamp ON analytics_events(timestamp);
CREATE INDEX idx_analytics_event_type ON analytics_events(event_type);
```

---

## API Endpoints Documentation

### Authentication Endpoints

#### POST /api/auth/register
Register a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "name": "John Doe",
  "password": "securepassword",
  "organization": "Company Inc.",
  "technical_level": "intermediate"
}
```

**Response (201):**
```json
{
  "user_id": "uuid-here",
  "email": "user@example.com",
  "token": "jwt-token-here"
}
```

#### POST /api/auth/login
Authenticate existing user.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**Response (200):**
```json
{
  "user_id": "uuid-here",
  "token": "jwt-token-here",
  "expires_at": "2026-02-14T12:00:00Z"
}
```

---

### Chat Endpoints

#### POST /api/chat
Main chat endpoint for conversational interaction.

**Headers:**
```
Authorization: Bearer jwt-token-here
Content-Type: application/json
```

**Request Body:**
```json
{
  "user_id": "uuid-here",
  "message": "I think my account was hacked",
  "session_id": "optional-session-uuid"
}
```

**Response (200):**
```json
{
  "session_id": "session-uuid",
  "response": "I understand you're concerned about your account...",
  "incident_type": "account_compromise",
  "phase": "response",
  "incident_id": "incident-uuid",
  "suggested_actions": [
    {
      "action": "Change password immediately",
      "priority": "critical",
      "completed": false
    }
  ]
}
```

**Error Responses:**
- 400: Invalid request body
- 401: Unauthorized
- 500: Server error

#### GET /api/chat/history
Get conversation history for a user.

**Query Parameters:**
- `user_id`: User UUID (required)
- `limit`: Number of conversations (default: 10)
- `offset`: Pagination offset (default: 0)

**Response (200):**
```json
{
  "conversations": [
    {
      "session_id": "uuid",
      "started_at": "2026-02-13T10:00:00Z",
      "incident_type": "phishing",
      "message_count": 15
    }
  ],
  "total": 25,
  "has_more": true
}
```

---

### Incident Management Endpoints

#### GET /api/incidents
List all incidents for a user.

**Query Parameters:**
- `user_id`: User UUID (required)
- `status`: Filter by status (optional)
- `type`: Filter by incident type (optional)
- `from_date`: Start date (optional)
- `to_date`: End date (optional)
- `limit`: Results per page (default: 20)
- `offset`: Pagination offset (default: 0)

**Response (200):**
```json
{
  "incidents": [
    {
      "id": "uuid",
      "type": "malware",
      "severity": "high",
      "status": "in_progress",
      "created_at": "2026-02-13T09:00:00Z",
      "description": "Suspicious program detected",
      "progress": {
        "containment": 1.0,
        "investigation": 0.5,
        "eradication": 0.0
      }
    }
  ],
  "total": 50,
  "statistics": {
    "open": 5,
    "in_progress": 3,
    "resolved": 42
  }
}
```

#### GET /api/incidents/:incident_id
Get detailed information about a specific incident.

**Response (200):**
```json
{
  "incident": {
    "id": "uuid",
    "user_id": "user-uuid",
    "type": "account_compromise",
    "severity": "critical",
    "status": "in_progress",
    "description": "Unauthorized login detected",
    "created_at": "2026-02-13T08:00:00Z",
    "updated_at": "2026-02-13T10:00:00Z",
    "checklist_progress": {
      "containment": 0.8,
      "investigation": 0.3,
      "eradication": 0.0,
      "recovery": 0.0,
      "prevention": 0.0
    },
    "timeline": [
      {
        "timestamp": "2026-02-13T08:00:00Z",
        "event": "Incident created",
        "description": "User reported unauthorized access"
      }
    ]
  },
  "conversations": [
    {
      "id": "conversation-uuid",
      "started_at": "2026-02-13T08:00:00Z",
      "message_count": 12
    }
  ],
  "artifacts": [
    {
      "id": "artifact-uuid",
      "file_name": "suspicious_email.eml",
      "file_type": "email",
      "uploaded_at": "2026-02-13T08:30:00Z"
    }
  ]
}
```

#### POST /api/incidents
Create a new incident manually.

**Request Body:**
```json
{
  "user_id": "uuid",
  "type": "data_breach",
  "severity": "critical",
  "description": "Customer database may have been accessed"
}
```

**Response (201):**
```json
{
  "incident_id": "new-uuid",
  "status": "open",
  "created_at": "2026-02-13T11:00:00Z"
}
```

#### PATCH /api/incidents/:incident_id
Update incident information.

**Request Body:**
```json
{
  "status": "resolved",
  "resolution_summary": "Malware removed, system secured",
  "checklist_progress": {
    "containment": 1.0,
    "investigation": 1.0,
    "eradication": 1.0,
    "recovery": 1.0,
    "prevention": 0.8
  }
}
```

**Response (200):**
```json
{
  "success": true,
  "incident_id": "uuid",
  "updated_at": "2026-02-13T12:00:00Z"
}
```

#### DELETE /api/incidents/:incident_id
Delete an incident (soft delete).

**Response (200):**
```json
{
  "success": true,
  "deleted_at": "2026-02-13T12:00:00Z"
}
```

---

### Checklist Endpoints

#### GET /api/checklist/:incident_type
Get the standard response checklist for an incident type.

**Parameters:**
- `incident_type`: One of: account_compromise, malware, phishing, data_breach

**Response (200):**
```json
{
  "incident_type": "account_compromise",
  "name": "Account Compromise",
  "checklist": {
    "containment": [
      {
        "action": "Change password immediately",
        "priority": "critical",
        "estimated_time": "2 min",
        "technical_level": "beginner"
      }
    ],
    "investigation": [...],
    "eradication": [...],
    "recovery": [...],
    "prevention": [...]
  }
}
```

#### POST /api/checklist/:incident_id/complete
Mark a checklist item as complete.

**Request Body:**
```json
{
  "phase": "containment",
  "action_index": 0,
  "notes": "Password changed successfully"
}
```

**Response (200):**
```json
{
  "success": true,
  "progress": {
    "containment": 0.25,
    "overall": 0.05
  }
}
```

---

### Educational Content Endpoints

#### GET /api/education
Get educational resources.

**Query Parameters:**
- `incident_type`: Filter by incident type
- `difficulty_level`: beginner, intermediate, advanced
- `tags`: Comma-separated tags
- `limit`: Results per page (default: 10)

**Response (200):**
```json
{
  "content": [
    {
      "id": 1,
      "title": "Understanding Phishing Attacks",
      "content_type": "article",
      "related_incident_type": "phishing",
      "difficulty_level": "beginner",
      "preview": "Learn how to identify and avoid...",
      "views": 1250,
      "helpful_count": 89
    }
  ],
  "total": 45
}
```

#### GET /api/education/:content_id
Get specific educational content.

**Response (200):**
```json
{
  "id": 1,
  "title": "Understanding Phishing Attacks",
  "content": "Full content here...",
  "content_type": "article",
  "related_incident_type": "phishing",
  "difficulty_level": "beginner",
  "tags": ["phishing", "email security", "awareness"],
  "created_at": "2026-01-01T00:00:00Z",
  "views": 1250
}
```

#### POST /api/education/:content_id/feedback
Provide feedback on educational content.

**Request Body:**
```json
{
  "helpful": true,
  "comment": "Very informative"
}
```

**Response (200):**
```json
{
  "success": true
}
```

---

### Analytics Endpoints

#### GET /api/analytics/dashboard
Get analytics dashboard data.

**Query Parameters:**
- `user_id`: User UUID (required for personal analytics)
- `from_date`: Start date
- `to_date`: End date

**Response (200):**
```json
{
  "summary": {
    "total_incidents": 25,
    "open_incidents": 3,
    "resolved_incidents": 20,
    "average_resolution_time": "4.5 hours"
  },
  "incidents_by_type": {
    "phishing": 10,
    "malware": 8,
    "account_compromise": 5,
    "data_breach": 2
  },
  "incidents_over_time": [
    {
      "date": "2026-02-01",
      "count": 3
    }
  ],
  "severity_distribution": {
    "critical": 5,
    "high": 10,
    "medium": 8,
    "low": 2
  }
}
```

---

### Notification Endpoints

#### GET /api/notifications
Get user notifications.

**Query Parameters:**
- `user_id`: User UUID (required)
- `unread_only`: Boolean (default: false)
- `limit`: Results per page (default: 20)

**Response (200):**
```json
{
  "notifications": [
    {
      "id": 1,
      "type": "incident_escalation",
      "title": "Incident escalated",
      "message": "Your malware incident has been escalated to security team",
      "sent_at": "2026-02-13T10:00:00Z",
      "read_at": null,
      "incident_id": "incident-uuid"
    }
  ],
  "unread_count": 3
}
```

#### PATCH /api/notifications/:notification_id/read
Mark notification as read.

**Response (200):**
```json
{
  "success": true,
  "read_at": "2026-02-13T11:00:00Z"
}
```

---

### File Upload Endpoints

#### POST /api/incidents/:incident_id/artifacts
Upload evidence file.

**Headers:**
```
Content-Type: multipart/form-data
```

**Form Data:**
- `file`: File to upload
- `description`: Optional description

**Response (201):**
```json
{
  "artifact_id": "uuid",
  "file_name": "screenshot.png",
  "file_size": 1024576,
  "uploaded_at": "2026-02-13T11:00:00Z"
}
```

---

## WebSocket Endpoints

### WS /api/ws/chat
Real-time chat communication.

**Connection:**
```javascript
const socket = new WebSocket('ws://localhost:5000/api/ws/chat');
socket.send(JSON.stringify({
  user_id: "uuid",
  message: "Need help with security issue"
}));
```

**Message Format:**
```json
{
  "type": "message|typing|status",
  "content": "Message content",
  "timestamp": "2026-02-13T11:00:00Z"
}
```

---

## Rate Limits

All API endpoints are rate limited to prevent abuse:

- **Authentication endpoints**: 5 requests per minute
- **Chat endpoint**: 20 requests per minute
- **Other endpoints**: 60 requests per minute

Rate limit headers in response:
```
X-RateLimit-Limit: 20
X-RateLimit-Remaining: 15
X-RateLimit-Reset: 1644754800
```

---

## Error Codes

| Code | Description |
|------|-------------|
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Missing or invalid token |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Resource doesn't exist |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error |
| 503 | Service Unavailable - Maintenance mode |

**Error Response Format:**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid incident type",
    "details": {
      "field": "type",
      "allowed_values": ["account_compromise", "malware", "phishing", "data_breach"]
    }
  }
}
```

---

## Pagination

List endpoints support pagination:

**Request:**
```
GET /api/incidents?limit=20&offset=40
```

**Response Headers:**
```
X-Total-Count: 150
X-Page-Size: 20
X-Page-Number: 3
Link: </api/incidents?limit=20&offset=60>; rel="next"
```

---

## API Versioning

All endpoints are prefixed with version number:
```
/api/v1/chat
/api/v1/incidents
```

Current version: v1

---

## Testing

### Example cURL Requests

**Create Incident:**
```bash
curl -X POST http://localhost:5000/api/incidents \
  -H "Authorization: Bearer your-jwt-token" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-uuid",
    "type": "phishing",
    "severity": "medium",
    "description": "Received suspicious email"
  }'
```

**Send Chat Message:**
```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Authorization: Bearer your-jwt-token" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-uuid",
    "message": "I clicked a suspicious link"
  }'
```

---

## Postman Collection

Import this collection to test all endpoints:
[Download Postman Collection](./postman_collection.json)

---

**Last Updated**: February 2026
**API Version**: 1.0.0
