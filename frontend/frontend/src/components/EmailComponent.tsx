import React, { useState, useEffect } from 'react';
import { apiService, EmailResponse } from '../services/api';

const EmailComponent: React.FC = () => {
  const [emailData, setEmailData] = useState({
    to: '',
    subject: '',
    body: ''
  });
  const [emails, setEmails] = useState<any>(null);
  const [sendResponse, setSendResponse] = useState<EmailResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const sendEmail = async () => {
    if (!emailData.to || !emailData.subject || !emailData.body) {
      setError('All fields are required');
      return;
    }

    try {
      setLoading(true);
      setError('');
      const response = await apiService.sendEmail(emailData);
      setSendResponse(response);
      setEmailData({ to: '', subject: '', body: '' }); // Clear form
      loadEmails(); // Refresh emails list
    } catch (err: any) {
      setError(`Failed to send email: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const loadEmails = async () => {
    try {
      const emailsData = await apiService.getEmails();
      setEmails(emailsData);
    } catch (err: any) {
      setError(`Failed to load emails: ${err.message}`);
    }
  };

  useEffect(() => {
    loadEmails();
  }, []);

  return (
    <div className="component-section">
      <h3>📧 Email Component</h3>
      
      <div className="email-form">
        <h4>Send Email:</h4>
        <input
          type="email"
          value={emailData.to}
          onChange={(e) => setEmailData({ ...emailData, to: e.target.value })}
          placeholder="To: recipient@example.com"
          className="input-field"
        />
        <input
          type="text"
          value={emailData.subject}
          onChange={(e) => setEmailData({ ...emailData, subject: e.target.value })}
          placeholder="Subject"
          className="input-field"
        />
        <textarea
          value={emailData.body}
          onChange={(e) => setEmailData({ ...emailData, body: e.target.value })}
          placeholder="Email body..."
          className="textarea-field"
          rows={4}
        />
        <button onClick={sendEmail} disabled={loading}>
          {loading ? 'Sending...' : 'Send Email'}
        </button>
      </div>

      {sendResponse && (
        <div className="success-message">
          <h4>Email Sent Successfully!</h4>
          <p>Email ID: {sendResponse.email_id}</p>
          <p>Status: {sendResponse.status}</p>
        </div>
      )}

      {emails && (
        <div className="emails-list">
          <h4>Email History ({emails.count}):</h4>
          <button onClick={loadEmails}>Refresh</button>
          {emails.emails.map((email: any) => (
            <div key={email.id} className="email-item">
              <strong>To:</strong> {email.to}
              <br />
              <strong>Subject:</strong> {email.subject}
              <br />
              <strong>Body:</strong> {email.body}
              <br />
              <small>Sent: {email.sent_at}</small>
            </div>
          ))}
        </div>
      )}

      {error && <div className="error-message">{error}</div>}
    </div>
  );
};

export default EmailComponent;
