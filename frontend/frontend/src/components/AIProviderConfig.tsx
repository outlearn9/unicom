import React, { useState, useEffect } from 'react';

interface AIProvider {
  id: string;
  name: string;
  configured: boolean;
  priority: number | null;
  models: string[];
  description: string;
}

interface ProviderConfigData {
  providers: AIProvider[];
  current_fallback_order: string[];
  configuration_options: {
    can_reorder: boolean;
    local_models_disabled: boolean;
    max_providers: number;
  };
}

const AIProviderConfig: React.FC = () => {
  const [providers, setProviders] = useState<AIProvider[]>([]);
  const [currentOrder, setCurrentOrder] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  // Available priority levels
  const priorityLevels = [
    { value: 'primary', label: 'Primary', description: 'First choice provider' },
    { value: 'fallback1', label: 'Fallback 1', description: 'Second choice if primary fails' },
    { value: 'fallback2', label: 'Fallback 2', description: 'Third choice provider' },
    { value: 'fallback3', label: 'Fallback 3', description: 'Fourth choice provider' },
    { value: 'ultimate', label: 'Ultimate', description: 'Final fallback before mock' },
    { value: 'never', label: 'Never', description: 'Disabled (not used)' }
  ];

  useEffect(() => {
    fetchProviders();
  }, []);

  const fetchProviders = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://localhost:8000/api/v1/ai/providers');
      const data: ProviderConfigData = await response.json();
      
      setProviders(data.providers || []);
      setCurrentOrder(data.current_fallback_order || []);
    } catch (err) {
      setError('Failed to fetch AI providers');
      console.error('Error fetching providers:', err);
    } finally {
      setLoading(false);
    }
  };

  const updateProviderPriority = (providerId: string, newPriority: string) => {
    // Create a new order array based on priority selections
    const newOrder = [...currentOrder];
    
    // Remove provider from current position
    const currentIndex = newOrder.indexOf(providerId);
    if (currentIndex > -1) {
      newOrder.splice(currentIndex, 1);
    }
    
    // Add provider to new position based on priority
    if (newPriority !== 'never') {
      const priorityIndex = priorityLevels.findIndex(p => p.value === newPriority);
      if (priorityIndex < 5) { // Not 'never'
        newOrder.splice(priorityIndex, 0, providerId);
      }
    }
    
    // Ensure we don't exceed max providers
    const maxProviders = 5;
    if (newOrder.length > maxProviders) {
      newOrder.splice(maxProviders);
    }
    
    setCurrentOrder(newOrder);
  };

  const saveConfiguration = async () => {
    try {
      setLoading(true);
      setError(null);
      setSuccessMessage(null);

      const response = await fetch('http://localhost:8000/api/v1/ai/configure-fallback', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          fallback_order: currentOrder
        })
      });

      if (!response.ok) {
        throw new Error('Failed to save configuration');
      }

      const data = await response.json();
      setSuccessMessage('AI provider configuration saved successfully!');
      
      // Refresh providers to get updated data
      await fetchProviders();
      
    } catch (err) {
      setError('Failed to save configuration');
      console.error('Error saving configuration:', err);
    } finally {
      setLoading(false);
    }
  };

  const resetToDefaults = () => {
    const defaultOrder = ['openai', 'anthropic', 'groq', 'runpod', 'huggingface'];
    setCurrentOrder(defaultOrder);
    setSuccessMessage(null);
    setError(null);
  };

  const getProviderPriority = (providerId: string): string => {
    const index = currentOrder.indexOf(providerId);
    if (index === -1) return 'never';
    if (index < priorityLevels.length - 1) {
      return priorityLevels[index].value;
    }
    return 'never';
  };

  const getProvidersByPriority = () => {
    return providers.sort((a, b) => {
      const priorityA = currentOrder.indexOf(a.id);
      const priorityB = currentOrder.indexOf(b.id);
      
      // If not in order, put at end
      if (priorityA === -1) return 1;
      if (priorityB === -1) return -1;
      
      return priorityA - priorityB;
    });
  };

  return (
    <div className="ai-provider-config">
      <h2>⚙️ AI Provider Configuration</h2>
      
      {/* Configuration Overview */}
      <div className="config-overview">
        <h3>🔒 Safety Configuration</h3>
        <div className="safety-info">
          <span className="safety-badge safe">✅ Local Models Disabled</span>
          <span className="safety-badge">☁️ Cloud-Only Mode</span>
          <span className="safety-badge">🔄 Automatic Fallback</span>
        </div>
      </div>

      {/* Current Fallback Order */}
      <div className="current-order-section">
        <h3>📋 Current Fallback Order</h3>
        <div className="fallback-chain">
          {currentOrder.map((providerId, index) => {
            const provider = providers.find(p => p.id === providerId);
            if (!provider) return null;
            
            return (
              <div key={providerId} className="fallback-item">
                <span className="priority-number">{index + 1}</span>
                <div className="provider-info">
                  <strong>{provider.name}</strong>
                  <span className="provider-status">
                    {provider.configured ? '✅ Configured' : '⚠️ API Key Needed'}
                  </span>
                </div>
              </div>
            );
          })}
          <div className="fallback-item ultimate">
            <span className="priority-number">∞</span>
            <div className="provider-info">
              <strong>Mock Response</strong>
              <span className="provider-status">✅ Always Available</span>
            </div>
          </div>
        </div>
      </div>

      {/* Provider Configuration */}
      <div className="providers-config-section">
        <h3>🌐 Configure AI Providers</h3>
        
        {loading && <p>Loading providers...</p>}
        
        {error && (
          <div className="error-message">
            <h4>❌ Error</h4>
            <p>{error}</p>
          </div>
        )}

        {successMessage && (
          <div className="success-message">
            <h4>✅ Success</h4>
            <p>{successMessage}</p>
          </div>
        )}

        <div className="providers-grid">
          {getProvidersByPriority().map((provider) => (
            <div key={provider.id} className={`provider-config-card ${provider.configured ? 'configured' : 'unconfigured'}`}>
              <div className="provider-header">
                <h4>{provider.name}</h4>
                <span className={`config-status ${provider.configured ? 'configured' : 'unconfigured'}`}>
                  {provider.configured ? '✅ Ready' : '⚠️ Setup Needed'}
                </span>
              </div>
              
              <p className="provider-description">{provider.description}</p>
              
              <div className="provider-models">
                <strong>Available Models:</strong>
                <div className="model-tags">
                  {provider.models.slice(0, 3).map(model => (
                    <span key={model} className="model-tag">{model}</span>
                  ))}
                  {provider.models.length > 3 && (
                    <span className="model-tag more">+{provider.models.length - 3} more</span>
                  )}
                </div>
              </div>

              <div className="priority-selection">
                <label htmlFor={`priority-${provider.id}`}>Priority Level:</label>
                <select
                  id={`priority-${provider.id}`}
                  value={getProviderPriority(provider.id)}
                  onChange={(e) => updateProviderPriority(provider.id, e.target.value)}
                  className="priority-select"
                >
                  {priorityLevels.map(level => (
                    <option key={level.value} value={level.value}>
                      {level.label} - {level.description}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Configuration Actions */}
      <div className="config-actions">
        <button
          onClick={saveConfiguration}
          disabled={loading}
          className={`btn primary ${loading ? 'loading' : ''}`}
        >
          {loading ? 'Saving...' : '💾 Save Configuration'}
        </button>
        
        <button
          onClick={resetToDefaults}
          className="btn secondary"
        >
          🔄 Reset to Defaults
        </button>
        
        <button
          onClick={fetchProviders}
          className="btn secondary"
        >
          ↻ Refresh Status
        </button>
      </div>

      {/* Environment Variables Info */}
      <div className="env-vars-section">
        <h3>🔑 Required Environment Variables</h3>
        <div className="env-vars-list">
          <div className="env-var">
            <code>OPENAI_API_KEY</code>
            <span>Your OpenAI API key</span>
          </div>
          <div className="env-var">
            <code>ANTHROPIC_API_KEY</code>
            <span>Your Anthropic API key</span>
          </div>
          <div className="env-var">
            <code>GROQ_API_KEY</code>
            <span>Your Groq API key</span>
          </div>
          <div className="env-var">
            <code>RUNPOD_API_KEY</code>
            <span>Your RunPod API key</span>
          </div>
          <div className="env-var">
            <code>HUGGINGFACE_API_TOKEN</code>
            <span>Your Hugging Face token</span>
          </div>
        </div>
        <p className="env-note">
          💡 <strong>Note:</strong> Providers without API keys will be automatically skipped during fallback.
        </p>
      </div>
    </div>
  );
};

export default AIProviderConfig;
