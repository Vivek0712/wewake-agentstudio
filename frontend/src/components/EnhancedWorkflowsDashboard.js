import React, { useState, useEffect, useCallback } from 'react';
import Button from './ui/Button';
import Card from './ui/Card';
import Modal from './ui/Modal';
import InformativeActionModal from './ui/InformativeActionModal';
import workflowService from '../services/workflowService';
import { useAuth } from '../contexts/AuthContext';
import { getFlowTypeIcon, getFlowTypeDisplayText, getStatusIcon, getStatusColor, formatDate } from '../utils/helpers/workflowHelpers';
import WorkflowDetailsModal from './workflows/WorkflowDetailsModal';

// Enhanced Workflow Card Component
function EnhancedWorkflowCard({ workflow, onEdit, onDuplicate, onDelete, onPublish, onCreatePrivate, onViewVersions, onViewDetails }) {
  const [showMenu, setShowMenu] = useState(false);
  const [showVersionsModal, setShowVersionsModal] = useState(false);
  const [versions, setVersions] = useState(null);
  const [isLoadingVersions, setIsLoadingVersions] = useState(false);
  // Use explicit type from workflow creation response - no computed logic
  const effectiveType = workflow.type || 'single_agent';

  const handleEdit = () => {
    setShowMenu(false);
    onEdit(workflow);
  };

  const handleDuplicate = () => {
    setShowMenu(false);
    onDuplicate(workflow);
  };

  const handleDelete = () => {
    setShowMenu(false);
    onDelete(workflow);
  };

  const handlePublish = () => {
    setShowMenu(false);
    onPublish(workflow);
  };

  const handleCreatePrivate = () => {
    setShowMenu(false);
    onCreatePrivate(workflow);
  };

  const handleViewVersions = async () => {
    setShowMenu(false);
    setIsLoadingVersions(true);
    setShowVersionsModal(true);

    try {
      const response = await fetch(`/api/workflows/${workflow.workflow_id}/versions`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('accessToken')}`
        }
      });

      const result = await response.json();
      if (result.success) {
        setVersions(result.versions);
      }
    } catch (error) {
      console.error('Error loading versions:', error);
    } finally {
      setIsLoadingVersions(false);
    }
  };

  const getStatusBadge = (status) => {
    const statusConfig = {
      draft: { color: 'bg-yellow-900/20 text-yellow-400 border-yellow-600', icon: '📝', text: 'Draft' },
      private: { color: 'bg-blue-900/20 text-blue-400 border-blue-600', icon: '🔒', text: 'Private' },
      published: { color: 'bg-green-900/20 text-green-400 border-green-600', icon: '🌟', text: 'Published' },
      archived: { color: 'bg-gray-900/20 text-gray-300 border-gray-600', icon: '🗃️', text: 'Archived' }
    };

    const config = statusConfig[status] || statusConfig.draft;
    return (
      <span className={`px-2 py-1 text-xs font-medium rounded-full border ${config.color}`}>
        {config.icon} {config.text}
      </span>
    );
  };

  return (
    <>
      <div className="bg-gray-800 rounded-xl border border-gray-700 shadow-sm hover:shadow-md transition-all duration-300 group">
        {/* Card Header */}
        <div className="p-6 border-b border-gray-700">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <div className="flex items-center space-x-2 mb-2">
                <span className="text-2xl">{getFlowTypeIcon(workflow.configuration?.flowType)}</span>
                <h3 className="text-lg font-semibold text-white group-hover:text-cyan-400 transition-colors">
                  {workflow.name}
                </h3>
                {/* badges moved to footer */}
              </div>
              {workflow.description && (
                <p className="text-gray-300 text-sm line-clamp-2 mb-2">
                  {workflow.description}
                </p>
              )}
              <div className="flex items-center justify-between">
                <div className="text-xs text-gray-500">
                  {workflow.updated_at ? new Date(workflow.updated_at).toLocaleDateString() : 'Recently'}
                </div>
              </div>
            </div>
            
            {/* Menu Button */}
            <div className="relative">
              <button
                onClick={() => setShowMenu(!showMenu)}
                className="p-2 rounded-lg hover:bg-gray-700 transition-colors"
              >
                <svg className="w-5 h-5 text-gray-400" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M10 6a2 2 0 110-4 2 2 0 010 4zM10 12a2 2 0 110-4 2 2 0 010 4zM10 18a2 2 0 110-4 2 2 0 010 4z" />
                </svg>
              </button>
              
              {/* Enhanced Dropdown Menu */}
              {showMenu && (
                <div className="absolute right-0 top-full mt-1 w-56 bg-gray-800 rounded-lg shadow-lg border border-gray-700 py-1 z-10">
                  {/* View Details */}
                  <button
                    onClick={() => { setShowMenu(false); onViewDetails && onViewDetails(workflow); }}
                    className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                  >
                    <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                    </svg>
                    View Details
                  </button>
                  {/* Edit - for drafts and private */}
                  {(workflow.status === 'draft' || workflow.status === 'private') && (
                    <button
                      onClick={handleEdit}
                      className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                    >
                      <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                      </svg>
                      Continue Editing
                    </button>
                  )}
                  
                  {/* Continue Editing - for published */}
                  {workflow.status === 'published' && (
                    <button
                      onClick={handleEdit}
                      className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                    >
                      <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                      </svg>
                      Continue Editing
                    </button>
                  )}

                  {/* Publish - for private workflows only (not draft) */}
                  {workflow.status === 'private' && (
                    <button
                      onClick={handlePublish}
                      className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                    >
                      <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M9 19l3 3m0 0l3-3m-3 3V10" />
                      </svg>
                      Publish to Marketplace
                    </button>
                  )}

                  {/* Create Private Version - for published workflows */}
                  {workflow.status === 'published' && (
                    <button
                      onClick={handleCreatePrivate}
                      className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                    >
                      <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
                      </svg>
                      Create Private Copy
                    </button>
                  )}

                  {/* View Versions */}
                  <button
                    onClick={handleViewVersions}
                    className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                  >
                    <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                    View Versions
                  </button>

                  {/* Duplicate */}
                  <button
                    onClick={handleDuplicate}
                    className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                  >
                    <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                    Duplicate
                  </button>

                  {/* Archive / Unarchive */}
                  <button
                    onClick={handleDelete}
                    className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                  >
                    <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 7a2 2 0 012-2h14a2 2 0 012 2v1H3V7zm0 3h18v7a2 2 0 01-2 2H5a2 2 0 01-2-2v-7z" />
                    </svg>
                    {workflow.status === 'archived' ? 'Unarchive' : 'Archive'}
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Footer with pills */}
      <div className="px-6 pb-6">
        <div className="flex items-center gap-2">
          {getStatusBadge(workflow.status)}
          <span className={`px-2 py-1 text-xs font-medium rounded-full border ${effectiveType === 'multi_agent' ? 'border-cyan-600 text-cyan-300 bg-cyan-900/20' : 'border-purple-600 text-purple-300 bg-purple-900/20'}`}>
            {effectiveType === 'multi_agent' ? 'Multi Agent' : 'Single Agent'}
          </span>
        </div>
      </div>

      {/* Versions Modal */}
      <Modal
        isOpen={showVersionsModal}
        onClose={() => setShowVersionsModal(false)}
        title="Workflow Versions"
      >
        <div className="space-y-4">
          {isLoadingVersions ? (
            <div className="flex items-center justify-center py-8">
              <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-cyan-500"></div>
            </div>
          ) : versions ? (
            <div className="space-y-4">
              {/* Current Version */}
              <div className="border border-gray-600 rounded-lg p-4">
                <h4 className="font-semibold text-white mb-2">Current Version</h4>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-300">Name:</span>
                    <span className="text-white">{versions.current.name}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-300">Status:</span>
                    <span className="text-white">{versions.current.status}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-300">Type:</span>
                    <span className="text-white">{versions.current.type}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-300">Version:</span>
                    <span className="text-white">{versions.current.version}</span>
                  </div>
                </div>
              </div>

              {/* Private Version */}
              {versions.private_version && (
                <div className="border border-blue-600 rounded-lg p-4 bg-blue-900/10">
                  <h4 className="font-semibold text-blue-400 mb-2">Private Version</h4>
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-gray-300">Name:</span>
                      <span className="text-white">{versions.private_version.name}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-300">Status:</span>
                      <span className="text-blue-400">{versions.private_version.status}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-300">Type:</span>
                      <span className="text-white">{versions.private_version.type}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-300">Version:</span>
                      <span className="text-white">{versions.private_version.version}</span>
                    </div>
                  </div>
                </div>
              )}

              {/* Published Version */}
              {versions.published_version && (
                <div className="border border-green-600 rounded-lg p-4 bg-green-900/10">
                  <h4 className="font-semibold text-green-400 mb-2">Published Version</h4>
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-gray-300">Name:</span>
                      <span className="text-white">{versions.published_version.name}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-300">Status:</span>
                      <span className="text-green-400">{versions.published_version.status}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-300">Type:</span>
                      <span className="text-white">{versions.published_version.type}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-300">Version:</span>
                      <span className="text-white">{versions.published_version.version}</span>
                    </div>
                  </div>
                </div>
              )}

              {!versions.private_version && !versions.published_version && (
                <div className="text-center text-gray-400 py-4">
                  No other versions found
                </div>
              )}
            </div>
          ) : (
            <div className="text-center text-gray-400 py-4">
              Failed to load versions
            </div>
          )}
        </div>
      </Modal>
    </>
  );
}

// Main Enhanced Workflows Dashboard Component
export default function EnhancedWorkflowsDashboard({ onNavigateToAgentBuilder }) {
  const [workflows, setWorkflows] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [typeFilter, setTypeFilter] = useState('all');
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showAgentBuilder, setShowAgentBuilder] = useState(false);
  const [selectedWorkflow, setSelectedWorkflow] = useState(null);
  const [showPublishModal, setShowPublishModal] = useState(false);
  const [workflowToPublish, setWorkflowToPublish] = useState(null);
  const [showArchiveModal, setShowArchiveModal] = useState(false);
  const [workflowToArchive, setWorkflowToArchive] = useState(null);
  const [proceedToEditAfterUnarchive, setProceedToEditAfterUnarchive] = useState(false);
  const [showDetails, setShowDetails] = useState(false);
  
  const { user, isAuthenticated } = useAuth();

  const loadWorkflows = useCallback(async () => {
    setIsLoading(true);
    setError('');

    try {
      // Build filter parameters
      const params = new URLSearchParams();
      if (statusFilter !== 'all') {
        params.append('status', statusFilter);
      }
      if (typeFilter !== 'all') {
        params.append('type', typeFilter);
      }

      const filter = statusFilter === 'all' ? null : statusFilter;
      const result = await workflowService.listWorkflows(filter);

      if (result.success) {
        setWorkflows(result.workflows);
      } else {
        if (result.error?.includes('sign in')) {
          setError('Authentication required. Please sign in again.');
        } else {
          setError(result.error || 'Failed to load workflows');
        }
      }
    } catch (error) {
      console.error('Error loading workflows:', error);
      if (error.message?.includes('sign in') || error.message?.includes('Authentication')) {
        setError('Session expired. Please sign in again.');
      } else {
        setError(error.message || 'An unexpected error occurred');
      }
    } finally {
      setIsLoading(false);
    }
  }, [statusFilter, typeFilter]);
  const handleChangeStatus = useCallback(async (wf, nextStatus) => {
    if (!wf) return;
    const result = await workflowService.updateWorkflow(wf.workflow_id, { status: nextStatus });
    if (result.success) {
      await loadWorkflows();
    } else {
      alert(result.error || 'Failed to update status');
    }
  }, [loadWorkflows]);

  const handleOpenAgent = useCallback((agent, idx) => {
    if (!selectedWorkflow) return;
    setShowDetails(false);
    onNavigateToAgentBuilder && onNavigateToAgentBuilder(selectedWorkflow, 7, agent, idx);
  }, [selectedWorkflow, onNavigateToAgentBuilder]);

  const handleAddToolAgent = useCallback((agent, idx) => {
    if (!selectedWorkflow) return;
    setShowDetails(false);
    // Always create a new agent by passing null as the agent parameter
    onNavigateToAgentBuilder && onNavigateToAgentBuilder(selectedWorkflow, 7, null, idx);
  }, [selectedWorkflow, onNavigateToAgentBuilder]);

  useEffect(() => {
    loadWorkflows();
  }, [loadWorkflows]);

  const handleCreateWorkflow = async (workflowData) => {
    try {
      if (!isAuthenticated) {
        setError('Please sign in to create workflows.');
        return;
      }
      
      const result = await workflowService.createWorkflow(workflowData);

      if (result.success) {
        await loadWorkflows();
        return result.workflow;
      } else {
        throw new Error(result.error || 'Failed to create workflow');
      }
    } catch (error) {
      console.error('Workflow creation error:', error);
      setError(error.message || 'Failed to create workflow. Please try again.');
      throw error;
    }
  };

  const handleEditWorkflow = (workflow) => {
    if (workflow.status === 'archived') {
      setWorkflowToArchive(workflow);
      setProceedToEditAfterUnarchive(true);
      setShowArchiveModal(true);
      return;
    }
    setSelectedWorkflow(workflow);
    setShowAgentBuilder(true);
  };

  const handleDuplicateWorkflow = async (workflow) => {
    try {
      const result = await workflowService.duplicateWorkflow(
        workflow.workflow_id,
        `${workflow.name} (Copy)`
      );

      if (result.success) {
        loadWorkflows();
      } else {
        setError(result.error || 'Failed to duplicate workflow');
      }
    } catch (error) {
      setError(error.message || 'Failed to duplicate workflow');
    }
  };

  const handleDeleteWorkflow = (workflow) => {
    setWorkflowToArchive(workflow);
    setProceedToEditAfterUnarchive(false);
    setShowArchiveModal(true);
  };

  const confirmArchiveWorkflow = async () => {
    if (!workflowToArchive) return;
    try {
      const newStatus = workflowToArchive.status === 'archived' ? 'draft' : 'archived';
      const result = await workflowService.updateWorkflow(workflowToArchive.workflow_id, { status: newStatus });
      if (result.success) {
        setShowArchiveModal(false);
        setWorkflowToArchive(null);
        if (newStatus === 'draft' && proceedToEditAfterUnarchive) {
          const updated = result.workflow || { ...workflowToArchive, status: 'draft' };
          setSelectedWorkflow(updated);
          setShowAgentBuilder(true);
        }
        setProceedToEditAfterUnarchive(false);
        await loadWorkflows();
      } else {
        setError(result.error || `Failed to ${newStatus === 'archived' ? 'archive' : 'unarchive'} workflow`);
      }
    } catch (error) {
      setError(error.message || `Failed to ${workflowToArchive.status === 'archived' ? 'unarchive' : 'archive'} workflow`);
    }
  };

  const handlePublishWorkflow = (workflow) => {
    setWorkflowToPublish(workflow);
    setShowPublishModal(true);
  };

  const handleCreatePrivateVersion = async (workflow) => {
    try {
      const response = await fetch(`/api/workflows/${workflow.workflow_id}/create-private`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('accessToken')}`
        }
      });

      const result = await response.json();
      if (result.success) {
        await loadWorkflows();
        alert('Private version created successfully!');
      } else {
        setError(result.error || 'Failed to create private version');
      }
    } catch (error) {
      setError(error.message || 'Failed to create private version');
    }
  };

  const handlePublishToMarketplace = async (publishData) => {
    try {
      const response = await fetch(`/api/workflows/${workflowToPublish.workflow_id}/publish`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('accessToken')}`
        },
        body: JSON.stringify(publishData)
      });

      const result = await response.json();
      if (result.success) {
        await loadWorkflows();
        setShowPublishModal(false);
        setWorkflowToPublish(null);
        alert('Workflow published successfully!');
      } else {
        setError(result.error || 'Failed to publish workflow');
      }
    } catch (error) {
      setError(error.message || 'Failed to publish workflow');
    }
  };

  const filteredWorkflows = workflows.filter(workflow => {
    const statusMatch = statusFilter === 'all' || workflow.status === statusFilter;
    // Use explicit type from workflow creation response - no computed logic
    const effectiveType = workflow.type || 'single_agent';
    const typeMatch = typeFilter === 'all' || effectiveType === typeFilter;
    return statusMatch && typeMatch;
  });

  if (showAgentBuilder) {
    return (
      <div className="min-h-screen bg-gray-900">
        <div className="container mx-auto px-4 py-8">
          <div className="mb-6">
            <Button
              onClick={() => setShowAgentBuilder(false)}
              variant="secondary"
              className="mb-4"
            >
              ← Back to Workflows
            </Button>
          </div>
          {/* Agent Builder Component would go here */}
          <div className="text-center text-white">
            Agent Builder Component
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center md:justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-white mb-2">Workflows Dashboard</h1>
            <p className="text-gray-300">
              Manage your agents, workflows, and their versions
            </p>
          </div>
          <div className="mt-4 md:mt-0">
            <Button
              onClick={() => onNavigateToAgentBuilder()}
              className="px-6 py-2"
            >
              🚀 Create New Workflow
            </Button>
          </div>
        </div>

        {/* Filters */}
        <div className="bg-gray-800 rounded-xl p-6 mb-8 border border-gray-700">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Status Filter
              </label>
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-cyan-500"
              >
                <option value="all">All Status</option>
                <option value="draft">Draft</option>
                <option value="private">Private</option>
                <option value="published">Published</option>
                <option value="archived">Archived</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Type Filter
              </label>
              <select
                value={typeFilter}
                onChange={(e) => setTypeFilter(e.target.value)}
                className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-cyan-500"
              >
                <option value="all">All Types</option>
                <option value="single_agent">Single Agent</option>
                <option value="multi_agent">Multi Agent</option>
              </select>
            </div>
            <div className="flex items-end">
              <Button
                onClick={loadWorkflows}
                variant="secondary"
                className="w-full"
              >
                🔄 Refresh
              </Button>
            </div>
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-900/20 border border-red-600 rounded-lg p-4 mb-6">
            <div className="text-red-400">{error}</div>
          </div>
        )}

        {/* Loading State */}
        {isLoading ? (
          <div className="flex items-center justify-center py-12">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-500"></div>
          </div>
        ) : (
          <>
            {/* Workflows Grid */}
            {filteredWorkflows.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {filteredWorkflows
                  .slice()
                  .sort((a, b) => {
                    const aArchived = a.status === 'archived' ? 1 : 0;
                    const bArchived = b.status === 'archived' ? 1 : 0;
                    if (aArchived !== bArchived) return aArchived - bArchived; // non-archived first
                    const aTime = a.updated_at ? new Date(a.updated_at).getTime() : 0;
                    const bTime = b.updated_at ? new Date(b.updated_at).getTime() : 0;
                    return bTime - aTime;
                  })
                  .map((workflow) => (
                  <EnhancedWorkflowCard
                    key={workflow.workflow_id}
                    workflow={workflow}
                    onEdit={handleEditWorkflow}
                    onDuplicate={handleDuplicateWorkflow}
                    onDelete={handleDeleteWorkflow}
                    onPublish={handlePublishWorkflow}
                    onCreatePrivate={handleCreatePrivateVersion}
                    onViewVersions={() => {}}
                    onViewDetails={(wf) => { setSelectedWorkflow(wf); setShowDetails(true); }}
                  />
                ))}
              </div>
            ) : (
              <div className="text-center py-12">
                <div className="text-gray-400 text-lg mb-4">
                  {workflows.length === 0 ? 'No workflows found' : 'No workflows match your filters'}
                </div>
                <Button
                  onClick={() => onNavigateToAgentBuilder()}
                  variant="secondary"
                >
                  Create Your First Workflow
                </Button>
              </div>
            )}
          </>
        )}

        {/* Publish Modal */}
        {showPublishModal && workflowToPublish && (
          <PublishWorkflowModal
            isOpen={showPublishModal}
            onClose={() => {
              setShowPublishModal(false);
              setWorkflowToPublish(null);
            }}
            workflow={workflowToPublish}
            onPublish={handlePublishToMarketplace}
          />
        )}

        {/* Archive Confirmation Modal */}
        {showArchiveModal && workflowToArchive && (
          <InformativeActionModal
            isOpen={showArchiveModal}
            onClose={() => { setShowArchiveModal(false); setWorkflowToArchive(null); }}
            action={workflowToArchive.status === 'archived' ? 'unarchive' : 'archive'}
            itemName={workflowToArchive.name}
            itemType="workflow"
            onConfirm={confirmArchiveWorkflow}
            loading={false}
          />
        )}
      </div>
      {/* Workflow Details Modal */}
      <WorkflowDetailsModal
        isOpen={showDetails}
        onClose={() => setShowDetails(false)}
        workflow={selectedWorkflow}
        onChangeStatus={handleChangeStatus}
        onOpenAgent={handleOpenAgent}
        onAddToolAgent={handleAddToolAgent}
      />
    </div>
  );
}

// Publish Workflow Modal Component
function PublishWorkflowModal({ isOpen, onClose, workflow, onPublish }) {
  const [publishData, setPublishData] = useState({
    name: workflow?.name || '',
    description: workflow?.description || '',
    tags: [],
    category: 'general',
    license: 'MIT'
  });
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      await onPublish(publishData);
    } catch (error) {
      console.error('Publish error:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <InformativeActionModal
      isOpen={isOpen}
      onClose={onClose}
      action="publish"
      itemName={workflow?.name || ''}
      itemType="workflow"
      onConfirm={handleSubmit}
      loading={isLoading}
      customContent={
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Name *
            </label>
            <input
              type="text"
              value={publishData.name}
              onChange={(e) => setPublishData({ ...publishData, name: e.target.value })}
              className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-cyan-500"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Description *
            </label>
            <textarea
              value={publishData.description}
              onChange={(e) => setPublishData({ ...publishData, description: e.target.value })}
              rows={3}
              className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-cyan-500"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Category
            </label>
            <select
              value={publishData.category}
              onChange={(e) => setPublishData({ ...publishData, category: e.target.value })}
              className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-cyan-500"
            >
              <option value="general">General</option>
              <option value="productivity">Productivity</option>
              <option value="automation">Automation</option>
              <option value="data-analysis">Data Analysis</option>
              <option value="customer-service">Customer Service</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              License
            </label>
            <select
              value={publishData.license}
              onChange={(e) => setPublishData({ ...publishData, license: e.target.value })}
              className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-cyan-500"
            >
              <option value="MIT">MIT</option>
              <option value="Apache-2.0">Apache 2.0</option>
              <option value="GPL-3.0">GPL 3.0</option>
            </select>
          </div>
        </form>
      }
    />
  );
} 