// Helper method to format date
export const formatDate = (dateString) => {
  try {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  } catch (error) {
    return 'Unknown';
  }
};

// Helper method to get status color
export const getStatusColor = (status) => {
  switch (status?.toLowerCase()) {
    case 'published':
      return 'bg-green-100 text-green-800 border-green-200';
    case 'draft':
      return 'bg-yellow-100 text-yellow-800 border-yellow-200';
    case 'private':
      return 'bg-blue-100 text-blue-800 border-blue-200';
    default:
      return 'bg-gray-100 text-gray-800 border-gray-200';
  }
};

// Helper method to get status icon
export const getStatusIcon = (status) => {
  switch (status?.toLowerCase()) {
    case 'published':
      return '🟢';
    case 'draft':
      return '🟡';
    case 'private':
      return '🔒';
    default:
      return '⚪';
  }
};

// Helper to validate workflow name
export const validateWorkflowName = (name) => {
  if (!name || !name.trim()) {
    return 'Workflow name is required';
  }
  if (name.trim().length < 3) {
    return 'Workflow name must be at least 3 characters';
  }
  if (name.trim().length > 100) {
    return 'Workflow name must be less than 100 characters';
  }
  return null;
};

// Helper to get flow type display text
export const getFlowTypeDisplayText = (flowType, topology = null) => {
  if (flowType === 'single-agent') {
    return 'Single Agent';
  }
  if (flowType === 'multi-agent' && topology) {
    return `Multi-Agent (${topology.replace('-', ' ')})`;
  }
  if (flowType === 'multi-agent') {
    return 'Multi-Agent';
  }
  return 'Workflow';
};

// Helper to get flow type icon
export const getFlowTypeIcon = (flowType) => {
  switch (flowType) {
    case 'single-agent':
      return '🤖';
    case 'multi-agent':
      return '🤖🤖🤖';
    default:
      return '🔄';
  }
}; 