import React, { useState, useEffect } from 'react';
import { apiService, HealthResponse } from '../services/api';

const HealthComponent: React.FC = () => {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const checkHealth = async () => {
    try {
      setLoading(true);
      setError('');
      const healthData = await apiService.getHealth();
      setHealth(healthData);
    } catch (err: any) {
      setError(`Health check failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    checkHealth();
    
    // Set up periodic health checks
    const interval = setInterval(checkHealth, 30000); // Every 30 seconds
    
    return () => clearInterval(interval);
  }, []);

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'healthy':
      case 'operational':
        return 'green';
      case 'degraded':
        return 'orange';
      case 'down':
      case 'error':
        return 'red';
      default:
        return 'gray';
    }
  };

  return (
    <div className="component-section">
      <h3>🏥 System Health</h3>
      
      <button onClick={checkHealth} disabled={loading}>
        {loading ? 'Checking...' : 'Check Health'}
      </button>

      {health && (
        <div className="health-status">
          <div className="system-status">
            <h4>System Status: 
              <span style={{ color: getStatusColor(health.status) }}>
                {health.status.toUpperCase()}
              </span>
            </h4>
            <p>Last Updated: {new Date(health.timestamp).toLocaleString()}</p>
          </div>

          <div className="services-status">
            <h4>Services Status:</h4>
            {Object.entries(health.services).map(([service, status]) => (
              <div key={service} className="service-item">
                <span className="service-name">{service.toUpperCase()}:</span>
                <span 
                  className="service-status"
                  style={{ color: getStatusColor(status) }}
                >
                  {status.toUpperCase()}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {error && <div className="error-message">{error}</div>}
    </div>
  );
};

export default HealthComponent;
