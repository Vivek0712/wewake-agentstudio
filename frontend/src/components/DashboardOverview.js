import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import Button from './ui/Button';
import Card from './ui/Card';

const DashboardOverview = ({ onNavigateToWorkflows, onNavigateToAgentBuilder }) => {
  const [dashboardData, setDashboardData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const { user, isAuthenticated } = useAuth();

  useEffect(() => {
    if (isAuthenticated) {
      loadDashboardData();
    }
  }, [isAuthenticated]);

  const loadDashboardData = async () => {
    setIsLoading(true);
    setError('');

    try {
      const response = await fetch('/api/dashboard/overview', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('accessToken')}`
        }
      });

      const result = await response.json();

      if (result.success) {
        setDashboardData(result.data);
      } else {
        setError(result.error || 'Failed to load dashboard data');
      }
    } catch (error) {
      console.error('Error loading dashboard data:', error);
      setError('Failed to load dashboard data');
    } finally {
      setIsLoading(false);
    }
  };

  const handleQuickAction = (action) => {
    switch (action) {
      case 'create_workflow':
        onNavigateToAgentBuilder();
        break;
      case 'view_drafts':
        onNavigateToWorkflows('draft');
        break;
      case 'view_private':
        onNavigateToWorkflows('private');
        break;
      case 'view_published':
        onNavigateToWorkflows('published');
        break;
      default:
        break;
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-500"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-8">
        <div className="text-red-400 mb-4">{error}</div>
        <Button onClick={loadDashboardData} variant="secondary">
          Retry
        </Button>
      </div>
    );
  }

  if (!dashboardData) {
    return null;
  }

  const { stats, activity_metrics, quick_actions, recent_workflows } = dashboardData;
  const agentStats = stats?.agents || { total_agents: 0, draft_agents: 0, private_agents: 0, published_agents: 0 };

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div className="bg-gradient-to-r from-gray-800 to-gray-900 rounded-xl p-6 border border-gray-700">
        <h1 className="text-2xl font-bold text-white mb-2">
          Welcome back, {user?.email?.split('@')[0] || 'User'}! 👋
        </h1>
        <p className="text-gray-300">
          Here's what's happening with your agents and workflows
        </p>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="bg-gradient-to-br from-blue-900/20 to-blue-800/20 border-blue-600/30">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-blue-400 text-sm font-medium">Total Workflows</p>
              <p className="text-2xl font-bold text-white">{stats.total_workflows}</p>
            </div>
            <div className="text-blue-400 text-2xl">📊</div>
          </div>
        </Card>

        <Card className="bg-gradient-to-br from-yellow-900/20 to-yellow-800/20 border-yellow-600/30">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-yellow-400 text-sm font-medium">Draft</p>
              <p className="text-2xl font-bold text-white">{stats.draft_workflows}</p>
            </div>
            <div className="text-yellow-400 text-2xl">📝</div>
          </div>
        </Card>

        <Card className="bg-gradient-to-br from-blue-900/20 to-blue-800/20 border-blue-600/30">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-blue-400 text-sm font-medium">Private</p>
              <p className="text-2xl font-bold text-white">{stats.private_workflows}</p>
            </div>
            <div className="text-blue-400 text-2xl">🔒</div>
          </div>
        </Card>

        <Card className="bg-gradient-to-br from-green-900/20 to-green-800/20 border-green-600/30">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-green-400 text-sm font-medium">Published</p>
              <p className="text-2xl font-bold text-white">{stats.published_workflows}</p>
            </div>
            <div className="text-green-400 text-2xl">🌟</div>
          </div>
        </Card>
      </div>

      {/* Agent Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="bg-gradient-to-br from-purple-900/20 to-purple-800/20 border-purple-600/30">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-purple-400 text-sm font-medium">Total Agents</p>
              <p className="text-2xl font-bold text-white">{agentStats.total_agents}</p>
            </div>
            <div className="text-purple-400 text-2xl">🤖</div>
          </div>
        </Card>
        <Card className="bg-gradient-to-br from-yellow-900/20 to-yellow-800/20 border-yellow-600/30">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-yellow-400 text-sm font-medium">Draft Agents</p>
              <p className="text-2xl font-bold text-white">{agentStats.draft_agents}</p>
            </div>
            <div className="text-yellow-400 text-2xl">📝</div>
          </div>
        </Card>
        <Card className="bg-gradient-to-br from-blue-900/20 to-blue-800/20 border-blue-600/30">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-blue-400 text-sm font-medium">Private Agents</p>
              <p className="text-2xl font-bold text-white">{agentStats.private_agents}</p>
            </div>
            <div className="text-blue-400 text-2xl">🔒</div>
          </div>
        </Card>
        <Card className="bg-gradient-to-br from-green-900/20 to-green-800/20 border-green-600/30">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-green-400 text-sm font-medium">Published Agents</p>
              <p className="text-2xl font-bold text-white">{agentStats.published_agents}</p>
            </div>
            <div className="text-green-400 text-2xl">🌟</div>
          </div>
        </Card>
      </div>

      {/* Agent Type Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <Card className="bg-gradient-to-br from-purple-900/20 to-purple-800/20 border-purple-600/30">
          <h3 className="text-lg font-semibold text-white mb-3">Single Agents</h3>
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Total</span>
              <span className="text-white font-medium">{stats.single_agent.total}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Draft</span>
              <span className="text-yellow-400">{stats.single_agent.draft}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Private</span>
              <span className="text-blue-400">{stats.single_agent.private}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Published</span>
              <span className="text-green-400">{stats.single_agent.published}</span>
            </div>
          </div>
        </Card>

        <Card className="bg-gradient-to-br from-indigo-900/20 to-indigo-800/20 border-indigo-600/30">
          <h3 className="text-lg font-semibold text-white mb-3">Multi Agents</h3>
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Total</span>
              <span className="text-white font-medium">{stats.multi_agent.total}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Draft</span>
              <span className="text-yellow-400">{stats.multi_agent.draft}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Private</span>
              <span className="text-blue-400">{stats.multi_agent.private}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Published</span>
              <span className="text-green-400">{stats.multi_agent.published}</span>
            </div>
          </div>
        </Card>

        <Card className="bg-gradient-to-br from-teal-900/20 to-teal-800/20 border-teal-600/30">
          <h3 className="text-lg font-semibold text-white mb-3">Workflows</h3>
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Total</span>
              <span className="text-white font-medium">{stats.workflow.total}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Draft</span>
              <span className="text-yellow-400">{stats.workflow.draft}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Private</span>
              <span className="text-blue-400">{stats.workflow.private}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Published</span>
              <span className="text-green-400">{stats.workflow.published}</span>
            </div>
          </div>
        </Card>
      </div>

      {/* Activity Metrics */}
      <Card className="bg-gradient-to-br from-gray-800 to-gray-900 border-gray-700">
        <h3 className="text-lg font-semibold text-white mb-4">Activity Overview</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center">
            <div className="text-2xl font-bold text-white">{activity_metrics.completion_rate}%</div>
            <div className="text-sm text-gray-400">Completion Rate</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-white">{activity_metrics.publishing_rate}%</div>
            <div className="text-sm text-gray-400">Publishing Rate</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-white">{activity_metrics.recent_activity}</div>
            <div className="text-sm text-gray-400">Recent Activity</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-white">{activity_metrics.total_workflows}</div>
            <div className="text-sm text-gray-400">Total Workflows</div>
          </div>
        </div>
      </Card>

      {/* Quick Actions */}
      {quick_actions.length > 0 && (
        <Card className="bg-gradient-to-br from-gray-800 to-gray-900 border-gray-700">
          <h3 className="text-lg font-semibold text-white mb-4">Quick Actions</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {quick_actions.map((action, index) => (
              <button
                key={index}
                onClick={() => handleQuickAction(action.action)}
                className="p-4 rounded-lg bg-gray-700/50 hover:bg-gray-700 transition-colors text-left"
              >
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-medium text-white">{action.title}</h4>
                  <span className="text-sm bg-gray-600 text-white px-2 py-1 rounded-full">
                    {action.count}
                  </span>
                </div>
                <p className="text-sm text-gray-300">{action.description}</p>
              </button>
            ))}
          </div>
        </Card>
      )}

      {/* Recent Workflows */}
      {recent_workflows.length > 0 && (
        <Card className="bg-gradient-to-br from-gray-800 to-gray-900 border-gray-700">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-white">Recent Workflows</h3>
            <Button
              onClick={() => onNavigateToWorkflows()}
              variant="secondary"
              size="sm"
            >
              View All
            </Button>
          </div>
          <div className="space-y-3">
            {recent_workflows.slice(0, 5).map((workflow, index) => (
              <div
                key={workflow.workflow_id}
                className="flex items-center justify-between p-3 rounded-lg bg-gray-700/30 hover:bg-gray-700/50 transition-colors cursor-pointer"
                onClick={() => onNavigateToWorkflows()}
              >
                <div className="flex items-center space-x-3">
                  <div className="text-lg">
                    {workflow.type === 'single_agent' ? '🤖' : 
                     workflow.type === 'multi_agent' ? '👥' : '⚡'}
                  </div>
                  <div>
                    <div className="font-medium text-white">{workflow.name}</div>
                    <div className="text-sm text-gray-400">
                      {workflow.type.replace('_', ' ').toUpperCase()} • {workflow.status}
                    </div>
                  </div>
                </div>
                <div className="text-sm text-gray-400">
                  {new Date(workflow.updated_at).toLocaleDateString()}
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* Create New Workflow Button */}
      <div className="text-center">
        <Button
          onClick={() => onNavigateToAgentBuilder()}
          className="px-8 py-3 text-lg"
        >
          🚀 Create New Workflow
        </Button>
      </div>
    </div>
  );
};

export default DashboardOverview; 