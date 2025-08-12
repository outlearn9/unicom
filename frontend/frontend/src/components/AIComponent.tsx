import React, { useState, useEffect } from 'react';
import { generateAIResponse, getAIModels, getAISafetyStatus, getAIProviderStatus } from '../services/api';

interface AIModel {
  id: string;
  name: string;
  provider: string;
  local: boolean;
}

interface AIResponse {
  response: string;
  model_used: string;
  timestamp: string;
}

interface SafetyStatus {
  ai_safety: string;
  local_models: string;
  deployment_mode: string;
  system_protection: string;
  warning: string;
}

const AIComponent: React.FC = () => {
  const [prompt, setPrompt] = useState('');
  const [selectedModel, setSelectedModel] = useState('gpt-3.5-turbo');
  const [response, setResponse] = useState<AIResponse | null>(null);
  const [models, setModels] = useState<AIModel[]>([]);
  const [safetyStatus, setSafetyStatus] = useState<SafetyStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchModels();
    fetchSafetyStatus();
  }, []);

  const fetchModels = async () => {
    try {
      const data = await getAIModels();
      setModels(data.models || []);
    } catch (err) {
      setError('Failed to fetch AI models');
      console.error('Error fetching models:', err);
    }
  };

  const fetchSafetyStatus = async () => {
    try {
      const data = await getAISafetyStatus();
      setSafetyStatus(data);
    } catch (err) {
      console.error('Error fetching safety status:', err);
    }
  };

  const handleGenerate = async () => {
    if (!prompt.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const data = await generateAIResponse({ 
        prompt: prompt.trim(),
        model: selectedModel 
      });
      setResponse(data);
    } catch (err) {
      setError('Failed to generate AI response');
      console.error('Error generating response:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="ai-component">
      <h2>🤖 AI Integration (Cloud-First)</h2>
      
      {/* Safety Status Banner */}
      {safetyStatus && (
        <div className={`safety-banner ${safetyStatus.ai_safety === 'ACTIVE' ? 'safe' : 'warning'}`}>
          <h3>🔒 AI Safety Status</h3>
          <div className="safety-info">
            <span><strong>Safety:</strong> {safetyStatus.ai_safety}</span>
            <span><strong>Local Models:</strong> {safetyStatus.local_models}</span>
            <span><strong>Mode:</strong> {safetyStatus.deployment_mode}</span>
          </div>
          <p><strong>Protection:</strong> {safetyStatus.system_protection}</p>
          {safetyStatus.warning && (
            <p className="warning-text">⚠️ {safetyStatus.warning}</p>
          )}
        </div>
      )}

      {/* Model Selection */}
      <div className="form-group">
        <label htmlFor="model-select">Select AI Model (Cloud Only):</label>
        <select
          id="model-select"
          value={selectedModel}
          onChange={(e) => setSelectedModel(e.target.value)}
        >
          {models.map((model) => (
            <option key={model.id} value={model.id}>
              {model.name} - {model.provider} {!model.local ? '☁️' : '💻'}
            </option>
          ))}
        </select>
      </div>

      {/* Prompt Input */}
      <div className="form-group">
        <label htmlFor="prompt">Enter your prompt:</label>
        <textarea
          id="prompt"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          placeholder="What would you like the AI to help you with?"
          rows={4}
        />
      </div>

      {/* Generate Button */}
      <button
        onClick={handleGenerate}
        disabled={loading || !prompt.trim()}
        className={`btn ${loading ? 'loading' : 'primary'}`}
      >
        {loading ? 'Generating...' : '🚀 Generate AI Response'}
      </button>

      {/* Error Display */}
      {error && (
        <div className="error-message">
          <h4>❌ Error</h4>
          <p>{error}</p>
        </div>
      )}

      {/* Response Display */}
      {response && (
        <div className="response-section">
          <h3>✨ AI Response</h3>
          <div className="response-meta">
            <span><strong>Model:</strong> {response.model_used}</span>
            <span><strong>Generated:</strong> {new Date(response.timestamp).toLocaleString()}</span>
          </div>
          <div className="response-content">
            {response.response}
          </div>
        </div>
      )}

      {/* Available Models List */}
      <div className="models-section">
        <h3>🌐 Available Cloud Models</h3>
        <div className="models-grid">
          {models.map((model) => (
            <div key={model.id} className="model-card">
              <h4>{model.name}</h4>
              <p><strong>Provider:</strong> {model.provider}</p>
              <p><strong>Type:</strong> {model.local ? 'Local 💻' : 'Cloud ☁️'}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default AIComponent;
