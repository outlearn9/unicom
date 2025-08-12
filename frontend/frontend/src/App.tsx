import React, { useState } from 'react';
import './App.css';
import HelloWorld from './components/HelloWorld';
import AIComponent from './components/AIComponent';
import BrowserComponent from './components/BrowserComponent';
import EmailComponent from './components/EmailComponent';
import CalendarComponent from './components/CalendarComponent';
import AssistantComponent from './components/AssistantComponent';
import HealthComponent from './components/HealthComponent';
import MCPComponent from './components/MCPComponent';
import AIProviderConfig from './components/AIProviderConfig';
import PersonalizationDashboard from './components/PersonalizationDashboard';
import IdentityCloningDashboard from './components/IdentityCloningDashboard';
import HeadlessBrowserDashboard from './components/HeadlessBrowserDashboard';
import GeneralQueriesComponent from './components/GeneralQueriesComponent';

function App() {
  const [activeTab, setActiveTab] = useState('hello');

  const tabs = [
    { id: 'hello', name: 'Hello World', component: <HelloWorld /> },
    { id: 'health', name: 'Health Check', component: <HealthComponent /> },
    { id: 'mcp', name: 'MCP Protocol', component: <MCPComponent /> },
    { id: 'ai', name: 'AI Service', component: <AIComponent /> },
    { id: 'ai-config', name: 'AI Config', component: <AIProviderConfig /> },
    { id: 'queries', name: '🤖 General Queries AI', component: <GeneralQueriesComponent /> },
    { id: 'personalization', name: 'Personalization', component: <PersonalizationDashboard /> },
    { id: 'identity-cloning', name: 'Identity Cloning', component: <IdentityCloningDashboard /> },
    { id: 'headless-browser', name: 'Browser Automation', component: <HeadlessBrowserDashboard /> },
    { id: 'browser', name: 'Browser', component: <BrowserComponent /> },
    { id: 'email', name: 'Email', component: <EmailComponent /> },
    { id: 'calendar', name: 'Calendar', component: <CalendarComponent /> },
    { id: 'assistant', name: 'Assistant', component: <AssistantComponent /> }
  ];

  return (
    <div className="App">
      <header className="App-header">
        <div className="App-logo-placeholder">🚀</div>
        <h1>UniComm Hub - Full Stack Testing</h1>
        <p>Testing all backend components and frontend interactions</p>
      </header>

      <nav className="tab-navigation">
        {tabs.map(tab => (
          <button
            key={tab.id}
            className={`tab-button ${activeTab === tab.id ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.id)}
          >
            {tab.name}
          </button>
        ))}
      </nav>

      <main className="main-content">
        {tabs.find(tab => tab.id === activeTab)?.component}
      </main>

      <footer className="app-footer">
        <p>Backend: http://localhost:8000 | Frontend: http://localhost:3000</p>
      </footer>
    </div>
  );
}

export default App;
