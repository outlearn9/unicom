import React, { useState, useEffect } from 'react';
import './PersonalizationDashboard.css';

interface UserProfile {
  user_id: string;
  status: string;
  preferences: {
    communication_style: string;
    ai_interaction_level: string;
    theme: string;
    language: string;
    working_style?: string;
  };
  interaction_patterns: {
    morning_activity?: number;
    ai_tool_usage?: number;
    meeting_frequency?: number;
  };
  ai_preferences: {
    response_style: string;
    technical_level: number;
    show_confidence_scores: boolean;
    code_examples: boolean;
    insight_display?: string;
  };
}

interface Recommendation {
  type: string;
  suggestion: string;
  reason: string;
  confidence: number;
}

interface Analytics {
  user_id: string;
  period: string;
  interaction_summary?: {
    total_interactions: number;
    ai_interactions: number;
    most_used_features: string[];
    peak_activity_hours: string[];
  };
  behavior_patterns?: {
    morning_activity: number;
    afternoon_productivity: number;
    ai_reliance: number;
    communication_frequency: number;
  };
  ai_interaction_insights?: {
    preferred_response_length: string;
    successful_interactions: string;
    most_asked_topics: string[];
    preferred_ai_models: string[];
  };
  personalization_score?: number;
}

const PersonalizationDashboard: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'profile' | 'analytics' | 'recommendations'>('profile');
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [loading, setLoading] = useState(false);
  const [userId] = useState('user123'); // Mock user ID

  useEffect(() => {
    if (activeTab === 'profile') {
      fetchUserProfile();
    } else if (activeTab === 'analytics') {
      fetchAnalytics();
    } else if (activeTab === 'recommendations') {
      fetchRecommendations();
    }
  }, [activeTab]);

  const fetchUserProfile = async () => {
    setLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/personalization/profile/${userId}`);
      const data = await response.json();
      setUserProfile(data);
    } catch (error) {
      console.error('Failed to fetch user profile:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchAnalytics = async () => {
    setLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/personalization/analytics/${userId}`);
      const data = await response.json();
      setAnalytics(data);
    } catch (error) {
      console.error('Failed to fetch analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchRecommendations = async () => {
    setLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/personalization/recommendations/${userId}`);
      const data = await response.json();
      setRecommendations(data.recommendations || []);
    } catch (error) {
      console.error('Failed to fetch recommendations:', error);
    } finally {
      setLoading(false);
    }
  };

  const updatePreference = async (key: string, value: any) => {
    try {
      if (!userProfile) return;
      
      const updatedProfile: UserProfile = {
        ...userProfile,
        preferences: {
          ...userProfile.preferences,
          [key]: value
        }
      };
      
      await fetch(`http://localhost:8000/api/v1/personalization/profile/${userId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(updatedProfile)
      });
      
      setUserProfile(updatedProfile);
    } catch (error) {
      console.error('Failed to update preference:', error);
    }
  };

  const trackInteraction = async (feature: string, context: any = {}) => {
    try {
      await fetch('http://localhost:8000/api/v1/personalization/track-interaction', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          type: 'feature_usage',
          feature,
          context
        })
      });
    } catch (error) {
      console.error('Failed to track interaction:', error);
    }
  };

  const renderProfile = () => (
    <div className="personalization-section">
      <h3>User Profile & Preferences</h3>
      {userProfile && (
        <div className="profile-content">
          <div className="profile-header">
            <div className="user-status">
              <span className={`status-badge ${userProfile.status}`}>
                {userProfile.status.replace('_', ' ').toUpperCase()}
              </span>
              <small>User ID: {userProfile.user_id}</small>
            </div>
          </div>

          <div className="preferences-grid">
            <div className="preference-group">
              <h4>Communication Preferences</h4>
              <div className="preference-item">
                <label>Communication Style:</label>
                <select 
                  value={userProfile.preferences.communication_style}
                  onChange={(e) => updatePreference('communication_style', e.target.value)}
                >
                  <option value="formal">Formal</option>
                  <option value="casual">Casual</option>
                  <option value="balanced">Balanced</option>
                </select>
              </div>
              <div className="preference-item">
                <label>AI Interaction Level:</label>
                <select 
                  value={userProfile.preferences.ai_interaction_level}
                  onChange={(e) => updatePreference('ai_interaction_level', e.target.value)}
                >
                  <option value="minimal">Minimal</option>
                  <option value="moderate">Moderate</option>
                  <option value="high">High</option>
                </select>
              </div>
            </div>

            <div className="preference-group">
              <h4>AI Preferences</h4>
              <div className="preference-item">
                <label>Response Style:</label>
                <select 
                  value={userProfile.ai_preferences.response_style}
                  onChange={(e) => updatePreference('response_style', e.target.value)}
                >
                  <option value="concise">Concise</option>
                  <option value="detailed">Detailed</option>
                  <option value="balanced">Balanced</option>
                </select>
              </div>
              <div className="preference-item">
                <label>Technical Level:</label>
                <input 
                  type="range" 
                  min="1" 
                  max="5" 
                  value={userProfile.ai_preferences.technical_level}
                  onChange={(e) => updatePreference('technical_level', parseInt(e.target.value))}
                />
                <span>{userProfile.ai_preferences.technical_level}/5</span>
              </div>
              <div className="preference-item">
                <label>
                  <input 
                    type="checkbox" 
                    checked={userProfile.ai_preferences.show_confidence_scores}
                    onChange={(e) => updatePreference('show_confidence_scores', e.target.checked)}
                  />
                  Show Confidence Scores
                </label>
              </div>
            </div>
          </div>

          <div className="interaction-patterns">
            <h4>Interaction Patterns</h4>
            <div className="patterns-grid">
              {Object.entries(userProfile.interaction_patterns).map(([key, value]) => (
                <div key={key} className="pattern-item">
                  <label>{key.replace('_', ' ').toUpperCase()}</label>
                  <div className="pattern-bar">
                    <div 
                      className="pattern-fill" 
                      style={{width: `${(value as number) * 100}%`}}
                    ></div>
                  </div>
                  <span>{Math.round((value as number) * 100)}%</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );

  const renderAnalytics = () => (
    <div className="personalization-section">
      <h3>Behavior Analytics</h3>
      {analytics && (
        <div className="analytics-content">
          {analytics.interaction_summary && (
            <div className="analytics-group">
              <h4>Interaction Summary</h4>
              <div className="stats-grid">
                <div className="stat-item">
                  <div className="stat-number">{analytics.interaction_summary.total_interactions}</div>
                  <div className="stat-label">Total Interactions</div>
                </div>
                <div className="stat-item">
                  <div className="stat-number">{analytics.interaction_summary.ai_interactions}</div>
                  <div className="stat-label">AI Interactions</div>
                </div>
                <div className="stat-item">
                  <div className="stat-list">
                    <div className="stat-label">Most Used Features:</div>
                    {analytics.interaction_summary.most_used_features.map((feature, index) => (
                      <span key={index} className="feature-tag">{feature}</span>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}

          {analytics.behavior_patterns && (
            <div className="analytics-group">
              <h4>Behavior Patterns</h4>
              <div className="patterns-visualization">
                {Object.entries(analytics.behavior_patterns).map(([key, value]) => (
                  <div key={key} className="behavior-metric">
                    <label>{key.replace('_', ' ').toUpperCase()}</label>
                    <div className="metric-bar">
                      <div 
                        className="metric-fill" 
                        style={{width: `${value * 100}%`}}
                      ></div>
                    </div>
                    <span>{Math.round(value * 100)}%</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {analytics.ai_interaction_insights && (
            <div className="analytics-group">
              <h4>AI Interaction Insights</h4>
              <div className="insights-grid">
                <div className="insight-item">
                  <label>Success Rate:</label>
                  <span className="success-rate">{analytics.ai_interaction_insights.successful_interactions}</span>
                </div>
                <div className="insight-item">
                  <label>Preferred Length:</label>
                  <span>{analytics.ai_interaction_insights.preferred_response_length}</span>
                </div>
                <div className="insight-item">
                  <label>Top Topics:</label>
                  <div className="topic-tags">
                    {analytics.ai_interaction_insights.most_asked_topics.map((topic, index) => (
                      <span key={index} className="topic-tag">{topic}</span>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}

          {analytics.personalization_score && (
            <div className="personalization-score">
              <h4>Personalization Score</h4>
              <div className="score-display">
                <div className="score-circle">
                  <span>{Math.round(analytics.personalization_score * 100)}%</span>
                </div>
                <p>Your personalization level based on interaction patterns and preferences</p>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );

  const renderRecommendations = () => (
    <div className="personalization-section">
      <h3>Personalized Recommendations</h3>
      <div className="recommendations-content">
        {recommendations.map((rec, index) => (
          <div key={index} className="recommendation-card">
            <div className="recommendation-header">
              <span className="recommendation-type">{rec.type.toUpperCase()}</span>
              <span className="confidence-score">{Math.round(rec.confidence * 100)}% confidence</span>
            </div>
            <div className="recommendation-suggestion">
              <strong>{rec.suggestion}</strong>
            </div>
            <div className="recommendation-reason">
              {rec.reason}
            </div>
            <div className="recommendation-actions">
              <button 
                className="apply-btn"
                onClick={() => {
                  trackInteraction('recommendation_applied', { type: rec.type, suggestion: rec.suggestion });
                  // Here you would implement the logic to apply the recommendation
                }}
              >
                Apply
              </button>
              <button 
                className="dismiss-btn"
                onClick={() => trackInteraction('recommendation_dismissed', { type: rec.type })}
              >
                Dismiss
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );

  return (
    <div className="personalization-dashboard">
      <div className="dashboard-header">
        <h2>Personalization Dashboard</h2>
        <p>Customize your AI experience based on your behavior and preferences</p>
      </div>

      <div className="dashboard-tabs">
        <button 
          className={`tab-button ${activeTab === 'profile' ? 'active' : ''}`}
          onClick={() => {
            setActiveTab('profile');
            trackInteraction('tab_switch', { tab: 'profile' });
          }}
        >
          Profile & Preferences
        </button>
        <button 
          className={`tab-button ${activeTab === 'analytics' ? 'active' : ''}`}
          onClick={() => {
            setActiveTab('analytics');
            trackInteraction('tab_switch', { tab: 'analytics' });
          }}
        >
          Behavior Analytics
        </button>
        <button 
          className={`tab-button ${activeTab === 'recommendations' ? 'active' : ''}`}
          onClick={() => {
            setActiveTab('recommendations');
            trackInteraction('tab_switch', { tab: 'recommendations' });
          }}
        >
          Recommendations
        </button>
      </div>

      <div className="dashboard-content">
        {loading ? (
          <div className="loading-state">
            <div className="spinner"></div>
            <p>Loading personalization data...</p>
          </div>
        ) : (
          <>
            {activeTab === 'profile' && renderProfile()}
            {activeTab === 'analytics' && renderAnalytics()}
            {activeTab === 'recommendations' && renderRecommendations()}
          </>
        )}
      </div>
    </div>
  );
};

export default PersonalizationDashboard;
