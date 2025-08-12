import React, { useState, useEffect } from 'react';
import './GeneralQueriesComponent.css';

interface QueryResult {
  success: boolean;
  query_type: string;
  answer: string;
  data?: any;
  sources?: string[];
  suggestions?: string[];
  timestamp: string;
}

interface QueryCapability {
  description: string;
  examples: string[];
}

interface QueryCapabilities {
  [key: string]: QueryCapability;
}

const GeneralQueriesComponent: React.FC = () => {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<QueryResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [capabilities, setCapabilities] = useState<QueryCapabilities>({});
  const [selectedExample, setSelectedExample] = useState('');
  const [searchScope, setSearchScope] = useState('all');

  useEffect(() => {
    fetchCapabilities();
  }, []);

  const fetchCapabilities = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/query/capabilities');
      const data = await response.json();
      if (data.success) {
        setCapabilities(data.capabilities);
      }
    } catch (error) {
      console.error('Error fetching capabilities:', error);
    }
  };

  const executeQuery = async () => {
    if (!query.trim()) return;

    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/query/general', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: query,
          context: {}
        }),
      });

      const result = await response.json();
      setResults(prevResults => [result, ...prevResults.slice(0, 9)]); // Keep last 10 queries
      setQuery('');
    } catch (error) {
      console.error('Error executing query:', error);
    } finally {
      setLoading(false);
    }
  };

  const executeSmartSearch = async () => {
    if (!query.trim()) return;

    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/query/smart-search', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: query,
          scope: searchScope
        }),
      });

      const result = await response.json();
      setResults(prevResults => [{ 
        ...result, 
        query_type: 'smart_search', 
        answer: `Found ${result.total_results} results across your data`,
        timestamp: result.timestamp 
      }, ...prevResults.slice(0, 9)]);
      setQuery('');
    } catch (error) {
      console.error('Error executing smart search:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleUseExample = (example: string) => {
    setQuery(example);
    setSelectedExample(example);
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      executeQuery();
    }
  };

  const formatQueryType = (type: string) => {
    const typeMap: { [key: string]: { emoji: string; label: string } } = {
      'weather': { emoji: '🌤️', label: 'Weather' },
      'travel': { emoji: '✈️', label: 'Travel' },
      'finance': { emoji: '💰', label: 'Finance' },
      'calendar': { emoji: '📅', label: 'Calendar' },
      'news': { emoji: '📰', label: 'News' },
      'calculation': { emoji: '🔢', label: 'Math' },
      'general_knowledge': { emoji: '🧠', label: 'Knowledge' },
      'smart_search': { emoji: '🔍', label: 'Search' }
    };
    
    return typeMap[type] || { emoji: '💭', label: 'General' };
  };

  return (
    <div className="general-queries-container">
      <div className="queries-header">
        <h2>🤖 General Queries AI</h2>
        <p>Ask anything - weather, travel, finance, calculations, general knowledge, and more!</p>
      </div>

      <div className="query-input-section">
        <div className="query-input-container">
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask me anything... (e.g., 'What's the weather like?', 'Best places to visit in Europe', 'Calculate 15% of 200')"
            className="query-input"
            rows={3}
            disabled={loading}
          />
          <div className="query-buttons">
            <div className="search-options">
              <label>
                Search Scope:
                <select 
                  value={searchScope} 
                  onChange={(e) => setSearchScope(e.target.value)}
                  className="scope-select"
                >
                  <option value="all">All Sources</option>
                  <option value="personal">Personal Data</option>
                  <option value="work">Work Data</option>
                  <option value="external">External Only</option>
                </select>
              </label>
            </div>
            <button 
              onClick={executeQuery} 
              disabled={loading || !query.trim()}
              className="query-btn primary"
            >
              {loading ? 'Processing...' : 'Ask AI'}
            </button>
            <button 
              onClick={executeSmartSearch} 
              disabled={loading || !query.trim()}
              className="query-btn secondary"
            >
              Smart Search
            </button>
          </div>
        </div>
      </div>

      {results.length > 0 && (
        <div className="results-section">
          <h3>📋 Recent Queries</h3>
          {results.map((result, index) => {
            const typeInfo = formatQueryType(result.query_type);
            return (
              <div key={index} className="result-card">
                <div className="result-header">
                  <span className="query-type">
                    {typeInfo.emoji} {typeInfo.label}
                  </span>
                  <span className="timestamp">
                    {new Date(result.timestamp).toLocaleTimeString()}
                  </span>
                </div>
                
                <div className="result-answer">
                  {result.answer}
                </div>

                {result.data && result.query_type === 'weather' && (
                  <div className="weather-data">
                    <div className="weather-current">
                      <span className="temp">{result.data.temperature}°F</span>
                      <span className="condition">{result.data.condition.replace('_', ' ')}</span>
                    </div>
                    <div className="weather-forecast">
                      {result.data.forecast?.map((day: any, i: number) => (
                        <div key={i} className="forecast-day">
                          <span>{day.day}</span>
                          <span>{day.high}°/{day.low}°</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {result.data && result.query_type === 'finance' && (
                  <div className="finance-data">
                    <div className="market-summary">
                      {Object.entries(result.data.market_summary || {}).map(([key, value]: [string, any]) => (
                        <div key={key} className="market-item">
                          <span className="market-name">{key.toUpperCase()}</span>
                          <span className="market-value">{value.value}</span>
                          <span className={`market-change ${value.change.startsWith('+') ? 'positive' : 'negative'}`}>
                            {value.change}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {result.data && result.query_type === 'smart_search' && result.data.results && (
                  <div className="search-results">
                    {result.data.results.slice(0, 3).map((item: any, i: number) => (
                      <div key={i} className="search-item">
                        <span className="search-type">{item.type}</span>
                        <span className="search-title">{item.title}</span>
                        <span className="search-relevance">Relevance: {Math.round(item.relevance * 100)}%</span>
                      </div>
                    ))}
                  </div>
                )}

                {result.suggestions && result.suggestions.length > 0 && (
                  <div className="suggestions">
                    <strong>Suggestions:</strong>
                    <ul>
                      {result.suggestions.map((suggestion, i) => (
                        <li key={i}>{suggestion}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {result.sources && result.sources.length > 0 && (
                  <div className="sources">
                    <strong>Sources:</strong> {result.sources.join(', ')}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}

      <div className="capabilities-section">
        <h3>🎯 What can I help you with?</h3>
        <div className="capabilities-grid">
          {Object.entries(capabilities).map(([type, capability]) => {
            const typeInfo = formatQueryType(type);
            return (
              <div key={type} className="capability-card">
                <div className="capability-header">
                  <span className="capability-icon">{typeInfo.emoji}</span>
                  <span className="capability-title">{typeInfo.label}</span>
                </div>
                <p className="capability-description">{capability.description}</p>
                <div className="capability-examples">
                  <strong>Try these:</strong>
                  {capability.examples.map((example, i) => (
                    <button
                      key={i}
                      onClick={() => handleUseExample(example)}
                      className={`example-btn ${selectedExample === example ? 'selected' : ''}`}
                    >
                      "{example}"
                    </button>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      <div className="features-section">
        <h3>✨ AI Query Features</h3>
        <div className="features-list">
          <div className="feature-item">
            <span className="feature-icon">🌍</span>
            <span>Multi-language support (6 languages)</span>
          </div>
          <div className="feature-item">
            <span className="feature-icon">🔗</span>
            <span>Cross-platform data integration</span>
          </div>
          <div className="feature-item">
            <span className="feature-icon">⚡</span>
            <span>Real-time information processing</span>
          </div>
          <div className="feature-item">
            <span className="feature-icon">🎯</span>
            <span>Context-aware responses</span>
          </div>
          <div className="feature-item">
            <span className="feature-icon">🔍</span>
            <span>Intelligent search across all your data</span>
          </div>
          <div className="feature-item">
            <span className="feature-icon">📊</span>
            <span>Structured data visualization</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default GeneralQueriesComponent;
