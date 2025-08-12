import React, { useState, useEffect } from 'react';
import { 
  apiService, 
  MCPProvider, 
  MCPConnection, 
  MCPConnectionResponse, 
  MCPExecutionResponse 
} from '../services/api';

const MCPComponent: React.FC = () => {
  const [providers, setProviders] = useState<MCPProvider[]>([]);
  const [connections, setConnections] = useState<MCPConnection[]>([]);
  const [selectedProvider, setSelectedProvider] = useState<string>('');
  const [apiKey, setApiKey] = useState('');
  const [config, setConfig] = useState('{}');
  const [connectionResponse, setConnectionResponse] = useState<MCPConnectionResponse | null>(null);
  const [executionResults, setExecutionResults] = useState<MCPExecutionResponse[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Command execution state
  const [selectedConnection, setSelectedConnection] = useState('');
  const [commandAction, setCommandAction] = useState('');
  const [commandParams, setCommandParams] = useState('{}');

  useEffect(() => {
    loadProviders();
    loadConnections();
  }, []);

  const loadProviders = async () => {
    try {
      const data = await apiService.getMCPProviders();
      setProviders(data.providers);
    } catch (err: any) {
      setError(`Failed to load providers: ${err.message}`);
    }
  };

  const loadConnections = async () => {
    try {
      const data = await apiService.getMCPConnections();
      setConnections(data.connections);
    } catch (err: any) {
      setError(`Failed to load connections: ${err.message}`);
    }
  };

  const connectProvider = async () => {
    if (!selectedProvider) {
      setError('Please select a provider');
      return;
    }

    try {
      setLoading(true);
      setError('');

      let parsedConfig = {};
      if (config.trim()) {
        try {
          parsedConfig = JSON.parse(config);
        } catch (e) {
          throw new Error('Invalid JSON in config field');
        }
      }

      const response = await apiService.connectMCPProvider({
        provider_id: selectedProvider,
        api_key: apiKey || undefined,
        config: parsedConfig
      });

      setConnectionResponse(response);
      setApiKey('');
      setConfig('{}');
      setSelectedProvider('');
      loadConnections(); // Refresh connections

    } catch (err: any) {
      setError(`Connection failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const executeCommand = async () => {
    if (!selectedConnection || !commandAction) {
      setError('Please select a connection and enter a command action');
      return;
    }

    try {
      setLoading(true);
      setError('');

      let parsedParams = {};
      if (commandParams.trim()) {
        try {
          parsedParams = JSON.parse(commandParams);
        } catch (e) {
          throw new Error('Invalid JSON in parameters field');
        }
      }

      const result = await apiService.executeMCPCommand({
        connection_id: selectedConnection,
        action: commandAction,
        parameters: parsedParams
      });

      setExecutionResults(prev => [result, ...prev]);
      setCommandAction('');
      setCommandParams('{}');

    } catch (err: any) {
      setError(`Command execution failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const disconnectProvider = async (connectionId: string) => {
    try {
      await apiService.disconnectMCPProvider(connectionId);
      loadConnections(); // Refresh connections
      setExecutionResults([]); // Clear execution results
    } catch (err: any) {
      setError(`Disconnect failed: ${err.message}`);
    }
  };

  const getProviderName = (providerId: string) => {
    const provider = providers.find(p => p.id === providerId);
    return provider ? provider.name : providerId;
  };

  return (
    <div className="component-section">
      <h3>🔗 MCP (Model Context Protocol) Component</h3>

      {/* Available Providers */}
      <div className="providers-section">
        <h4>Available MCP Providers:</h4>
        <div className="providers-grid">
          {providers.map((provider) => (
            <div key={provider.id} className="provider-card">
              <h5>{provider.name}</h5>
              <p><strong>Type:</strong> {provider.type}</p>
              <p><strong>Status:</strong> 
                <span className={`status ${provider.status}`}>{provider.status}</span>
              </p>
              <p><strong>Capabilities:</strong> {provider.capabilities.join(', ')}</p>
              <p><strong>Version:</strong> {provider.version}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Connection Form */}
      <div className="connection-form">
        <h4>Create MCP Connection:</h4>
        <div className="form-group">
          <select
            value={selectedProvider}
            onChange={(e) => setSelectedProvider(e.target.value)}
            className="input-field"
          >
            <option value="">Select Provider...</option>
            {providers.map((provider) => (
              <option key={provider.id} value={provider.id}>
                {provider.name} ({provider.type})
              </option>
            ))}
          </select>
          
          <input
            type="text"
            value={apiKey}
            onChange={(e) => setApiKey(e.target.value)}
            placeholder="API Key (optional)"
            className="input-field"
          />
          
          <textarea
            value={config}
            onChange={(e) => setConfig(e.target.value)}
            placeholder="Configuration (JSON format)"
            className="textarea-field"
            rows={3}
          />
          
          <button onClick={connectProvider} disabled={loading || !selectedProvider}>
            {loading ? 'Connecting...' : 'Connect to Provider'}
          </button>
        </div>
      </div>

      {/* Connection Response */}
      {connectionResponse && (
        <div className="success-message">
          <h4>Connection Successful!</h4>
          <p>Connection ID: {connectionResponse.connection_id}</p>
          <p>Status: {connectionResponse.status}</p>
          <p>{connectionResponse.message}</p>
        </div>
      )}

      {/* Active Connections */}
      <div className="connections-section">
        <h4>Active MCP Connections ({connections.length}):</h4>
        <button onClick={loadConnections}>Refresh Connections</button>
        
        {connections.length === 0 ? (
          <p>No active connections</p>
        ) : (
          <div className="connections-list">
            {connections.map((connection) => (
              <div key={connection.id} className="connection-item">
                <div className="connection-info">
                  <h5>{getProviderName(connection.provider_id)}</h5>
                  <p><strong>ID:</strong> {connection.id}</p>
                  <p><strong>Status:</strong> 
                    <span className={`status ${connection.status}`}>{connection.status}</span>
                  </p>
                  <p><strong>Connected:</strong> {new Date(connection.connected_at).toLocaleString()}</p>
                </div>
                <button 
                  onClick={() => disconnectProvider(connection.id)}
                  className="disconnect-btn"
                >
                  Disconnect
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Command Execution */}
      {connections.length > 0 && (
        <div className="command-section">
          <h4>Execute MCP Commands:</h4>
          <div className="form-group">
            <select
              value={selectedConnection}
              onChange={(e) => setSelectedConnection(e.target.value)}
              className="input-field"
            >
              <option value="">Select Connection...</option>
              {connections.map((connection) => (
                <option key={connection.id} value={connection.id}>
                  {getProviderName(connection.provider_id)} ({connection.id})
                </option>
              ))}
            </select>
            
            <input
              type="text"
              value={commandAction}
              onChange={(e) => setCommandAction(e.target.value)}
              placeholder="Command action (e.g., 'generate', 'analyze', 'navigate')"
              className="input-field"
            />
            
            <textarea
              value={commandParams}
              onChange={(e) => setCommandParams(e.target.value)}
              placeholder="Command parameters (JSON format)"
              className="textarea-field"
              rows={3}
            />
            
            <button onClick={executeCommand} disabled={loading || !selectedConnection || !commandAction}>
              {loading ? 'Executing...' : 'Execute Command'}
            </button>
          </div>
        </div>
      )}

      {/* Execution Results */}
      {executionResults.length > 0 && (
        <div className="execution-results">
          <h4>Command Execution Results:</h4>
          {executionResults.map((result, index) => (
            <div key={index} className={`result-item ${result.success ? 'success' : 'error'}`}>
              <h5>Execution #{result.execution_id}</h5>
              <p><strong>Action:</strong> {result.action}</p>
              <p><strong>Success:</strong> {result.success ? 'Yes' : 'No'}</p>
              <p><strong>Result:</strong> {result.result}</p>
              <small>Timestamp: {new Date(result.timestamp).toLocaleString()}</small>
            </div>
          ))}
        </div>
      )}

      {error && <div className="error-message">{error}</div>}
    </div>
  );
};

export default MCPComponent;
