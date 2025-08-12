import React, { useState, useEffect } from 'react';
import './IdentityCloningDashboard.css';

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

const IdentityCloningDashboard: React.FC = () => {
  const [identityClones, setIdentityClones] = useState<IdentityClone[]>([]);
  const [selectedClone, setSelectedClone] = useState<IdentityClone | null>(null);
  const [loading, setLoading] = useState(false);
  const [newClone, setNewClone] = useState({
    name: '',
    types: [] as string[]
  });
  const [generatedResponse, setGeneratedResponse] = useState<any>(null);
  const [userId] = useState('user123');

  const createIdentityClone = async () => {
    if (!newClone.name || newClone.types.length === 0) {
      alert('Please provide clone name and select at least one type');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/identity/clone', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          name: newClone.name,
          clone_types: newClone.types,
          source_data: {
            text_chat: [],
            voice_recording: [],
            video_recording: []
          }
        })
      });
      
      const result = await response.json();
      if (result.success) {
        fetchUserClones();
        setNewClone({ name: '', types: [] });
        alert('Identity clone created successfully!');
      }
    } catch (error) {
      console.error('Failed to create identity clone:', error);
      alert('Failed to create identity clone');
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
      if (result.success) {
        setGeneratedResponse(result.response);
      }
      return result;
    } catch (error) {
      console.error('Failed to generate clone response:', error);
      alert('Failed to generate clone response');
    } finally {
      setLoading(false);
    }
  };

  const handleCloneTypeChange = (type: string, checked: boolean) => {
    if (checked) {
      setNewClone(prev => ({
        ...prev,
        types: [...prev.types, type]
      }));
    } else {
      setNewClone(prev => ({
        ...prev,
        types: prev.types.filter(t => t !== type)
      }));
    }
  };

  useEffect(() => {
    fetchUserClones();
  }, []);

  return (
    <div className="identity-cloning-dashboard">
      <div className="dashboard-header">
        <h2>🎭 Identity Cloning Module</h2>
        <p>Create and manage digital identity clones with AI-powered voice, video, and personality replication</p>
      </div>

      <div className="clone-creation-section">
        <h3>Create New Identity Clone</h3>
        <div className="creation-form">
          <div className="form-group">
            <label htmlFor="clone-name">Clone Name:</label>
            <input
              type="text"
              id="clone-name"
              value={newClone.name}
              onChange={(e) => setNewClone(prev => ({ ...prev, name: e.target.value }))}
              placeholder="Enter clone name..."
            />
          </div>

          <div className="form-group">
            <label>Clone Types:</label>
            <div className="clone-types-grid">
              <label className="clone-type-option">
                <input
                  type="checkbox"
                  value="voice"
                  checked={newClone.types.includes('voice')}
                  onChange={(e) => handleCloneTypeChange('voice', e.target.checked)}
                />
                <div className="option-content">
                  <span className="option-icon">🎤</span>
                  <div>
                    <strong>Voice Cloning</strong>
                    <p>XTTS-v2 + F5-TTS models</p>
                  </div>
                </div>
              </label>

              <label className="clone-type-option">
                <input
                  type="checkbox"
                  value="video"
                  checked={newClone.types.includes('video')}
                  onChange={(e) => handleCloneTypeChange('video', e.target.checked)}
                />
                <div className="option-content">
                  <span className="option-icon">🎥</span>
                  <div>
                    <strong>Video Generation</strong>
                    <p>Qwen-Image + Video-Gen</p>
                  </div>
                </div>
              </label>

              <label className="clone-type-option">
                <input
                  type="checkbox"
                  value="personality"
                  checked={newClone.types.includes('personality')}
                  onChange={(e) => handleCloneTypeChange('personality', e.target.checked)}
                />
                <div className="option-content">
                  <span className="option-icon">🧠</span>
                  <div>
                    <strong>Personality Matching</strong>
                    <p>GPT-4-Turbo analysis</p>
                  </div>
                </div>
              </label>

              <label className="clone-type-option">
                <input
                  type="checkbox"
                  value="agent"
                  checked={newClone.types.includes('agent')}
                  onChange={(e) => handleCloneTypeChange('agent', e.target.checked)}
                />
                <div className="option-content">
                  <span className="option-icon">🤖</span>
                  <div>
                    <strong>Agent Behavior</strong>
                    <p>Claude-3-Sonnet patterns</p>
                  </div>
                </div>
              </label>
            </div>
          </div>

          <button 
            className="create-clone-btn"
            onClick={createIdentityClone}
            disabled={loading || !newClone.name || newClone.types.length === 0}
          >
            {loading ? "Creating Clone..." : "Create Identity Clone"}
          </button>
        </div>
      </div>

      <div className="existing-clones-section">
        <h3>Your Identity Clones ({identityClones.length})</h3>
        
        {identityClones.length === 0 ? (
          <div className="no-clones">
            <p>No identity clones created yet. Create your first clone above!</p>
          </div>
        ) : (
          <div className="clones-grid">
            {identityClones.map((clone) => (
              <div key={clone.clone_id} className="clone-card">
                <div className="clone-header">
                  <h4>{clone.name}</h4>
                  <span className={`status-badge ${clone.status}`}>
                    {clone.status.toUpperCase()}
                  </span>
                </div>

                <div className="clone-capabilities">
                  <h5>Capabilities:</h5>
                  <div className="capabilities-list">
                    {clone.capabilities.voice_cloning && (
                      <span className="capability-badge voice">🎤 Voice</span>
                    )}
                    {clone.capabilities.video_generation && (
                      <span className="capability-badge video">🎥 Video</span>
                    )}
                    {clone.capabilities.personality_matching && (
                      <span className="capability-badge personality">🧠 Personality</span>
                    )}
                    {clone.capabilities.agent_behavior && (
                      <span className="capability-badge agent">🤖 Agent</span>
                    )}
                  </div>
                </div>

                <div className="quality-metrics">
                  <h5>Quality Metrics:</h5>
                  <div className="metrics-list">
                    {clone.quality_metrics.voice_similarity && (
                      <div className="metric-item">
                        <span className="metric-label">Voice Similarity:</span>
                        <div className="metric-bar">
                          <div 
                            className="metric-fill voice-fill" 
                            style={{width: `${clone.quality_metrics.voice_similarity * 100}%`}}
                          ></div>
                        </div>
                        <span className="metric-value">
                          {Math.round(clone.quality_metrics.voice_similarity * 100)}%
                        </span>
                      </div>
                    )}
                    {clone.quality_metrics.video_realism && (
                      <div className="metric-item">
                        <span className="metric-label">Video Realism:</span>
                        <div className="metric-bar">
                          <div 
                            className="metric-fill video-fill" 
                            style={{width: `${clone.quality_metrics.video_realism * 100}%`}}
                          ></div>
                        </div>
                        <span className="metric-value">
                          {Math.round(clone.quality_metrics.video_realism * 100)}%
                        </span>
                      </div>
                    )}
                    {clone.quality_metrics.personality_accuracy && (
                      <div className="metric-item">
                        <span className="metric-label">Personality Accuracy:</span>
                        <div className="metric-bar">
                          <div 
                            className="metric-fill personality-fill" 
                            style={{width: `${clone.quality_metrics.personality_accuracy * 100}%`}}
                          ></div>
                        </div>
                        <span className="metric-value">
                          {Math.round(clone.quality_metrics.personality_accuracy * 100)}%
                        </span>
                      </div>
                    )}
                  </div>
                </div>

                <div className="clone-actions">
                  <button 
                    className="test-clone-btn"
                    onClick={async () => {
                      await generateCloneResponse(
                        clone.clone_id,
                        "Hello! How are you today? Can you tell me about yourself?",
                        ["text", "voice", "video"].filter(format => 
                          format === "text" || 
                          (format === "voice" && clone.capabilities.voice_cloning) ||
                          (format === "video" && clone.capabilities.video_generation)
                        )
                      );
                    }}
                    disabled={loading}
                  >
                    {loading ? "Generating..." : "Test Clone"}
                  </button>
                  <button 
                    className="view-details-btn"
                    onClick={() => setSelectedClone(clone)}
                  >
                    View Details
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {generatedResponse && (
        <div className="generated-response-section">
          <h3>Generated Response</h3>
          <div className="response-card">
            <div className="response-header">
              <span>Clone ID: {generatedResponse.clone_id}</span>
              <span>Generated: {new Date(generatedResponse.generated_at).toLocaleString()}</span>
            </div>
            
            {generatedResponse.text && (
              <div className="response-text">
                <h4>Text Response:</h4>
                <p>{generatedResponse.text}</p>
              </div>
            )}
            
            {generatedResponse.voice && (
              <div className="response-voice">
                <h4>Voice Response:</h4>
                <div className="voice-info">
                  <p><strong>Model:</strong> {generatedResponse.voice.model}</p>
                  <p><strong>Duration:</strong> {generatedResponse.voice.duration}</p>
                  <p><strong>Quality:</strong> {generatedResponse.voice.quality}</p>
                  <a href={generatedResponse.voice.audio_url} target="_blank" rel="noopener noreferrer">
                    Play Audio (Mock)
                  </a>
                </div>
              </div>
            )}
            
            {generatedResponse.video && (
              <div className="response-video">
                <h4>Video Response:</h4>
                <div className="video-info">
                  <p><strong>Model:</strong> {generatedResponse.video.model}</p>
                  <p><strong>Duration:</strong> {generatedResponse.video.duration}</p>
                  <p><strong>Resolution:</strong> {generatedResponse.video.resolution}</p>
                  <a href={generatedResponse.video.video_url} target="_blank" rel="noopener noreferrer">
                    Watch Video (Mock)
                  </a>
                </div>
              </div>
            )}
            
            <button 
              className="close-response-btn"
              onClick={() => setGeneratedResponse(null)}
            >
              Close
            </button>
          </div>
        </div>
      )}

      {selectedClone && (
        <div className="clone-details-modal" onClick={() => setSelectedClone(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h3>{selectedClone.name} - Detailed Information</h3>
              <button className="close-modal-btn" onClick={() => setSelectedClone(null)}>
                ×
              </button>
            </div>
            
            <div className="modal-body">
              <div className="detail-section">
                <h4>Clone Configuration:</h4>
                <div className="config-grid">
                  <div className="config-item">
                    <strong>Clone ID:</strong> {selectedClone.clone_id}
                  </div>
                  <div className="config-item">
                    <strong>User ID:</strong> {selectedClone.user_id}
                  </div>
                  <div className="config-item">
                    <strong>Status:</strong> {selectedClone.status}
                  </div>
                </div>
              </div>

              <div className="detail-section">
                <h4>AI Models Used:</h4>
                <div className="models-grid">
                  {selectedClone.models_used.voice && (
                    <div className="model-item">
                      <strong>Voice:</strong> {selectedClone.models_used.voice}
                    </div>
                  )}
                  {selectedClone.models_used.video && (
                    <div className="model-item">
                      <strong>Video:</strong> {selectedClone.models_used.video}
                    </div>
                  )}
                  {selectedClone.models_used.personality && (
                    <div className="model-item">
                      <strong>Personality:</strong> {selectedClone.models_used.personality}
                    </div>
                  )}
                  {selectedClone.models_used.agent && (
                    <div className="model-item">
                      <strong>Agent:</strong> {selectedClone.models_used.agent}
                    </div>
                  )}
                </div>
              </div>

              <div className="detail-section">
                <h4>Clone Types:</h4>
                <div className="types-list">
                  {selectedClone.clone_types.map((type, index) => (
                    <span key={index} className={`type-badge ${type}`}>
                      {type.toUpperCase()}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {loading && (
        <div className="loading-overlay">
          <div className="loading-spinner"></div>
          <p>Processing...</p>
        </div>
      )}
    </div>
  );
};

export default IdentityCloningDashboard;
