import React, { useState } from 'react';
import { apiService, AssistantResponse } from '../services/api';

interface ChatMessage {
  id: string;
  message: string;
  sender: 'user' | 'assistant';
  timestamp: string;
}

const AssistantComponent: React.FC = () => {
  const [message, setMessage] = useState('');
  const [chatHistory, setChatHistory] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const sendMessage = async () => {
    if (!message.trim()) return;

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      message: message.trim(),
      sender: 'user',
      timestamp: new Date().toISOString()
    };

    setChatHistory(prev => [...prev, userMessage]);
    
    try {
      setLoading(true);
      setError('');
      const response: AssistantResponse = await apiService.chatWithAssistant(message);
      
      const assistantMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        message: response.response,
        sender: 'assistant',
        timestamp: response.timestamp
      };

      setChatHistory(prev => [...prev, assistantMessage]);
      setMessage(''); // Clear input
    } catch (err: any) {
      setError(`Failed to get assistant response: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const clearChat = () => {
    setChatHistory([]);
    setError('');
  };

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString();
  };

  return (
    <div className="component-section">
      <h3>🤖 Assistant Component</h3>
      
      <div className="chat-container">
        <div className="chat-history">
          {chatHistory.length === 0 ? (
            <div className="empty-chat">Start a conversation with the assistant...</div>
          ) : (
            chatHistory.map((msg) => (
              <div key={msg.id} className={`chat-message ${msg.sender}`}>
                <div className="message-content">
                  <strong>{msg.sender === 'user' ? 'You' : 'Assistant'}:</strong>
                  <p>{msg.message}</p>
                  <small>{formatTimestamp(msg.timestamp)}</small>
                </div>
              </div>
            ))
          )}
          {loading && (
            <div className="chat-message assistant">
              <div className="message-content">
                <strong>Assistant:</strong>
                <p>Typing...</p>
              </div>
            </div>
          )}
        </div>

        <div className="chat-input">
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Type your message..."
            className="input-field"
            onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
            disabled={loading}
          />
          <button onClick={sendMessage} disabled={loading || !message.trim()}>
            Send
          </button>
          <button onClick={clearChat}>Clear</button>
        </div>
      </div>

      {error && <div className="error-message">{error}</div>}
    </div>
  );
};

export default AssistantComponent;
