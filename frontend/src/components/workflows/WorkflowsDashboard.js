import React, { useState, useEffect, useCallback } from 'react';
import Button from '../ui/Button';
import workflowService from '../../services/workflowService';
import WorkflowCreationModal from './WorkflowCreationModal';
import AgentBuilder from '../AgentBuilder/AgentBuilder';
import { getFlowTypeIcon, formatDate } from '../../utils/helpers/workflowHelpers';
import WorkflowDetailsModal from './WorkflowDetailsModal';
import SystemGuideModal from '../ui/SystemGuideModal';

// Workflow Card Component
function WorkflowCard({ workflow, onEdit, onDuplicate, onDelete, onUnpublish, onViewDetails }) {
  const [showMenu, setShowMenu] = useState(false);
  // Use explicit type from workflow creation response - no computed logic
  const effectiveType = workflow.type || 'single_agent';
  
  // Get agent count from configuration
  const agentCount = workflow.configuration?.agents?.length || 0;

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

  const handleViewDetails = () => {
    setShowMenu(false);
    onViewDetails && onViewDetails(workflow);
  };

  return (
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
            
            {/* Agent Count Badge and List */}
            {agentCount > 0 && (
              <div className="mt-3 space-y-2">
                <div className="flex items-center gap-1">
                  <span className="text-xs px-2 py-1 bg-cyan-900/30 text-cyan-300 rounded-md border border-cyan-700/50">
                    🤖 {agentCount} {agentCount === 1 ? 'Agent' : 'Agents'}
                  </span>
                </div>
                
                {/* Agent Names List */}
                <div className="flex flex-wrap gap-1">
                  {workflow.configuration?.agents?.slice(0, 3).map((agent, idx) => (
                    <span 
                      key={idx}
                      className="text-xs px-2 py-0.5 bg-gray-700/50 text-gray-300 rounded border border-gray-600"
                      title={agent.description || agent.name}
                    >
                      {agent.name || `Agent ${idx + 1}`}
                    </span>
                  ))}
                  {agentCount > 3 && (
                    <span className="text-xs px-2 py-0.5 text-gray-400">
                      +{agentCount - 3} more
                    </span>
                  )}
                </div>
              </div>
            )}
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
            
            {/* Dropdown Menu */}
            {showMenu && (
              <div className="absolute right-0 top-full mt-1 w-52 bg-gray-800 rounded-lg shadow-lg border border-gray-700 py-1 z-10">
                {/* View Details */}
                <button
                  onClick={handleViewDetails}
                  className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                >
                  <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                  </svg>
                  View Details
                </button>

                {/* Duplicate */}
                <button
                  onClick={handleDuplicate}
                  className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                >
                  <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                  </svg>
                  Duplicate Workflow
                </button>

              </div>
            )}
          </div>
        </div>
      </div>

      {/* Card Body */}
      <div className="p-6">
        <div className="flex items-center justify-between">
          {/* Status + Type Pills */}
          <div className="flex items-center gap-2">
            <span className={`px-2 py-1 text-xs font-medium rounded-full ${
              workflow.status === 'published' 
                ? 'bg-green-900/20 text-green-400 border border-green-600' 
                : workflow.status === 'private'
                ? 'bg-blue-900/20 text-blue-400 border border-blue-600'
                : workflow.status === 'archived'
                ? 'bg-gray-900/20 text-gray-300 border border-gray-600'
                : 'bg-yellow-900/20 text-yellow-400 border border-yellow-600'
            }`}>
              {workflow.status === 'published' ? '🌟 Published' : 
               workflow.status === 'private' ? '🔒 Private' : 
               workflow.status === 'archived' ? '🗃️ Archived' :
               '📝 Draft'}
            </span>
            <span className={`px-2 py-1 text-xs font-medium rounded-full border ${effectiveType === 'multi_agent' ? 'border-cyan-600 text-cyan-300 bg-cyan-900/20' : 'border-purple-600 text-purple-300 bg-purple-900/20'}`}>
              {effectiveType === 'multi_agent' ? 'Multi Agent' : 'Single Agent'}
            </span>
          </div>
          {/* Last Modified */}
          <div className="text-right">
            <p className="text-xs text-gray-400">Last modified</p>
            <p className="text-sm font-medium text-gray-300">
              {formatDate(workflow.updated_at)}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

// Main Workflows Dashboard Component
export default function WorkflowsDashboard() {
  const [workflows, setWorkflows] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [typeFilter, setTypeFilter] = useState('all');
  const [viewMode, setViewMode] = useState('cards'); // 'cards' | 'list'
  const [showPrivateEditWarning, setShowPrivateEditWarning] = useState(false);
  const [pendingPrivateEdit, setPendingPrivateEdit] = useState(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showAgentBuilder, setShowAgentBuilder] = useState(false);
  const [selectedWorkflow, setSelectedWorkflow] = useState(null);
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [selectedAgentIndex, setSelectedAgentIndex] = useState(null);
  const [showArchiveModal, setShowArchiveModal] = useState(false);
  const [workflowToArchive, setWorkflowToArchive] = useState(null);
  const [proceedToEditAfterUnarchive, setProceedToEditAfterUnarchive] = useState(false);
  const [showDetails, setShowDetails] = useState(false);
  const [showSystemGuide, setShowSystemGuide] = useState(false);

  const loadWorkflows = useCallback(async () => {
    setIsLoading(true);
    setError('');

    try {
      const filter = statusFilter === 'all' ? null : statusFilter;
      const result = await workflowService.listWorkflows(filter);

      if (result.success) {
        console.log('[WorkflowsDashboard] Loaded workflows:', result.workflows);
        console.log('[WorkflowsDashboard] Workflow count:', result.workflows.length);
        setWorkflows(result.workflows);
      } else {
        setError(result.error || 'Failed to load workflows');
      }
    } catch (error) {
      console.error('Error loading workflows:', error);
      setError(error.message || 'An unexpected error occurred');
    } finally {
      setIsLoading(false);
    }
  }, [statusFilter]);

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
    setSelectedAgent(agent);
    setSelectedAgentIndex(idx);
    setShowAgentBuilder(true);
  }, [selectedWorkflow]);

  const handleAddToolAgent = useCallback((agent, idx) => {
    if (!selectedWorkflow) return;
    setShowDetails(false);
    // Always create a new agent - don't pass existing agent data
    setSelectedAgent(null);
    setSelectedAgentIndex(null);
    setShowAgentBuilder(true);
  }, [selectedWorkflow]);

  useEffect(() => {
    loadWorkflows();
  }, [loadWorkflows]);

  const handleCreateWorkflow = async (workflowData) => {
    try {
      console.log('Creating workflow with data:', workflowData);
      
      const result = await workflowService.createWorkflow(workflowData);

      if (result.success) {
        await loadWorkflows(); // Refresh the list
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

    if (workflow.status === 'private') {
      setPendingPrivateEdit(workflow);
      setShowPrivateEditWarning(true);
      return;
    }
    setSelectedWorkflow(workflow);
    setSelectedAgent(null);
    setSelectedAgentIndex(null);
    setShowAgentBuilder(true);
  };

  const handleDuplicateWorkflow = async (workflow) => {
    try {
      const result = await workflowService.duplicateWorkflow(
        workflow.workflow_id,
        null
      );

      if (result.success) {
        loadWorkflows(); // Refresh the list
      } else {
        setError(result.error || 'Failed to duplicate workflow');
      }
    } catch (error) {
      setError(error.message || 'Failed to duplicate workflow');
    }
  };

  const handleUnpublishWorkflow = async (workflow) => {
    try {
      const result = await workflowService.updateWorkflow(workflow.workflow_id, { status: 'private' });
      if (result.success) {
        await loadWorkflows();
      } else {
        setError(result.error || 'Failed to unpublish workflow');
      }
    } catch (error) {
      setError(error.message || 'Failed to unpublish workflow');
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
          // Open editor with the updated workflow in draft status
          const updated = result.workflow || { ...workflowToArchive, status: 'draft' };
          setSelectedWorkflow(updated);
          setSelectedAgent(null);
          setSelectedAgentIndex(null);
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



  return (
    <div className="min-h-screen bg-gray-900 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white mb-2">Agentic Workflows</h1>
          <p className="text-gray-300">Build and manage your intelligent agent workflows</p>
        </div>

        {/* Error Display */}
        {error && (
          <div className="mb-6 p-4 bg-red-900/20 border border-red-600/40 rounded-lg">
            <div className="flex items-center space-x-3">
              <div className="text-red-400 text-xl">❌</div>
              <div>
                <h3 className="text-red-300 font-medium">Error</h3>
                <p className="text-red-200 text-sm">{error}</p>
              </div>
            </div>
          </div>
        )}

        {/* Controls */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8">
          {/* Status Filter */}
          <div className="flex items-center space-x-4">
            <label className="text-sm font-medium text-gray-300">Filter by status:</label>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="px-3 py-2 rounded-lg border border-gray-700 bg-gray-800 text-gray-200 focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 outline-none"
            >
              <option value="all">All</option>
              <option value="draft">Draft</option>
              <option value="published">Published</option>
              <option value="private">Private</option>
              <option value="archived">Archived</option>
            </select>
            <label className="text-sm font-medium text-gray-300">Type:</label>
            <select
              value={typeFilter}
              onChange={(e) => setTypeFilter(e.target.value)}
              className="px-3 py-2 rounded-lg border border-gray-700 bg-gray-800 text-gray-200 focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 outline-none"
            >
              <option value="all">All</option>
              <option value="single_agent">Single Agent</option>
              <option value="multi_agent">Multi Agent</option>
            </select>
          </div>

          {/* Action Buttons */}
          <div className="flex flex-wrap gap-2">
            {/* View toggle */}
            <div className="inline-flex rounded-lg border border-gray-700 overflow-hidden">
              <button
                className={`px-3 py-2 text-sm ${viewMode === 'cards' ? 'bg-gray-700 text-white' : 'bg-gray-800 text-gray-300'}`}
                onClick={() => setViewMode('cards')}
              >
                Cards
              </button>
              <button
                className={`px-3 py-2 text-sm ${viewMode === 'list' ? 'bg-gray-700 text-white' : 'bg-gray-800 text-gray-300'}`}
                onClick={() => setViewMode('list')}
              >
                List
              </button>
            </div>
            {/* Help Button */}
            <Button
              onClick={() => setShowSystemGuide(true)}
              variant="outline"
              className="flex items-center space-x-2"
              title="Learn about workflows, library, and marketplace"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span>Guide</span>
            </Button>
            
            {/* Create Button */}
            <Button
              onClick={() => setShowCreateModal(true)}
              variant="primary"
              className="flex items-center space-x-2"
              title="Create a new workflow"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
              </svg>
              <span>Create New Workflow</span>
            </Button>
          </div>
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="flex items-center justify-center py-12">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-500"></div>
            <span className="ml-3 text-gray-300">Loading workflows...</span>
          </div>
        )}

        {/* Workflows Grid */}
        {!isLoading && (
          <>
            {workflows.length === 0 ? (
              <div className="text-center py-12">
                <div className="text-6xl mb-4">🔄</div>
                <h3 className="text-xl font-semibold text-gray-200 mb-2">No workflows found</h3>
                <p className="text-gray-400 mb-6">
                  {statusFilter === 'all' 
                    ? "You haven't created any workflows yet." 
                    : `No workflows with status "${statusFilter}" found.`}
                </p>
                <Button onClick={() => setShowCreateModal(true)} variant="primary">
                  Create Your First Workflow
                </Button>
              </div>
            ) : (
              <>
                {viewMode === 'cards' ? (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {(() => {
                      const afterStatusFilter = workflows.filter(w => (statusFilter === 'all' || w.status === statusFilter));
                      const afterTypeFilter = afterStatusFilter.filter(w => (typeFilter === 'all' || w.type === typeFilter));
                      console.log('[WorkflowsDashboard] Total workflows:', workflows.length);
                      console.log('[WorkflowsDashboard] After status filter:', afterStatusFilter.length);
                      console.log('[WorkflowsDashboard] After type filter:', afterTypeFilter.length);
                      console.log('[WorkflowsDashboard] Current filters - status:', statusFilter, 'type:', typeFilter);
                      return afterTypeFilter
                      // Ensure archived at bottom by sorting
                      .sort((a, b) => {
                        const aArchived = a.status === 'archived' ? 1 : 0;
                        const bArchived = b.status === 'archived' ? 1 : 0;
                        if (aArchived !== bArchived) return aArchived - bArchived; // non-archived first
                        // Secondary sort by updated_at desc
                        const aTime = a.updated_at ? new Date(a.updated_at).getTime() : 0;
                        const bTime = b.updated_at ? new Date(b.updated_at).getTime() : 0;
                        return bTime - aTime;
                      })
                      .map((workflow) => (
                      <WorkflowCard
                        key={workflow.workflow_id}
                        workflow={workflow}
                        onEdit={handleEditWorkflow}
                        onDuplicate={handleDuplicateWorkflow}
                        onDelete={handleDeleteWorkflow}
                        onUnpublish={handleUnpublishWorkflow}
                        onViewDetails={(wf) => { setSelectedWorkflow(wf); setShowDetails(true); }}
                      />
                    ));
                    })()}
                  </div>
                ) : (
                  <div className="overflow-x-auto bg-gray-800 border border-gray-700 rounded-lg">
                    <table className="min-w-full divide-y divide-gray-700">
                      <thead className="bg-gray-900">
                        <tr>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Name</th>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Type</th>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Created</th>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Modified</th>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Status</th>
                          <th className="px-6 py-3" />
                        </tr>
                      </thead>
                      <tbody className="bg-gray-800 divide-y divide-gray-700">
                        {workflows
                          .filter(w => (statusFilter === 'all' || w.status === statusFilter))
                          .filter(w => {
                            // Use explicit type from workflow creation response - no computed logic
                            const effectiveType = w.type || 'single_agent';
                            return typeFilter === 'all' || effectiveType === typeFilter;
                          })
                          .sort((a, b) => {
                            const aArchived = a.status === 'archived' ? 1 : 0;
                            const bArchived = b.status === 'archived' ? 1 : 0;
                            if (aArchived !== bArchived) return aArchived - bArchived; // non-archived first
                            // Secondary sort by updated_at desc
                            const aTime = a.updated_at ? new Date(a.updated_at).getTime() : 0;
                            const bTime = b.updated_at ? new Date(b.updated_at).getTime() : 0;
                            return bTime - aTime;
                          })
                          .map((w) => (
                            <tr key={w.workflow_id}>
                              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-200">{w.name}</td>
                              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">{w.type || 'single_agent'}</td>
                              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">{w.created_at ? new Date(w.created_at).toLocaleDateString() : '-'}</td>
                              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">{w.updated_at ? new Date(w.updated_at).toLocaleDateString() : '-'}</td>
                              <td className="px-6 py-4 whitespace-nowrap text-sm">
                                <span className={`px-2 py-1 rounded-full text-xs border ${w.status === 'published' ? 'bg-green-900/20 text-green-400 border-green-600' : w.status === 'private' ? 'bg-blue-900/20 text-blue-400 border-blue-600' : w.status === 'archived' ? 'bg-gray-900/20 text-gray-300 border-gray-600' : 'bg-yellow-900/20 text-yellow-400 border-yellow-600'}`}>
                                  {w.status}
                                </span>
                              </td>
                              <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium space-x-2">
                                <Button size="sm" variant="secondary" onClick={() => handleEditWorkflow(w)}>Edit</Button>
                                <Button size="sm" variant="secondary" onClick={() => handleDuplicateWorkflow(w)}>Duplicate</Button>
                                <Button size="sm" variant="secondary" onClick={() => handleDeleteWorkflow(w)}>Archive</Button>
                                <Button size="sm" variant="primary" onClick={() => { setSelectedWorkflow(w); setShowDetails(true); }}>View Details</Button>
                              </td>
                            </tr>
                          ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </>
            )}
          </>
        )}

        {/* Create Modal */}
        <WorkflowCreationModal
          isOpen={showCreateModal}
          onClose={() => setShowCreateModal(false)}
          onCreateWorkflow={handleCreateWorkflow}
        />

        {/* Agent Builder Modal */}
        {showAgentBuilder && selectedWorkflow && (
          <AgentBuilder
            isOpen={showAgentBuilder}
            onClose={() => {
              setShowAgentBuilder(false);
              setSelectedWorkflow(null);
              setSelectedAgent(null);
              setSelectedAgentIndex(null);
            }}
            workflowId={selectedWorkflow.workflow_id}
            workflow={selectedWorkflow}
            initialStep={0}
            initialAgentData={selectedAgent || (() => {
              // Only provide default data if we're not creating a new agent
              if (selectedAgentIndex !== null) {
                const agents = selectedWorkflow?.configuration?.agents;
                if (Array.isArray(agents) && agents.length > selectedAgentIndex) return agents[selectedAgentIndex];
              }
              
              // For new agents, provide better default names based on context
              const agents = selectedWorkflow?.configuration?.agents || [];
              const workflowType = selectedWorkflow?.type || 'single_agent';
              const isSingleAgent = workflowType === 'single_agent';
              const workflowName = selectedWorkflow?.name || 'Workflow';
              
              if (isSingleAgent) {
                // Single-agent workflow: agent name = workflow name (exactly the same)
                return {
                  name: workflowName,
                  description: selectedWorkflow?.description || 'AI Assistant'
                };
              } else {
                // Multi-agent workflow: agent names = {workflow_name}-agentxx
                const agentNumber = agents.length + 1;
                return {
                  name: `${workflowName}-agent${agentNumber}`,
                  description: 'AI agent for workflow tasks'
                };
              }
            })()}
            initialAgentIndex={selectedAgentIndex !== null ? selectedAgentIndex : null}
            onSave={async (updatedWorkflow) => {
              console.log('[WorkflowsDashboard] Agent saved, refreshing workflows...', updatedWorkflow);
              // Update the selected workflow immediately for WorkflowDetailsModal
              setSelectedWorkflow(updatedWorkflow);
              
              // Refresh workflows list
              await loadWorkflows();
              
              // Close AgentBuilder and clear selection
              setShowAgentBuilder(false);
              setSelectedAgent(null);
              setSelectedAgentIndex(null);
              
              // Trigger WorkflowDetailsModal refresh if it's open
              if (showDetails) {
                console.log('[WorkflowsDashboard] Workflow details modal is open, ensuring it has latest data');
                // Re-fetch the workflow to ensure WorkflowDetailsModal has the freshest data
                try {
                  const result = await workflowService.getWorkflow(updatedWorkflow.workflow_id);
                  if (result.success) {
                    setSelectedWorkflow(result.workflow);
                  }
                } catch (error) {
                  console.error('Failed to refresh workflow:', error);
                }
              }
            }}
          />
        )}

        {/* Private Edit Warning Modal */}
        {showPrivateEditWarning && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
            <div className="bg-white rounded-lg shadow-xl max-w-md w-full p-6">
              <h3 className="text-lg font-semibold text-slate-900 mb-2">Editing a Private Workflow</h3>
              <p className="text-slate-700 text-sm mb-4">
                Continuing to edit a private workflow will change its status to draft. If you want to keep the private version intact, duplicate it and edit the copy instead.
              </p>
              <div className="flex justify-end space-x-3">
                <Button variant="secondary" onClick={() => { setShowPrivateEditWarning(false); setPendingPrivateEdit(null); }}>Cancel</Button>
                <Button variant="secondary" onClick={() => { setShowPrivateEditWarning(false); if (pendingPrivateEdit) handleDuplicateWorkflow(pendingPrivateEdit); }}>Duplicate Instead</Button>
                <Button onClick={() => { setShowPrivateEditWarning(false); if (pendingPrivateEdit) { setSelectedWorkflow(pendingPrivateEdit); setSelectedAgent(null); setSelectedAgentIndex(null); setShowAgentBuilder(true); } }}>Continue Editing</Button>
              </div>
            </div>
          </div>
        )}

        {/* Archive Confirmation Modal */}
        {showArchiveModal && workflowToArchive && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4">
            <div className="bg-gray-900 border border-gray-700 rounded-xl shadow-2xl max-w-md w-full p-6">
              {/* Header with Icon */}
              <div className="flex items-center mb-4">
                <div className={`w-10 h-10 rounded-full flex items-center justify-center mr-4 ${
                  workflowToArchive.status === 'archived' 
                    ? 'bg-blue-100 text-blue-600' 
                    : 'bg-yellow-100 text-yellow-600'
                }`}>
                  {workflowToArchive.status === 'archived' ? (
                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16l3-3m0 0l3 3m-3-3v6m0-6V4" />
                    </svg>
                  ) : (
                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 8l6 6m0 0l6-6m-6 6V4" />
                    </svg>
                  )}
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-white">
                    {workflowToArchive.status === 'archived' ? 'Unarchive Workflow' : 'Archive Workflow'}
                  </h3>
                  <p className="text-sm text-gray-400">
                    {workflowToArchive.status === 'archived' ? 'Restore to active workflows' : 'Move to archived workflows'}
                  </p>
                </div>
              </div>
              
              {/* Content */}
              <div className="mb-6">
                <p className="text-gray-300 text-sm">
                  {workflowToArchive.status === 'archived' 
                    ? (
                      <>
                        Unarchive <span className="font-medium text-white">"{workflowToArchive.name}"</span>? 
                        <br />It will return to <span className="px-1.5 py-0.5 bg-yellow-900/20 text-yellow-400 rounded text-xs font-medium">Draft</span> status and be available for editing.
                      </>
                    )
                    : (
                      <>
                        Archive <span className="font-medium text-white">"{workflowToArchive.name}"</span>? 
                        <br />It will be moved to <span className="px-1.5 py-0.5 bg-gray-900/20 text-gray-300 rounded text-xs font-medium">Archived</span> status. You can unarchive it later.
                      </>
                    )}
                </p>
              </div>
              
              {/* Actions */}
              <div className="flex justify-end space-x-3">
                <Button 
                  variant="secondary" 
                  onClick={() => { setShowArchiveModal(false); setWorkflowToArchive(null); }}
                  className="px-4 py-2"
                >
                  Cancel
                </Button>
                <Button 
                  onClick={confirmArchiveWorkflow}
                  variant={workflowToArchive.status === 'archived' ? 'primary' : 'secondary'}
                  className={`px-4 py-2 ${
                    workflowToArchive.status === 'archived' 
                      ? 'bg-blue-600 hover:bg-blue-700' 
                      : 'bg-yellow-600 hover:bg-yellow-700 text-white'
                  }`}
                >
                  {workflowToArchive.status === 'archived' ? '📤 Unarchive' : '🗃️ Archive'}
                </Button>
              </div>
            </div>
          </div>
        )}

        {/* Workflow Details Modal */}
        <WorkflowDetailsModal
          isOpen={showDetails}
          onClose={() => setShowDetails(false)}
          workflow={selectedWorkflow}
          onChangeStatus={handleChangeStatus}
          onOpenAgent={handleOpenAgent}
          onAddToolAgent={handleAddToolAgent}
          onWorkflowUpdated={loadWorkflows}
        />

        {/* System Guide Modal */}
        <SystemGuideModal
          isOpen={showSystemGuide}
          onClose={() => setShowSystemGuide(false)}
        />
      </div>
    </div>
  );
} 