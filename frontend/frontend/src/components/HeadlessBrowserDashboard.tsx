import React, { useState, useEffect } from 'react';
import './HeadlessBrowserDashboard.css';

interface BrowserSession {
  session_id: string;
  created_at: string;
  status: string;
}

interface BrowserResult {
  success: boolean;
  session_id?: string;
  url?: string;
  extracted_data?: Record<string, any>;
  actions_performed?: Array<{
    action: string;
    field?: string;
    value?: string;
    status: string;
  }>;
  results?: Array<{
    step_number: number;
    action: string;
    target: string;
    status: string;
    execution_time: string;
  }>;
  metadata: {
    execution_time?: string;
    timestamp: string;
    fields_filled?: number;
    form_submitted?: boolean;
    total_steps?: number;
    success_rate?: string;
  };
}

interface BrowserCapabilities {
  success: boolean;
  capabilities: {
    basic_automation: Record<string, boolean>;
    advanced_features: Record<string, boolean>;
    ai_integration: Record<string, boolean>;
    identity_cloning_integration: Record<string, boolean>;
  };
  supported_browsers: string[];
  max_concurrent_sessions: number;
  session_timeout: string;
  status: string;
}

const HeadlessBrowserDashboard: React.FC = () => {
  const [activeSection, setActiveSection] = useState<'extraction' | 'automation' | 'workflows' | 'sessions'>('extraction');
  const [sessions, setSessions] = useState<Record<string, BrowserSession>>({});
  const [browserResult, setBrowserResult] = useState<BrowserResult | null>(null);
  const [capabilities, setCapabilities] = useState<BrowserCapabilities | null>(null);
  const [loading, setLoading] = useState(false);

  // Form states
  const [extractionForm, setExtractionForm] = useState({
    url: '',
    selectors: {
      title: 'h1, .title, .page-title',
      price: '.price, .cost, .amount',
      description: '.description, .content, .summary'
    }
  });

  const [automationForm, setAutomationForm] = useState({
    url: '',
    formData: {
      name: 'Test User',
      email: 'test@example.com',
      message: 'Automated form submission'
    }
  });

  const [workflowSteps, setWorkflowSteps] = useState([
    { action: 'navigate', url: 'https://example.com', target: '', condition: '', selector: '' },
    { action: 'wait', condition: 'page_load', target: '', url: '', selector: '' },
    { action: 'click', selector: '.search-button', target: '.search-button', url: '', condition: '' },
    { action: 'extract', selector: '.results', target: '.results', url: '', condition: '' }
  ]);

  // Browser Session Management
  const createBrowserSession = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/browser/session', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({})
      });
      
      const result = await response.json();
      if (result.session_id) {
        fetchBrowserSessions();
        return result.session_id;
      }
    } catch (error) {
      console.error('Failed to create browser session:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchBrowserSessions = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/browser/sessions');
      const result = await response.json();
      setSessions(result.sessions || {});
    } catch (error) {
      console.error('Failed to fetch sessions:', error);
    }
  };

  const fetchBrowserCapabilities = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/browser/capabilities');
      const result = await response.json();
      setCapabilities(result);
    } catch (error) {
      console.error('Failed to fetch capabilities:', error);
    }
  };

  // Browser Automation Functions
  const extractWebpageData = async () => {
    if (!extractionForm.url) {
      alert('Please enter a URL to extract from');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/browser/automation/webpage-extract', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          url: extractionForm.url,
          selectors: extractionForm.selectors,
          screenshot: true
        })
      });
      
      const result = await response.json();
      setBrowserResult(result);
    } catch (error) {
      console.error('Failed to extract webpage data:', error);
      alert('Failed to extract webpage data');
    } finally {
      setLoading(false);
    }
  };

  const automateFormFilling = async () => {
    if (!automationForm.url) {
      alert('Please enter a form URL');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/browser/automation/form-fill', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          url: automationForm.url,
          form_data: automationForm.formData,
          submit: true
        })
      });
      
      const result = await response.json();
      setBrowserResult(result);
    } catch (error) {
      console.error('Failed to automate form filling:', error);
      alert('Failed to automate form filling');
    } finally {
      setLoading(false);
    }
  };

  const executeMultiStepWorkflow = async () => {
    setLoading(true);
    try {
      const steps = workflowSteps.map(step => ({
        action: step.action,
        ...(step.action === 'navigate' && { url: step.url }),
        ...(step.action === 'wait' && { condition: step.condition }),
        ...(step.action !== 'navigate' && step.action !== 'wait' && { selector: step.selector })
      }));

      const response = await fetch('http://localhost:8000/api/v1/browser/automation/multi-step', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          steps,
          context: { user_id: 'user123' }
        })
      });
      
      const result = await response.json();
      setBrowserResult(result);
    } catch (error) {
      console.error('Failed to execute workflow:', error);
      alert('Failed to execute workflow');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBrowserSessions();
    fetchBrowserCapabilities();
  }, []);

  const renderDataExtraction = () => (
    <div className="extraction-section">
      <h3>🔍 Webpage Data Extraction</h3>
      <p>Extract structured data from any webpage using CSS selectors</p>
      
      <div className="extraction-form">
        <div className="form-group">
          <label htmlFor="extract-url">Target URL:</label>
          <input
            type="text"
            id="extract-url"
            value={extractionForm.url}
            onChange={(e) => setExtractionForm(prev => ({ ...prev, url: e.target.value }))}
            placeholder="https://example.com/page-to-extract"
          />
        </div>

        <div className="form-group">
          <label>CSS Selectors:</label>
          <div className="selectors-grid">
            {Object.entries(extractionForm.selectors).map(([key, value]) => (
              <div key={key} className="selector-item">
                <label>{key.charAt(0).toUpperCase() + key.slice(1)}:</label>
                <input
                  type="text"
                  value={value}
                  onChange={(e) => setExtractionForm(prev => ({
                    ...prev,
                    selectors: { ...prev.selectors, [key]: e.target.value }
                  }))}
                  placeholder={`CSS selector for ${key}`}
                />
              </div>
            ))}
          </div>
        </div>

        <button 
          className="extract-btn"
          onClick={extractWebpageData}
          disabled={loading || !extractionForm.url}
        >
          {loading ? "Extracting..." : "Extract Data & Screenshot"}
        </button>
      </div>
    </div>
  );

  const renderFormAutomation = () => (
    <div className="automation-section">
      <h3>📝 Form Automation</h3>
      <p>Automatically fill and submit web forms</p>
      
      <div className="automation-form">
        <div className="form-group">
          <label htmlFor="form-url">Form URL:</label>
          <input
            type="text"
            id="form-url"
            value={automationForm.url}
            onChange={(e) => setAutomationForm(prev => ({ ...prev, url: e.target.value }))}
            placeholder="https://example.com/contact-form"
          />
        </div>

        <div className="form-group">
          <label>Form Data:</label>
          <div className="form-data-grid">
            {Object.entries(automationForm.formData).map(([key, value]) => (
              <div key={key} className="form-data-item">
                <label>{key.charAt(0).toUpperCase() + key.slice(1)}:</label>
                <input
                  type="text"
                  value={value}
                  onChange={(e) => setAutomationForm(prev => ({
                    ...prev,
                    formData: { ...prev.formData, [key]: e.target.value }
                  }))}
                  placeholder={`Value for ${key} field`}
                />
              </div>
            ))}
          </div>
        </div>

        <button 
          className="automate-btn"
          onClick={automateFormFilling}
          disabled={loading || !automationForm.url}
        >
          {loading ? "Automating..." : "Fill & Submit Form"}
        </button>
      </div>
    </div>
  );

  const renderWorkflows = () => (
    <div className="workflows-section">
      <h3>⚡ Multi-Step Workflows</h3>
      <p>Execute complex browser automation sequences</p>
      
      <div className="workflow-builder">
        <div className="workflow-steps">
          <h4>Workflow Steps:</h4>
          {workflowSteps.map((step, index) => (
            <div key={index} className="workflow-step">
              <div className="step-header">
                <span className="step-number">{index + 1}</span>
                <select
                  value={step.action}
                  onChange={(e) => {
                    const newSteps = [...workflowSteps];
                    newSteps[index] = { ...step, action: e.target.value };
                    setWorkflowSteps(newSteps);
                  }}
                >
                  <option value="navigate">Navigate</option>
                  <option value="click">Click</option>
                  <option value="wait">Wait</option>
                  <option value="extract">Extract</option>
                  <option value="type">Type</option>
                </select>
              </div>
              
              <div className="step-config">
                {step.action === 'navigate' && (
                  <input
                    type="text"
                    placeholder="URL to navigate to"
                    value={step.url || ''}
                    onChange={(e) => {
                      const newSteps = [...workflowSteps];
                      newSteps[index] = { ...step, url: e.target.value };
                      setWorkflowSteps(newSteps);
                    }}
                  />
                )}
                {(step.action === 'click' || step.action === 'extract' || step.action === 'type') && (
                  <input
                    type="text"
                    placeholder="CSS selector"
                    value={step.selector || ''}
                    onChange={(e) => {
                      const newSteps = [...workflowSteps];
                      newSteps[index] = { ...step, selector: e.target.value };
                      setWorkflowSteps(newSteps);
                    }}
                  />
                )}
                {step.action === 'wait' && (
                  <input
                    type="text"
                    placeholder="Wait condition (page_load, element_present)"
                    value={step.condition || ''}
                    onChange={(e) => {
                      const newSteps = [...workflowSteps];
                      newSteps[index] = { ...step, condition: e.target.value };
                      setWorkflowSteps(newSteps);
                    }}
                  />
                )}
              </div>
            </div>
          ))}
        </div>

        <div className="workflow-actions">
          <button 
            className="add-step-btn"
            onClick={() => setWorkflowSteps([...workflowSteps, { action: 'navigate', target: '', url: '', condition: '', selector: '' }])}
          >
            Add Step
          </button>
          <button 
            className="execute-workflow-btn"
            onClick={executeMultiStepWorkflow}
            disabled={loading || workflowSteps.length === 0}
          >
            {loading ? "Executing..." : "Execute Workflow"}
          </button>
        </div>
      </div>
    </div>
  );

  const renderSessions = () => (
    <div className="sessions-section">
      <h3>🔧 Browser Sessions</h3>
      <p>Manage active browser sessions and view capabilities</p>
      
      <div className="sessions-management">
        <div className="sessions-header">
          <h4>Active Sessions ({Object.keys(sessions).length})</h4>
          <button 
            className="create-session-btn"
            onClick={createBrowserSession}
            disabled={loading}
          >
            {loading ? "Creating..." : "Create New Session"}
          </button>
        </div>

        <div className="sessions-list">
          {Object.entries(sessions).map(([sessionId, session]) => (
            <div key={sessionId} className="session-card">
              <div className="session-info">
                <strong>Session ID:</strong> {sessionId}
              </div>
              <div className="session-info">
                <strong>Status:</strong> 
                <span className={`status ${session.status}`}>{session.status}</span>
              </div>
              <div className="session-info">
                <strong>Created:</strong> {new Date(session.created_at).toLocaleString()}
              </div>
            </div>
          ))}
        </div>
      </div>

      {capabilities && (
        <div className="capabilities-section">
          <h4>Browser Capabilities</h4>
          <div className="capabilities-grid">
            <div className="capability-group">
              <h5>Basic Automation:</h5>
              <ul>
                {Object.entries(capabilities.capabilities.basic_automation).map(([key, value]) => (
                  <li key={key} className={value ? 'supported' : 'not-supported'}>
                    {value ? '✅' : '❌'} {key.replace('_', ' ').toUpperCase()}
                  </li>
                ))}
              </ul>
            </div>
            
            <div className="capability-group">
              <h5>Advanced Features:</h5>
              <ul>
                {Object.entries(capabilities.capabilities.advanced_features).map(([key, value]) => (
                  <li key={key} className={value ? 'supported' : 'not-supported'}>
                    {value ? '✅' : '❌'} {key.replace('_', ' ').toUpperCase()}
                  </li>
                ))}
              </ul>
            </div>
            
            <div className="capability-group">
              <h5>AI Integration:</h5>
              <ul>
                {Object.entries(capabilities.capabilities.ai_integration).map(([key, value]) => (
                  <li key={key} className={value ? 'supported' : 'not-supported'}>
                    {value ? '✅' : '❌'} {key.replace('_', ' ').toUpperCase()}
                  </li>
                ))}
              </ul>
            </div>
          </div>
          
          <div className="system-info">
            <p><strong>Supported Browsers:</strong> {capabilities.supported_browsers.join(', ')}</p>
            <p><strong>Max Concurrent Sessions:</strong> {capabilities.max_concurrent_sessions}</p>
            <p><strong>Session Timeout:</strong> {capabilities.session_timeout}</p>
            <p><strong>Status:</strong> <span className="status-mode">{capabilities.status}</span></p>
          </div>
        </div>
      )}
    </div>
  );

  return (
    <div className="headless-browser-dashboard">
      <div className="dashboard-header">
        <h2>🌐 Headless Browser Automation</h2>
        <p>Powerful web automation with Playwright-powered intelligent browsing</p>
      </div>

      <div className="dashboard-tabs">
        <button 
          className={`tab-button ${activeSection === 'extraction' ? 'active' : ''}`}
          onClick={() => setActiveSection('extraction')}
        >
          Data Extraction
        </button>
        <button 
          className={`tab-button ${activeSection === 'automation' ? 'active' : ''}`}
          onClick={() => setActiveSection('automation')}
        >
          Form Automation
        </button>
        <button 
          className={`tab-button ${activeSection === 'workflows' ? 'active' : ''}`}
          onClick={() => setActiveSection('workflows')}
        >
          Workflows
        </button>
        <button 
          className={`tab-button ${activeSection === 'sessions' ? 'active' : ''}`}
          onClick={() => setActiveSection('sessions')}
        >
          Sessions & Capabilities
        </button>
      </div>

      <div className="dashboard-content">
        {activeSection === 'extraction' && renderDataExtraction()}
        {activeSection === 'automation' && renderFormAutomation()}
        {activeSection === 'workflows' && renderWorkflows()}
        {activeSection === 'sessions' && renderSessions()}
      </div>

      {browserResult && (
        <div className="browser-result-section">
          <h3>Automation Result</h3>
          <div className="result-card">
            <div className="result-header">
              <span className={`result-status ${browserResult.success ? 'success' : 'error'}`}>
                {browserResult.success ? '✅ Success' : '❌ Failed'}
              </span>
              {browserResult.session_id && (
                <span className="session-info">Session: {browserResult.session_id}</span>
              )}
            </div>

            {browserResult.extracted_data && (
              <div className="extracted-data-display">
                <h4>Extracted Data:</h4>
                <div className="data-grid">
                  {Object.entries(browserResult.extracted_data).map(([key, value]) => (
                    <div key={key} className="data-item">
                      <strong>{key}:</strong>
                      <span>{typeof value === 'string' ? value : JSON.stringify(value)}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {browserResult.actions_performed && (
              <div className="actions-display">
                <h4>Actions Performed:</h4>
                <div className="actions-list">
                  {browserResult.actions_performed.map((action, index) => (
                    <div key={index} className="action-item">
                      <span className={`action-status ${action.status}`}>
                        {action.status === 'success' ? '✅' : '❌'}
                      </span>
                      <span className="action-type">{action.action.toUpperCase()}</span>
                      {action.field && <span className="action-field">Field: {action.field}</span>}
                      {action.value && <span className="action-value">Value: {action.value}</span>}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {browserResult.results && (
              <div className="workflow-results-display">
                <h4>Workflow Steps Results:</h4>
                <div className="steps-results">
                  {browserResult.results.map((result, index) => (
                    <div key={index} className="step-result">
                      <div className="step-info">
                        <span className="step-num">Step {result.step_number}</span>
                        <span className="step-action">{result.action.toUpperCase()}</span>
                        <span className={`step-status ${result.status}`}>
                          {result.status === 'success' ? '✅' : '❌'}
                        </span>
                      </div>
                      <div className="step-details">
                        <span>Target: {result.target}</span>
                        <span>Time: {result.execution_time}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="result-metadata">
              <div className="metadata-grid">
                {browserResult.metadata.execution_time && (
                  <div className="metadata-item">
                    <strong>Execution Time:</strong> {browserResult.metadata.execution_time}
                  </div>
                )}
                {browserResult.metadata.fields_filled && (
                  <div className="metadata-item">
                    <strong>Fields Filled:</strong> {browserResult.metadata.fields_filled}
                  </div>
                )}
                {browserResult.metadata.total_steps && (
                  <div className="metadata-item">
                    <strong>Total Steps:</strong> {browserResult.metadata.total_steps}
                  </div>
                )}
                {browserResult.metadata.success_rate && (
                  <div className="metadata-item">
                    <strong>Success Rate:</strong> {browserResult.metadata.success_rate}
                  </div>
                )}
                <div className="metadata-item">
                  <strong>Timestamp:</strong> {new Date(browserResult.metadata.timestamp).toLocaleString()}
                </div>
              </div>
            </div>

            <button 
              className="close-result-btn"
              onClick={() => setBrowserResult(null)}
            >
              Close Result
            </button>
          </div>
        </div>
      )}

      {loading && (
        <div className="loading-overlay">
          <div className="loading-spinner"></div>
          <p>Processing browser automation...</p>
        </div>
      )}
    </div>
  );
};

export default HeadlessBrowserDashboard;
