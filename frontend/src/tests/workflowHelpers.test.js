import { 
  formatDate, 
  getStatusColor, 
  getStatusIcon, 
  validateWorkflowName,
  getFlowTypeDisplayText,
  getFlowTypeIcon 
} from '../utils/helpers/workflowHelpers';

describe('workflowHelpers', () => {
  describe('formatDate', () => {
    it('should format valid date string', () => {
      const date = '2025-01-26T10:30:00Z';
      const formatted = formatDate(date);
      expect(formatted).toContain('Jan');
    });

    it('should return "Unknown" for invalid date', () => {
      const result = formatDate('invalid-date');
      expect(result).toBe('Unknown');
    });
  });

  describe('getStatusColor', () => {
    it('should return correct color for published status', () => {
      expect(getStatusColor('published')).toBe('bg-green-100 text-green-800 border-green-200');
    });

    it('should return correct color for draft status', () => {
      expect(getStatusColor('draft')).toBe('bg-yellow-100 text-yellow-800 border-yellow-200');
    });

    it('should return default color for unknown status', () => {
      expect(getStatusColor('unknown')).toBe('bg-gray-100 text-gray-800 border-gray-200');
    });
  });

  describe('validateWorkflowName', () => {
    it('should return error for empty name', () => {
      expect(validateWorkflowName('')).toBe('Workflow name is required');
    });

    it('should return error for short name', () => {
      expect(validateWorkflowName('ab')).toBe('Workflow name must be at least 3 characters');
    });

    it('should return null for valid name', () => {
      expect(validateWorkflowName('Valid Workflow Name')).toBe(null);
    });
  });

  describe('getFlowTypeDisplayText', () => {
    it('should return correct text for single agent', () => {
      expect(getFlowTypeDisplayText('single-agent')).toBe('Single Agent');
    });

    it('should return correct text for multi-agent with topology', () => {
      expect(getFlowTypeDisplayText('multi-agent', 'swarm')).toBe('Multi-Agent (swarm)');
    });
  });
}); 