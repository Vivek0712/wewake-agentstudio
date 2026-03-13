import workflowAPI from './api/workflowApi';

class WorkflowService {
  // List workflows with optional status filter
  async listWorkflows(statusFilter = null) {
    try {
      const params = statusFilter ? `?status=${statusFilter}` : '';
      console.log('[WorkflowService] Fetching workflows with params:', params);
      const response = await workflowAPI.apiCall(`/api/workflows${params}`);
      console.log('[WorkflowService] Workflows response:', response);
      
      return {
        success: true,
        workflows: response.workflows || [],
        count: response.count || 0
      };
    } catch (error) {
      console.error('[WorkflowService] Error fetching workflows:', error);
      return {
        success: false,
        error: error.message || 'Failed to fetch workflows'
      };
    }
  }

  // Create a new workflow
  async createWorkflow(workflowData) {
    try {
      const response = await workflowAPI.apiCall('/api/workflows', {
        method: 'POST',
        body: JSON.stringify(workflowData)
      });
      
      return {
        success: true,
        workflow: response.workflow
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to create workflow'
      };
    }
  }

  // Get a specific workflow
  async getWorkflow(workflowId) {
    try {
      const response = await workflowAPI.apiCall(`/api/workflows/${workflowId}`);
      
      return {
        success: true,
        workflow: response.workflow
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to fetch workflow'
      };
    }
  }

  // Update a workflow
  async updateWorkflow(workflowId, updates) {
    try {
      const response = await workflowAPI.apiCall(`/api/workflows/${workflowId}`, {
        method: 'PUT',
        body: JSON.stringify(updates)
      });
      
      return {
        success: true,
        workflow: response.workflow
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to update workflow'
      };
    }
  }

  // Delete a workflow
  async deleteWorkflow(workflowId) {
    try {
      await workflowAPI.apiCall(`/api/workflows/${workflowId}`, {
        method: 'DELETE'
      });
      
      return {
        success: true
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to delete workflow'
      };
    }
  }

  // Duplicate a workflow
  async duplicateWorkflow(workflowId, newName = null) {
    try {
      const response = await workflowAPI.apiCall(`/api/workflows/${workflowId}/duplicate`, {
        method: 'POST',
        body: JSON.stringify({ name: newName })
      });
      
      return {
        success: true,
        workflow: response.workflow
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to duplicate workflow'
      };
    }
  }

  // Search workflows
  async searchWorkflows(query, filters = {}) {
    try {
      const response = await workflowAPI.searchWorkflows(query, filters);
      
      return {
        success: true,
        workflows: response.workflows || [],
        count: response.count || 0
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to search workflows'
      };
    }
  }

  // Export workflow (return blob for caller to handle)
  async exportWorkflow(workflowId) {
    try {
      const blob = await workflowAPI.exportWorkflow(workflowId);
      return blob; // Return blob directly for caller to handle
    } catch (error) {
      throw error; // Let caller handle the error
    }
  }

  // Import workflow
  async importWorkflow(file) {
    try {
      const response = await workflowAPI.importWorkflow(file);
      
      return {
        success: true,
        workflow: response.workflow,
        message: response.message || 'Workflow imported successfully'
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to import workflow'
      };
    }
  }

  // Get workflow execution history
  async getWorkflowExecutions(workflowId) {
    try {
      const response = await workflowAPI.getWorkflowExecutions(workflowId);
      
      return {
        success: true,
        executions: response.executions || []
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to fetch workflow executions'
      };
    }
  }

  // Publish workflow to marketplace
  async publishWorkflow(workflowId, publishData) {
    try {
      const response = await workflowAPI.publishWorkflow(workflowId, publishData);
      return {
        success: true,
        message: response?.message || 'Workflow published successfully',
        published_workflow_id: response?.published_workflow_id || response?.id
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to publish workflow'
      };
    }
  }

  // Publish workflow and individual agents to Library (private with full configs)
  async publishToLibrary(workflowId) {
    try {
      const response = await workflowAPI.apiCall(`/api/workflows/${workflowId}/publish-library`, {
        method: 'POST',
        // Send an empty body so workflowAPI can inject user_id for the backend
        body: JSON.stringify({})
      });
      return {
        success: true,
        message: response?.message || 'Published to library successfully',
        item_id: response?.item_id,
        item_type: response?.item_type || 'workflow'
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to publish to library'
      };
    }
  }

  // Publish workflow and individual agents to Marketplace (public with sanitized configs)
  async publishToMarketplace(workflowId, publishData) {
    try {
      const response = await workflowAPI.apiCall(`/api/agents/workflows/${workflowId}/publish-marketplace`, {
        method: 'POST',
        // Ensure we always send a JSON body so workflowAPI can inject user_id
        body: JSON.stringify(publishData || {})
      });
      return {
        success: true,
        message: response?.message || 'Published to marketplace successfully',
        marketplace_workflow_id: response?.marketplace_workflow_id,
        marketplace_agent_ids: response?.marketplace_agent_ids || []
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to publish to marketplace'
      };
    }
  }

  // Create private version from published
  async createPrivateVersion(workflowId) {
    try {
      const response = await workflowAPI.createPrivateVersion(workflowId);
      return {
        success: true,
        private_workflow_id: response?.private_workflow_id || response?.id,
        message: response?.message || 'Private version created'
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to create private version'
      };
    }
  }

  // Get workflow versions
  async getWorkflowVersions(workflowId) {
    try {
      const response = await workflowAPI.getWorkflowVersions(workflowId);
      return {
        success: true,
        versions: response?.versions || []
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to fetch workflow versions'
      };
    }
  }

  // Execute a workflow
  async executeWorkflow(workflowId, inputs = {}) {
    try {
      const response = await workflowAPI.executeWorkflow(workflowId, inputs);
      
      return {
        success: true,
        execution: response.execution,
        message: response.message || 'Workflow execution started'
      };
    } catch (error) {
      return {
        success: false,
        error: error.message || 'Failed to execute workflow'
      };
    }
  }

  // Admin: reset workflows and stats tables (DESTRUCTIVE; dev only)
  async adminResetWorkflows() {
    try {
      const token = workflowAPI.getToken();
      const url = `${workflowAPI.baseURL}/api/admin/reset-workflows`;
      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
          'X-Reset-Confirm': 'true'
        }
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data?.error || 'Reset failed');
      }
      return { success: true, details: data };
    } catch (error) {
      return { success: false, error: error.message || 'Reset failed' };
    }
  }
}

const workflowService = new WorkflowService();
export default workflowService; 