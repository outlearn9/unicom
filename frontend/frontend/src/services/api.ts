import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Response Interfaces
export interface HelloWorldResponse {
  message: string;
  status: string;
}

export interface AIResponse {
  response: string;
  model_used: string;
  timestamp: string;
}

export interface BrowserSessionResponse {
  session_id: string;
  message: string;
}

export interface EmailResponse {
  status: string;
  message: string;
  email_id?: string;
}

export interface CalendarEvent {
  id: string;
  title: string;
  start: string;
  end: string;
  attendees?: string[];
}

export interface CalendarResponse {
  events: CalendarEvent[];
  total_count: number;
}

export interface AssistantResponse {
  response: string;
  timestamp: string;
  conversation_id: string;
}

export interface MCPProvider {
  id: string;
  name: string;
  type: string;
  status: string;
  capabilities: string[];
  version: string;
}

export interface MCPConnection {
  id: string;
  provider_id: string;
  status: string;
  connected_at: string;
  config: any;
}

export interface MCPConnectionResponse {
  connection_id: string;
  status: string;
  message: string;
}

export interface MCPExecutionResponse {
  success: boolean;
  action: string;
  result: string;
  timestamp: string;
  execution_id: string;
}

export interface HealthResponse {
  status: string;
  timestamp: string;
  services: {
    ai: string;
    browser: string;
    email: string;
    calendar: string;
    assistant: string;
  };
}

export const apiService = {
  // Basic endpoints
  getHelloWorld: async (): Promise<HelloWorldResponse> => {
    const response = await apiClient.get<HelloWorldResponse>('/hello');
    return response.data;
  },

  getHealth: async (): Promise<HealthResponse> => {
    const response = await apiClient.get<HealthResponse>('/health');
    return response.data;
  },

  // AI endpoints
  generateAI: async (prompt: string): Promise<AIResponse> => {
    const response = await apiClient.post<AIResponse>('/ai/generate', { prompt });
    return response.data;
  },

  getAIModels: async (): Promise<any> => {
    const response = await apiClient.get('/ai/models');
    return response.data;
  },

  getAISafetyStatus: async (): Promise<any> => {
    const response = await apiClient.get('/ai/safety-status');
    return response.data;
  },

  getAIProviderStatus: async (): Promise<any> => {
    const response = await apiClient.get('/ai/provider-status');
    return response.data;
  },

  // Browser endpoints
  createBrowserSession: async (): Promise<BrowserSessionResponse> => {
    const response = await apiClient.post<BrowserSessionResponse>('/browser/session');
    return response.data;
  },

  getBrowserSessions: async (): Promise<any> => {
    const response = await apiClient.get('/browser/sessions');
    return response.data;
  },

  // Email endpoints
  sendEmail: async (emailData: { to: string; subject: string; body: string }): Promise<EmailResponse> => {
    const response = await apiClient.post<EmailResponse>('/email/send', emailData);
    return response.data;
  },

  getEmails: async (): Promise<any> => {
    const response = await apiClient.get('/email/inbox');
    return response.data;
  },

  // Calendar endpoints
  getCalendarEvents: async (): Promise<CalendarResponse> => {
    const response = await apiClient.get<CalendarResponse>('/calendar/events');
    return response.data;
  },

  createCalendarEvent: async (eventData: { title: string; start: string; end: string; attendees?: string[] }): Promise<any> => {
    const response = await apiClient.post('/calendar/events', eventData);
    return response.data;
  },

  // Assistant endpoints
  chatWithAssistant: async (message: string): Promise<AssistantResponse> => {
    const response = await apiClient.post<AssistantResponse>('/assistant/chat', { message });
    return response.data;
  },

  // MCP endpoints
  getMCPProviders: async (): Promise<{ providers: MCPProvider[] }> => {
    const response = await apiClient.get<{ providers: MCPProvider[] }>('/mcp/providers');
    return response.data;
  },

  connectMCPProvider: async (providerData: { 
    provider_id: string; 
    api_key?: string; 
    config?: any 
  }): Promise<MCPConnectionResponse> => {
    const response = await apiClient.post<MCPConnectionResponse>('/mcp/connect', providerData);
    return response.data;
  },

  getMCPConnections: async (): Promise<{ connections: MCPConnection[] }> => {
    const response = await apiClient.get<{ connections: MCPConnection[] }>('/mcp/connections');
    return response.data;
  },

  executeMCPCommand: async (commandData: {
    connection_id: string;
    action: string;
    parameters?: any;
  }): Promise<MCPExecutionResponse> => {
    const response = await apiClient.post<MCPExecutionResponse>('/mcp/execute', commandData);
    return response.data;
  },

  disconnectMCPProvider: async (connectionId: string): Promise<any> => {
    const response = await apiClient.delete(`/mcp/connections/${connectionId}`);
    return response.data;
  },
};

// Export individual functions for direct import
export const generateAIResponse = async (data: { prompt: string; model?: string }) => {
  const response = await apiClient.post('/ai/generate', data);
  return response.data;
};

export const getAIModels = async () => {
  const response = await apiClient.get('/ai/models');
  return response.data;
};

export const getAISafetyStatus = async () => {
  const response = await apiClient.get('/ai/safety-status');
  return response.data;
};

export const getAIProviderStatus = async () => {
  const response = await apiClient.get('/ai/provider-status');
  return response.data;
};

export const getAIProviders = async () => {
  const response = await apiClient.get('/ai/providers');
  return response.data;
};

export const configureAIFallback = async (fallbackOrder: string[]) => {
  const response = await apiClient.post('/ai/configure-fallback', { fallback_order: fallbackOrder });
  return response.data;
};

export default apiService;
