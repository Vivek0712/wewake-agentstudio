import React from 'react';
import { Input, TextArea, Select, Card } from '../../ui';

const useCaseOptions = [
  { value: 'customer-support', label: 'Customer Support' },
  { value: 'data-analysis', label: 'Data Analysis' },
  { value: 'content-creation', label: 'Content Creation' },
  { value: 'research-assistant', label: 'Research Assistant' },
  { value: 'sales-assistant', label: 'Sales Assistant' },
  { value: 'code-assistant', label: 'Code Assistant' },
  { value: 'personal-assistant', label: 'Personal Assistant' },
  { value: 'education', label: 'Education & Training' },
  { value: 'finance', label: 'Finance & Accounting' },
  { value: 'healthcare', label: 'Healthcare' },
  { value: 'legal', label: 'Legal' },
  { value: 'marketing', label: 'Marketing' },
  { value: 'custom', label: 'Custom Use Case' },
];

const avatarOptions = [
  { value: '🤖', label: '🤖 Robot' },
  { value: '👨‍💼', label: '👨‍💼 Professional' },
  { value: '👩‍💼', label: '👩‍💼 Professional Woman' },
  { value: '🧠', label: '🧠 Brain' },
  { value: '⚡', label: '⚡ Lightning' },
  { value: '🎯', label: '🎯 Target' },
  { value: '🚀', label: '🚀 Rocket' },
  { value: '💎', label: '💎 Diamond' },
  { value: '🔥', label: '🔥 Fire' },
  { value: '✨', label: '✨ Sparkles' },
];

const AgentIdentityStep = ({ agentData, updateAgentData, errors = {} }) => {
  const handleChange = (field, value) => {
    updateAgentData({ [field]: value });
  };

  return (
    <div style={{ maxWidth: 800, margin: '0 auto' }}>
      <div style={{ marginBottom: 32 }}>
        <h2 style={{ color: '#61dafb', fontSize: 28, margin: 0, marginBottom: 8 }}>
          Define Your Agent
        </h2>
        <p style={{ color: '#D8DEE9', fontSize: 16, margin: 0, opacity: 0.8 }}>
          Start by giving your AI agent a unique identity and purpose. This helps define its personality and role.
        </p>
      </div>

      {/* Error Display */}
      {(errors.name || errors.description) && (
        <div style={{
          padding: 12,
          backgroundColor: '#BF616A20',
          border: '1px solid #BF616A',
          borderRadius: 6,
          marginBottom: 16,
          color: '#BF616A'
        }}>
          <strong>⚠️ Please fix the following errors:</strong>
          <ul style={{ margin: '8px 0 0 20px', padding: 0 }}>
            {errors.name && <li>{errors.name}</li>}
            {errors.description && <li>{errors.description}</li>}
          </ul>
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24, marginBottom: 32 }}>
        {/* Agent Name */}
        <Input
          label="Agent Name"
          placeholder="e.g., CustomerBot, DataAnalyzer, CodeHelper"
          value={agentData.name}
          onChange={(e) => handleChange('name', e.target.value)}
          error={errors.name}
          required
          hint="Choose a memorable name that reflects your agent's purpose"
        />

        {/* Avatar */}
        <Select
          label="Avatar"
          placeholder="Choose an avatar..."
          value={agentData.avatar}
          onChange={(e) => handleChange('avatar', e.target.value)}
          options={avatarOptions}
          hint="Visual representation for your agent"
        />
      </div>

      {/* Description */}
      <div style={{ marginBottom: 32 }}>
        <TextArea
          label="Description"
          placeholder="Describe what your agent does and how it helps users..."
          value={agentData.description}
          onChange={(e) => handleChange('description', e.target.value)}
          error={errors.description}
          required
          rows={3}
          hint="A clear description helps others understand your agent's capabilities"
        />
      </div>

      {/* Use Case */}
      <div style={{ marginBottom: 32 }}>
        <Select
          label="Primary Use Case"
          placeholder="Select the main purpose..."
          value={agentData.useCase}
          onChange={(e) => handleChange('useCase', e.target.value)}
          options={useCaseOptions}
          error={errors.useCase}
          required
          hint="This helps optimize the agent's configuration and suggests relevant tools"
        />
      </div>

      {/* Use Case Examples */}
      <Card title="💡 Use Case Examples" padding="medium" style={{ marginBottom: 32 }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: 16 }}>
          <div>
            <h4 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 8px', fontWeight: 600 }}>
              Customer Support
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
              Handle customer inquiries, provide product information, and resolve common issues
            </p>
          </div>
          <div>
            <h4 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 8px', fontWeight: 600 }}>
              Data Analysis
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
              Process datasets, generate insights, and create visualizations from data
            </p>
          </div>
          <div>
            <h4 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 8px', fontWeight: 600 }}>
              Code Assistant
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
              Help with code review, debugging, and generating code snippets
            </p>
          </div>
        </div>
      </Card>

      {/* Preview */}
      {agentData.name && (
        <Card title="🔍 Agent Preview" padding="medium">
          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <div style={{ fontSize: 48 }}>
              {agentData.avatar || '🤖'}
            </div>
            <div>
              <h3 style={{ color: '#61dafb', fontSize: 20, margin: 0, marginBottom: 4 }}>
                {agentData.name}
              </h3>
              {agentData.description && (
                <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                  {agentData.description}
                </p>
              )}
              {agentData.useCase && (
                <div style={{ marginTop: 8 }}>
                  <span style={{
                    background: '#A3BE8C20',
                    color: '#A3BE8C',
                    padding: '4px 8px',
                    borderRadius: 4,
                    fontSize: 12,
                    fontWeight: 600,
                  }}>
                    {useCaseOptions.find(opt => opt.value === agentData.useCase)?.label || agentData.useCase}
                  </span>
                </div>
              )}
            </div>
          </div>
        </Card>
      )}
    </div>
  );
};

export default AgentIdentityStep; 