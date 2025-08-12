import React, { useState, useEffect } from 'react';

interface IdentityClone {
  clone_id: string;
  user_id: string;
  name: string;
  clone_types: string[];
  status: string;
  capabilities: {
    voice_cloning: boolean;
    video_generation: boolean;
    personality_matching: boolean;
    agent_behavior: boolean;
  };
  quality_metrics: {
    voice_similarity?: number;
    video_realism?: number;
    personality_accuracy?: number;
    behavioral_consistency?: number;
  };
  models_used: {
    voice?: string;
    video?: string;
    personality?: string;
    agent?: string;
  };
}

interface BrowserAutomation {
  success: boolean;
  session_id: string;
  url?: string;
  extracted_data?: Record<string, any>;
  metadata: {
    execution_time?: string;
    timestamp: string;
  };
}

const IdentityAndBrowserDashboard: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'identity' | 'browser' | 'integration'>('identity');
  const [identityClones, setIdentityClones] = useState<IdentityClone[]>([]);
  const [selectedClone, setSelectedClone] = useState<IdentityClone | null>(null);
  const [browserResult, setBrowserResult] = useState<BrowserAutomation | null>(null);
  const [loading, setLoading] = useState(false);
  const [userId] = useState('user123');

  // Identity Cloning Functions
  const createIdentityClone = async (cloneData: any) => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/identity/clone', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          name: cloneData.name,
          clone_types: cloneData.types,
          source_data: cloneData.sourceData || {}
        })
      });
      
      const result = await response.json();
      if (result.success) {
        fetchUserClones();
        return result;
      }
    } catch (error) {
      console.error('Failed to create identity clone:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchUserClones = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/identity/clones/${userId}`);
      const result = await response.json();
      if (result.success) {
        setIdentityClones(Object.values(result.clones));
      }
    } catch (error) {
      console.error('Failed to fetch clones:', error);
    }
  };

  const generateCloneResponse = async (cloneId: string, context: string, format: string[]) => {
    setLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/identity/clone/${cloneId}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          context,
          output_format: format
        })
      });
      
      const result = await response.json();
      return result;
    } catch (error) {
      console.error('Failed to generate clone response:', error);
    } finally {
      setLoading(false);
    }
  };

  // Browser Automation Functions
  const extractWebpageData = async (url: string, selectors: Record<string, string>) => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/browser/automation/webpage-extract', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          url,
          selectors,
          screenshot: true
        })
      });
      
      const result = await response.json();
      setBrowserResult(result);
      return result;
    } catch (error) {
      console.error('Failed to extract webpage data:', error);
    } finally {
      setLoading(false);
    }
  };

  const automateFormFilling = async (url: string, formData: Record<string, string>) => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/browser/automation/form-fill', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          url,
          form_data: formData,
          submit: true
        })
      });
      
      const result = await response.json();
      setBrowserResult(result);
      return result;
    } catch (error) {
      console.error('Failed to automate form filling:', error);
    } finally {
      setLoading(false);
    }
  };

  const executeMultiStepAutomation = async (steps: any[]) => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/browser/automation/multi-step', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          steps,
          context: { user_id: userId }
        })
      });
      
      const result = await response.json();
      setBrowserResult(result);
      return result;
    } catch (error) {
      console.error('Failed to execute automation:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (activeTab === 'identity') {
      fetchUserClones();
    }
  }, [activeTab]);

  const renderIdentityCloning = () => (
    <div className="identity-cloning-section">
      <h3>Identity Cloning & Digital Personas</h3>
      
      <div className="clone-creation-panel">
        <h4>Create New Identity Clone</h4>
        <div className="create-clone-form">
          <div className="clone-types">
            <label>Clone Types:</label>
            <div className="checkbox-group">
              <label><input type="checkbox" value="voice" /> Voice Cloning</label>
              <label><input type="checkbox" value="video" /> Video Generation</label>
              <label><input type="checkbox" value="personality" /> Personality Matching</label>
              <label><input type="checkbox" value="agent" /> Agent Behavior</label>
            </div>
          </div>
          <button 
            className="create-btn"
            onClick={() => createIdentityClone({
              name: "Demo Clone",
              types: ["personality", "voice"],
              sourceData: {}
            })}
            disabled={loading}
          >
            {loading ? "Creating..." : "Create Identity Clone"}
          </button>
        </div>
      </div>

      <div className="existing-clones">
        <h4>Your Identity Clones ({identityClones.length})</h4>
        <div className="clones-grid">
          {identityClones.map((clone) => (
            <div key={clone.clone_id} className="clone-card">
              <div className="clone-header">
                <h5>{clone.name}</h5>
                <span className={`status-badge ${clone.status}`}>{clone.status}</span>
              </div>
              
              <div className="clone-capabilities">
                <h6>Capabilities:</h6>
                {clone.capabilities.voice_cloning && <span className="capability">🎤 Voice</span>}
                {clone.capabilities.video_generation && <span className="capability">🎥 Video</span>}
                {clone.capabilities.personality_matching && <span className="capability">🧠 Personality</span>}
                {clone.capabilities.agent_behavior && <span className="capability">🤖 Agent</span>}
              </div>

              <div className="quality-metrics">
                <h6>Quality Metrics:</h6>
                {clone.quality_metrics.voice_similarity && (
                  <div className="metric">
                    <span>Voice Similarity:</span>
                    <div className="metric-bar">
                      <div 
                        className="metric-fill" 
                        style={{width: `${clone.quality_metrics.voice_similarity * 100}%`}}
                      ></div>
                    </div>
                    <span>{Math.round(clone.quality_metrics.voice_similarity * 100)}%</span>
                  </div>
                )}
                {clone.quality_metrics.personality_accuracy && (
                  <div className="metric">
                    <span>Personality Accuracy:</span>
                    <div className="metric-bar">
                      <div 
                        className="metric-fill" 
                        style={{width: `${clone.quality_metrics.personality_accuracy * 100}%`}}
                      ></div>
                    </div>
                    <span>{Math.round(clone.quality_metrics.personality_accuracy * 100)}%</span>
                  </div>
                )}
              </div>

              <div className="clone-actions">
                <button 
                  className="test-btn"
                  onClick={async () => {
                    const result = await generateCloneResponse(
                      clone.clone_id,
                      "Hello, how are you today?",
                      ["text", "voice"]
                    );
                    console.log("Clone response:", result);
                  }}
                >
                  Test Clone
                </button>
                <button 
                  className="details-btn"
                  onClick={() => setSelectedClone(clone)}
                >
                  View Details
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );

  const renderBrowserAutomation = () => (
    <div className="browser-automation-section">
      <h3>Headless Browser Automation</h3>
      
      <div className="automation-controls">
        <div className="control-group">
          <h4>Webpage Data Extraction</h4>
          <div className="extract-form">
            <input 
              type="text" 
              placeholder="Enter URL to extract from..."
              id="extract-url"
            />
            <button 
              onClick={() => {
                const url = (document.getElementById('extract-url') as HTMLInputElement)?.value;
                if (url) {
                  extractWebpageData(url, {
                    title: "h1, .title, .page-title",
                    price: ".price, .cost, .amount",
                    description: ".description, .content, .summary"
                  });
                }
              }}
              disabled={loading}
            >
              {loading ? "Extracting..." : "Extract Data"}
            </button>
          </div>
        </div>

        <div className="control-group">
          <h4>Form Automation</h4>
          <div className="form-automation">
            <input 
              type="text" 
              placeholder="Form URL..."
              id="form-url"
            />
            <button 
              onClick={() => {
                const url = (document.getElementById('form-url') as HTMLInputElement)?.value;
                if (url) {
                  automateFormFilling(url, {
                    name: "Test User",
                    email: "test@example.com",
                    message: "Automated form submission"
                  });
                }
              }}
              disabled={loading}
            >
              {loading ? "Filling..." : "Fill Form"}
            </button>
          </div>
        </div>

        <div className="control-group">
          <h4>Multi-Step Automation</h4>
          <button 
            onClick={() => {
              executeMultiStepAutomation([
                { action: "navigate", url: "https://example.com" },
                { action: "wait", condition: "page_load" },
                { action: "click", selector: ".search-button" },
                { action: "extract", selector: ".results" }
              ]);
            }}
            disabled={loading}
          >
            {loading ? "Executing..." : "Run Demo Workflow"}
          </button>
        </div>
      </div>

      {browserResult && (
        <div className="automation-results">
          <h4>Automation Results</h4>
          <div className="result-card">
            <div className="result-header">
              <span className={`status ${browserResult.success ? 'success' : 'error'}`}>
                {browserResult.success ? '✅ Success' : '❌ Failed'}
              </span>
              <span className="session-id">Session: {browserResult.session_id}</span>
            </div>
            
            {browserResult.extracted_data && (
              <div className="extracted-data">
                <h5>Extracted Data:</h5>
                <pre>{JSON.stringify(browserResult.extracted_data, null, 2)}</pre>
              </div>
            )}
            
            <div className="metadata">
              <p><strong>Execution Time:</strong> {browserResult.metadata.execution_time}</p>
              <p><strong>Timestamp:</strong> {new Date(browserResult.metadata.timestamp).toLocaleString()}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );

  const renderIntegration = () => (
    <div className="integration-section">
      <h3>Identity-Enhanced Browser Automation</h3>
      <p>Combine identity cloning with browser automation for personalized web interactions.</p>
      
      <div className="integration-scenarios">
        <div className="scenario-card">
          <h4>🎭 Persona-Based Browsing</h4>
          <p>Use identity clones to browse websites with consistent personality and behavior patterns.</p>
          <button className="scenario-btn">Configure Persona Browsing</button>
        </div>
        
        <div className="scenario-card">
          <h4>🤖 Intelligent Form Filling</h4>
          <p>Automatically fill forms using learned preferences and behavioral patterns from identity clones.</p>
          <button className="scenario-btn">Setup Smart Forms</button>
        </div>
        
        <div className="scenario-card">
          <h4>🔄 Adaptive Workflows</h4>
          <p>Create browser automation workflows that adapt based on identity clone preferences and past behavior.</p>
          <button className="scenario-btn">Build Adaptive Flow</button>
        </div>
        
        <div className="scenario-card">
          <h4>📊 Behavioral Learning</h4>
          <p>Capture browsing patterns and preferences to continuously improve identity clone accuracy.</p>
          <button className="scenario-btn">Enable Learning Mode</button>
        </div>
      </div>

      <div className="capabilities-overview">
        <h4>System Capabilities</h4>
        <div className="capabilities-grid">
          <div className="capability-item">
            <h5>🎤 Voice Cloning</h5>
            <p>XTTS-v2 + F5-TTS models for high-quality voice synthesis</p>
          </div>
          <div className="capability-item">
            <h5>🎥 Video Generation</h5>
            <p>Qwen-Image + Video-Gen for realistic avatar creation</p>
          </div>
          <div className="capability-item">
            <h5>🧠 Personality Matching</h5>
            <p>GPT-4-Turbo for personality analysis and replication</p>
          </div>
          <div className="capability-item">
            <h5>🌐 Browser Automation</h5>
            <p>Playwright-powered headless browsing with AI integration</p>
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <div className="identity-browser-dashboard">
      <div className="dashboard-header">
        <h2>Identity Cloning & Headless Browser Automation</h2>
        <p>Advanced AI-powered identity replication and intelligent web automation</p>
      </div>

      <div className="dashboard-tabs">
        <button 
          className={`tab-button ${activeTab === 'identity' ? 'active' : ''}`}
          onClick={() => setActiveTab('identity')}
        >
          Identity Cloning
        </button>
        <button 
          className={`tab-button ${activeTab === 'browser' ? 'active' : ''}`}
          onClick={() => setActiveTab('browser')}
        >
          Browser Automation
        </button>
        <button 
          className={`tab-button ${activeTab === 'integration' ? 'active' : ''}`}
          onClick={() => setActiveTab('integration')}
        >
          AI Integration
        </button>
      </div>

      <div className="dashboard-content">
        {loading && (
          <div className="loading-overlay">
            <div className="spinner"></div>
            <p>Processing...</p>
          </div>
        )}
        
        {activeTab === 'identity' && renderIdentityCloning()}
        {activeTab === 'browser' && renderBrowserAutomation()}
        {activeTab === 'integration' && renderIntegration()}
      </div>

      {selectedClone && (
        <div className="clone-details-modal" onClick={() => setSelectedClone(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h3>{selectedClone.name} - Details</h3>
              <button className="close-btn" onClick={() => setSelectedClone(null)}>×</button>
            </div>
            <div className="modal-body">
              <div className="detail-section">
                <h4>Models Used:</h4>
                <ul>
                  {selectedClone.models_used.voice && <li><strong>Voice:</strong> {selectedClone.models_used.voice}</li>}
                  {selectedClone.models_used.video && <li><strong>Video:</strong> {selectedClone.models_used.video}</li>}
                  {selectedClone.models_used.personality && <li><strong>Personality:</strong> {selectedClone.models_used.personality}</li>}
                  {selectedClone.models_used.agent && <li><strong>Agent:</strong> {selectedClone.models_used.agent}</li>}
                </ul>
              </div>
              <div className="detail-section">
                <h4>Clone Types:</h4>
                <div className="types-list">
                  {selectedClone.clone_types.map((type, index) => (
                    <span key={index} className="type-badge">{type}</span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default IdentityAndBrowserDashboard;
