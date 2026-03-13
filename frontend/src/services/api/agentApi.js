import { API_BASE_URL } from '../../utils/constants/api';

class AgentApi {
  constructor() {
    this.baseUrl = `${API_BASE_URL}/api/agents`;
  }

  // Get user ID from sessionStorage (session-based, cleared on browser close or sign out)
  getUserId() {
    try {
      const userInfo = sessionStorage.getItem('wewake_user_info');
      if (userInfo) {
        const parsedInfo = JSON.parse(userInfo);
        return parsedInfo.user_id;
      }
      return 'anonymous';
    } catch (error) {
      console.error('Error parsing user info:', error);
      return 'anonymous';
    }
  }

  async _makeRequest(endpoint, options = {}) {
    const userId = this.getUserId();
    let fullUrl = `${this.baseUrl}${endpoint}`;
    
    // For MVP: Add user_id as query parameter for GET requests
    if (!options.method || options.method === 'GET') {
      const separator = endpoint.includes('?') ? '&' : '?';
      fullUrl = `${fullUrl}${separator}user_id=${userId}`;
    }
    
    // For MVP: Add user_id to request body for POST/PUT requests
    let body = options.body;
    if (body && (options.method === 'POST' || options.method === 'PUT')) {
      try {
        const bodyData = JSON.parse(body);
        bodyData.user_id = userId;
        body = JSON.stringify(bodyData);
      } catch (e) {
        console.warn('Could not parse body to add user_id:', e);
      }
    }
    
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers
      },
      ...options,
      body
    };

    try {
      const response = await fetch(fullUrl, config);
      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.message || data.error || `HTTP error! status: ${response.status}`);
      }
      
      return data;
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  }

  // Create a new agent
  async createAgent(agentData) {
    return this._makeRequest('', {
      method: 'POST',
      body: JSON.stringify(agentData)
    });
  }

  // Update an existing agent
  async updateAgent(agentId, agentData) {
    return this._makeRequest(`/${agentId}`, {
      method: 'PUT',
      body: JSON.stringify(agentData)
    });
  }

  // Get agent by ID
  async getAgent(agentId) {
    return this._makeRequest(`/${agentId}`);
  }

  // List all agents for the user
  async listAgents(status = null) {
    const params = status ? `?status=${status}` : '';
    return this._makeRequest(params);
  }

  // Delete an agent
  async deleteAgent(agentId) {
    return this._makeRequest(`/${agentId}`, {
      method: 'DELETE'
    });
  }

  // Validate agent configuration
  async validateAgent(agentId) {
    return this._makeRequest(`/${agentId}/validate`, {
      method: 'POST'
    });
  }

  // Generate code files for the agent
  async generateCode(agentId) {
    return this._makeRequest(`/${agentId}/generate-code`, {
      method: 'POST'
    });
  }

  // Deploy agent to specified target
  async deployAgent(agentId, deploymentTarget) {
    return this._makeRequest(`/${agentId}/deploy`, {
      method: 'POST',
      body: JSON.stringify({ deployment_target: deploymentTarget })
    });
  }

  async saveDraft(data) {
    return this._makeRequest('/save-draft', {
      method: 'POST',
      body: JSON.stringify(data)
    });
  }

  async getBuilderState(workflowId) {
    return this._makeRequest(`/${workflowId}/builder-state`);
  }

  async updateBuilderState(workflowId, builderState) {
    return this._makeRequest(`/${workflowId}/builder-state`, {
      method: 'PUT',
      body: JSON.stringify({ builderState })
    });
  }

  async updateWorkflowStatus(workflowId, status) {
    return this._makeRequest(`/api/workflows/${workflowId}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status })
    });
  }

  async completeAgent(agentId) {
    return this._makeRequest(`/${agentId}/complete`, {
      method: 'POST'
    });
  }

  async downloadCode(agentId) {
    return this._makeRequest(`/${agentId}/download`);
  }

  // Download complete workflow code (ZIP contents as code files mapping)
  async downloadWorkflow(workflowId) {
    // This endpoint lives at /api/agents/workflows/:id/export (now matches baseUrl)
    const userId = this.getUserId();
    return this._makeRequest(`/workflows/${workflowId}/export`, {
      method: 'GET'
    });
  }

  async healthCheck() {
    return this._makeRequest('/health');
  }

  // --- Tools Library ---
  async listLibraryTools() {
    return this._makeRequest('/library/tools');
  }

  async createLibraryTool(tool) {
    return this._makeRequest('/library/tools', {
      method: 'POST',
      body: JSON.stringify(tool)
    });
  }

  async updateLibraryTool(toolId, updates) {
    return this._makeRequest(`/library/tools/${toolId}`, {
      method: 'PUT',
      body: JSON.stringify(updates)
    });
  }

  async deleteLibraryTool(toolId) {
    return this._makeRequest(`/library/tools/${toolId}`, {
      method: 'DELETE'
    });
  }
}

const agentApi = new AgentApi();

export default agentApi; 