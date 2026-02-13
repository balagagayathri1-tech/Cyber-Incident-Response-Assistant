// Cyber Incident Response Chatbot - React Frontend Component
// File: src/components/IncidentChatbot.jsx

import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import './IncidentChatbot.css';

const API_URL = 'http://localhost:5000/api';

const IncidentChatbot = ({ userId, technicalLevel = 'beginner' }) => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [incidentType, setIncidentType] = useState(null);
  const [incidentId, setIncidentId] = useState(null);
  const [phase, setPhase] = useState('diagnostic');
  const [isLoading, setIsLoading] = useState(false);
  const [showChecklist, setShowChecklist] = useState(false);
  const [checklist, setChecklist] = useState(null);
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Load checklist when incident type is identified
  useEffect(() => {
    if (incidentType && incidentType !== 'unknown') {
      fetchChecklist(incidentType);
    }
  }, [incidentType]);

  const fetchChecklist = async (type) => {
    try {
      const response = await axios.get(`${API_URL}/checklist/${type}`);
      setChecklist(response.data);
    } catch (error) {
      console.error('Error fetching checklist:', error);
    }
  };

  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage = {
      role: 'user',
      content: inputMessage,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await axios.post(`${API_URL}/chat`, {
        user_id: userId,
        message: inputMessage,
        session_id: sessionId
      });

      const assistantMessage = {
        role: 'assistant',
        content: response.data.response,
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, assistantMessage]);
      setSessionId(response.data.session_id);
      setIncidentType(response.data.incident_type);
      setIncidentId(response.data.incident_id);
      setPhase(response.data.phase);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const getPhaseColor = (phaseName) => {
    const colors = {
      containment: '#dc2626',
      investigation: '#ea580c',
      eradication: '#d97706',
      recovery: '#059669',
      prevention: '#0284c7'
    };
    return colors[phaseName] || '#6b7280';
  };

  const renderChecklist = () => {
    if (!checklist) return null;

    return (
      <div className="checklist-panel">
        <div className="checklist-header">
          <h3>{checklist.name} Response Checklist</h3>
          <button onClick={() => setShowChecklist(!showChecklist)}>
            {showChecklist ? '▼' : '▶'}
          </button>
        </div>

        {showChecklist && (
          <div className="checklist-content">
            {Object.entries(checklist.checklist).map(([phase, items]) => (
              <div key={phase} className="checklist-phase">
                <h4 style={{ color: getPhaseColor(phase) }}>
                  {phase.charAt(0).toUpperCase() + phase.slice(1)}
                </h4>
                <ul>
                  {items.map((item, idx) => (
                    <li key={idx} className={`priority-${item.priority}`}>
                      <input type="checkbox" id={`${phase}-${idx}`} />
                      <label htmlFor={`${phase}-${idx}`}>
                        <span className="action">{item.action}</span>
                        <span className="metadata">
                          <span className="priority">{item.priority}</span>
                          <span className="time">~{item.estimated_time}</span>
                        </span>
                      </label>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  };

  const startNewIncident = () => {
    setMessages([]);
    setSessionId(null);
    setIncidentType(null);
    setIncidentId(null);
    setPhase('diagnostic');
    setChecklist(null);
  };

  return (
    <div className="chatbot-container">
      <div className="chatbot-header">
        <h2>🛡️ Cyber Incident Response Assistant</h2>
        {incidentType && (
          <div className="incident-badge">
            <span className="badge-label">Incident Type:</span>
            <span className="badge-value">{incidentType.replace('_', ' ')}</span>
          </div>
        )}
        <button className="new-incident-btn" onClick={startNewIncident}>
          New Incident
        </button>
      </div>

      <div className="chatbot-main">
        <div className="messages-panel">
          <div className="messages-container">
            {messages.length === 0 && (
              <div className="welcome-message">
                <h3>Welcome! I'm here to help you respond to cybersecurity incidents.</h3>
                <p>Tell me what's happening, and I'll guide you through the response process step by step.</p>
                <div className="quick-starts">
                  <h4>Common incidents I can help with:</h4>
                  <button onClick={() => setInputMessage("I think my account was hacked")}>
                    🔐 Account Compromise
                  </button>
                  <button onClick={() => setInputMessage("My computer has a virus")}>
                    🦠 Malware Infection
                  </button>
                  <button onClick={() => setInputMessage("I received a suspicious email")}>
                    🎣 Phishing Attack
                  </button>
                  <button onClick={() => setInputMessage("Sensitive data may have been exposed")}>
                    📊 Data Breach
                  </button>
                </div>
              </div>
            )}

            {messages.map((msg, index) => (
              <div key={index} className={`message ${msg.role}`}>
                <div className="message-avatar">
                  {msg.role === 'user' ? '👤' : '🤖'}
                </div>
                <div className="message-content">
                  <div className="message-text">{msg.content}</div>
                  <div className="message-timestamp">
                    {new Date(msg.timestamp).toLocaleTimeString()}
                  </div>
                </div>
              </div>
            ))}

            {isLoading && (
              <div className="message assistant">
                <div className="message-avatar">🤖</div>
                <div className="message-content">
                  <div className="typing-indicator">
                    <span></span><span></span><span></span>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          <div className="input-container">
            <textarea
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Describe what happened..."
              rows="3"
              disabled={isLoading}
            />
            <button 
              onClick={sendMessage} 
              disabled={!inputMessage.trim() || isLoading}
              className="send-btn"
            >
              Send
            </button>
          </div>
        </div>

        {incidentType && incidentType !== 'unknown' && (
          <div className="sidebar">
            {renderChecklist()}
            
            <div className="phase-indicator">
              <h4>Current Phase</h4>
              <div className="phase-value" style={{ color: getPhaseColor(phase) }}>
                {phase.charAt(0).toUpperCase() + phase.slice(1)}
              </div>
            </div>

            <div className="incident-info">
              <h4>Incident ID</h4>
              <code>{incidentId?.substring(0, 8)}</code>
            </div>

            <div className="quick-actions">
              <h4>Quick Actions</h4>
              <button className="action-btn">📋 View Full History</button>
              <button className="action-btn">📊 Generate Report</button>
              <button className="action-btn">🆘 Escalate to Expert</button>
              <button className="action-btn">📚 Learn More</button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default IncidentChatbot;
