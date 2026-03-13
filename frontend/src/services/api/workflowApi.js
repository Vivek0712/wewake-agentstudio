import { API_BASE_URL } from '../../utils/constants/api';

class WorkflowAPI {
  constructor() {
    this.baseURL = API_BASE_URL;
  }

  // Get user ID from sessionStorage (session-based, cleared on browser close or sign out)
  getUserId() {
    try {
      const userInfo = sessionStorage.getItem('wewake_user_info');
      if (userInfo) {
        const parsedInfo = JSON.parse(userInfo);
        return parsedInfo.user_id;
      }
      // No user ID - user needs to complete the user info modal
      return null;
    } catch (error) {
      console.error('Error parsing user info:', error);
      return null;
    }
  }

  // Get authentication token from localStorage (deprecated in MVP)
  getToken() {
    // MVP mode: no tokens needed
    return null;
  }

  // Set authentication token (compatible with AuthContext)
  setToken(token) {
    // This method is now deprecated - tokens should be managed by AuthContext
    console.warn('workflowAPI.setToken is deprecated. Use AuthContext instead.');
  }

  // Remove authentication token (compatible with AuthContext)
  removeToken() {
    localStorage.removeItem('authTokens');
  }

  // Make API calls (MVP mode - no authentication required)
  async apiCall(endpoint, options = {}) {
    const userId = this.getUserId();
    
    // Check if user_id is available
    if (!userId) {
      console.error('No user_id found in localStorage. User needs to complete user info modal.');
      throw new Error('User not authenticated. Please refresh the page.');
    }
    
    let url = `${this.baseURL}${endpoint}`;
    
    // For MVP: Add user_id as query parameter for GET requests
    if (!options.method || options.method === 'GET') {
      const separator = endpoint.includes('?') ? '&' : '?';
      url = `${url}${separator}user_id=${userId}`;
      console.log('[WorkflowAPI] GET request URL:', url);
    }
    
    const defaultHeaders = {
      'Content-Type': 'application/json',
    };

    // For MVP: Add user_id to request body for POST/PUT requests
    let body = options.body;
    if (body && (options.method === 'POST' || options.method === 'PUT')) {
      try {
        const bodyData = JSON.parse(body);
        bodyData.user_id = userId;
        body = JSON.stringify(bodyData);
      } catch (e) {
        // If body parsing fails, leave it as is
        console.warn('Could not parse body to add user_id:', e);
      }
    }

    const config = {
      ...options,
      body,
      headers: {
        ...defaultHeaders,
        ...(options.headers || {}),
      },
    };

    try {
      const response = await fetch(url, config);
      
      // Read response text first (can only be read once)
      const responseText = await response.text();
      
      if (!response.ok) {
        let errorMessage = `HTTP ${response.status}: ${response.statusText}`;
        try {
          if (responseText && responseText.trim()) {
            const errorData = JSON.parse(responseText);
            errorMessage = errorData.error || errorData.message || errorMessage;
          }
        } catch (e) {
          // Use default error message if JSON parsing fails
          console.warn('[WorkflowAPI] Could not parse error response:', e);
        }
        console.error('[WorkflowAPI] Error response:', response.status, errorMessage);
        throw new Error(errorMessage);
      }

      // Parse JSON response
      let data;
      try {
        if (!responseText || !responseText.trim()) {
          throw new Error('Empty response from server');
        }
        data = JSON.parse(responseText);
        console.log('[WorkflowAPI] Success response:', data);
      } catch (e) {
        console.error('[WorkflowAPI] JSON parse error:', e);
        console.error('[WorkflowAPI] Response text:', responseText);
        throw new Error(`Invalid JSON response: ${e.message}`);
      }
      
      return data;
    } catch (error) {
      console.error('API call failed:', error);
      throw error;
    }
  }

  // Test API connection (MVP mode)
  async testAuth() {
    try {
      const userId = this.getUserId();
      
      // Test API by calling the health check endpoint
      const response = await fetch(`${this.baseURL}/`);
      const data = await response.json();
      
      return {
        success: true,
        mode: data.mode || 'unknown',
        user_id: userId,
        timestamp: new Date().toISOString()
      };
    } catch (error) {
      return {
        success: false,
        error: error.message,
        timestamp: new Date().toISOString()
      };
    }
  }

  // Get all workflows for the authenticated user
  async getWorkflows() {
    return this.apiCall('/api/workflows');
  }

  // Create a new workflow
  async createWorkflow(workflowData) {
    return this.apiCall('/api/workflows', {
      method: 'POST',
      body: JSON.stringify(workflowData),
    });
  }

  // Get a specific workflow by ID
  async getWorkflow(workflowId) {
    return this.apiCall(`/api/workflows/${workflowId}`);
  }

  // Update an existing workflow
  async updateWorkflow(workflowId, workflowData) {
    return this.apiCall(`/api/workflows/${workflowId}`, {
      method: 'PUT',
      body: JSON.stringify(workflowData),
    });
  }

  // Delete a workflow
  async deleteWorkflow(workflowId) {
    return this.apiCall(`/api/workflows/${workflowId}`, {
      method: 'DELETE',
    });
  }

  // Duplicate a workflow
  async duplicateWorkflow(workflowId, newName) {
    return this.apiCall(`/api/workflows/${workflowId}/duplicate`, {
      method: 'POST',
      body: JSON.stringify({ name: newName }),
    });
  }

  // Get public marketplace workflows
  async getMarketplaceWorkflows() {
    return this.apiCall('/api/marketplace/workflows');
  }

  // Install a workflow from marketplace
  async installWorkflow(workflowId) {
    return this.apiCall(`/api/marketplace/workflows/${workflowId}/install`, {
      method: 'POST',
    });
  }

  // Search workflows
  async searchWorkflows(query, filters = {}) {
    const queryParams = new URLSearchParams({
      q: query,
      ...filters,
    });
    
    return this.apiCall(`/api/workflows/search?${queryParams}`);
  }

  // Export workflow to ZIP (MVP mode)
  async exportWorkflow(workflowId) {
    const userId = this.getUserId();
    const url = `${this.baseURL}/api/agents/workflows/${workflowId}/export?user_id=${userId}`;
    
    const headers = {
      'Content-Type': 'application/json',
    };

    const response = await fetch(url, { headers });
    
    if (!response.ok) {
      // Try to parse error message from JSON response
      try {
        const errorData = await response.json();
        const errorMessage = errorData.message || errorData.error || `Export failed: ${response.statusText}`;
        throw new Error(errorMessage);
      } catch (jsonError) {
        // If JSON parsing fails, use status text with more context
        console.warn('Failed to parse error response as JSON:', jsonError);
        throw new Error(`Export failed: ${response.statusText} (Status: ${response.status})`);
      }
    }
    
    return response.blob();
  }

  // Import workflow from file (MVP mode)
  async importWorkflow(file) {
    const userId = this.getUserId();
    const formData = new FormData();
    formData.append('file', file);
    formData.append('user_id', userId);

    const response = await fetch(`${this.baseURL}/api/workflows/import`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Import failed: ${response.statusText}`);
    }

    return response.json();
  }

  // Get workflow execution history
  async getWorkflowExecutions(workflowId) {
    return this.apiCall(`/api/workflows/${workflowId}/executions`);
  }

  // Execute a workflow
  async executeWorkflow(workflowId, inputs = {}) {
    return this.apiCall(`/api/workflows/${workflowId}/execute`, {
      method: 'POST',
      body: JSON.stringify({ inputs }),
    });
  }

  // Get execution status
  async getExecutionStatus(executionId) {
    return this.apiCall(`/api/executions/${executionId}`);
  }

  // Cancel execution
  async cancelExecution(executionId) {
    return this.apiCall(`/api/executions/${executionId}/cancel`, {
      method: 'POST',
    });
  }

  // Publish a workflow to marketplace
  async publishWorkflow(workflowId, publishData) {
    // Endpoint provided by dashboard routes: POST /api/workflows/:id/publish
    return this.apiCall(`/api/workflows/${workflowId}/publish`, {
      method: 'POST',
      body: JSON.stringify(publishData),
    });
  }

  // Create a private version from a published workflow
  async createPrivateVersion(workflowId) {
    // Endpoint: POST /api/workflows/:id/create-private
    return this.apiCall(`/api/workflows/${workflowId}/create-private`, {
      method: 'POST',
    });
  }

  // Get workflow versions (published/private variants)
  async getWorkflowVersions(workflowId) {
    return this.apiCall(`/api/workflows/${workflowId}/versions`);
  }
}

// Create and export a singleton instance
const workflowAPI = new WorkflowAPI();
export default workflowAPI; 