import React, { useState, useEffect } from 'react';
import { apiService, BrowserSessionResponse } from '../services/api';

const BrowserComponent: React.FC = () => {
  const [sessions, setSessions] = useState<any>(null);
  const [currentSession, setCurrentSession] = useState<BrowserSessionResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const createSession = async () => {
    try {
      setLoading(true);
      setError('');
      const session = await apiService.createBrowserSession();
      setCurrentSession(session);
      loadSessions(); // Refresh sessions list
    } catch (err: any) {
      setError(`Failed to create session: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const loadSessions = async () => {
    try {
      const sessionsData = await apiService.getBrowserSessions();
      setSessions(sessionsData);
    } catch (err: any) {
      setError(`Failed to load sessions: ${err.message}`);
    }
  };

  useEffect(() => {
    loadSessions();
  }, []);

  return (
    <div className="component-section">
      <h3>🌐 Browser Component</h3>
      
      <div className="button-group">
        <button onClick={createSession} disabled={loading}>
          {loading ? 'Creating...' : 'Create Browser Session'}
        </button>
        <button onClick={loadSessions}>Refresh Sessions</button>
      </div>

      {currentSession && (
        <div className="success-message">
          <h4>New Session Created:</h4>
          <p>Session ID: {currentSession.session_id}</p>
          <p>{currentSession.message}</p>
        </div>
      )}

      {sessions && (
        <div className="sessions-list">
          <h4>Active Sessions ({Object.keys(sessions.sessions).length}):</h4>
          {Object.entries(sessions.sessions).map(([sessionId, sessionData]: [string, any]) => (
            <div key={sessionId} className="session-item">
              <strong>{sessionId}</strong>
              <br />
              Created: {sessionData.created_at}
              <br />
              Status: {sessionData.status}
            </div>
          ))}
        </div>
      )}

      {error && <div className="error-message">{error}</div>}
    </div>
  );
};

export default BrowserComponent;
