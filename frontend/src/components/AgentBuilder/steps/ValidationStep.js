import React, { useState, useEffect, useCallback } from 'react';
import { Card, Button } from '../../ui';

export default function ValidationStep({ agentData, updateAgentData, onNext, onPrevious }) {
  const [validationResults, setValidationResults] = useState({
    identity: { valid: false, issues: [] },
    prompt: { valid: false, issues: [] },
    model: { valid: false, issues: [] },
    tools: { valid: false, issues: [] },
    safety: { valid: false, issues: [] },
    performance: { valid: false, issues: [] }
  });

  const [isValidating, setIsValidating] = useState(false);

  // Memoize validation functions to prevent unnecessary re-renders
  const validateIdentity = useCallback(() => {
    const issues = [];
    
    if (!agentData.name?.trim()) {
      issues.push('Agent name is required');
    } else if (agentData.name.length < 3) {
      issues.push('Agent name should be at least 3 characters');
    }
    
    if (!agentData.description?.trim()) {
      issues.push('Agent description is required');
    } else if (agentData.description.length < 10) {
      issues.push('Agent description should be at least 10 characters');
    }
    
    return {
      valid: issues.length === 0,
      issues
    };
  }, [agentData.name, agentData.description]);

  const validatePrompt = useCallback(() => {
    const issues = [];
    
    if (!agentData.systemPrompt?.trim()) {
      issues.push('System prompt is required');
    } else if (agentData.systemPrompt.length < 20) {
      issues.push('System prompt should be more detailed');
    }
    
    return {
      valid: issues.length === 0,
      issues
    };
  }, [agentData.systemPrompt]);

  const validateModel = useCallback(() => {
    const issues = [];
    
    if (!agentData.modelProvider) {
      issues.push('Model provider must be selected');
    }
    
    if (!agentData.modelName) {
      issues.push('Model must be selected');
    }
    
    return {
      valid: issues.length === 0,
      issues
    };
  }, [agentData.modelProvider, agentData.modelName]);

  const validateTools = useCallback(() => {
    const issues = [];
    
    if (!agentData.tools || agentData.tools.length === 0) {
      issues.push('At least one tool should be selected');
    }
    
    return {
      valid: issues.length === 0,
      issues
    };
  }, [agentData.tools]);

  const validateSafety = useCallback(() => {
    const issues = [];
    
    // Add safety validation logic here
    if (!agentData.safetySettings) {
      issues.push('Safety settings should be configured');
    }
    
    return {
      valid: issues.length === 0,
      issues
    };
  }, [agentData.safetySettings]);

  const validatePerformance = useCallback(() => {
    const issues = [];
    
    // Add performance validation logic here
    if (!agentData.performanceSettings) {
      issues.push('Performance settings should be configured');
    }
    
    return {
      valid: issues.length === 0,
      issues
    };
  }, [agentData.performanceSettings]);

  const validateConfiguration = useCallback(() => {
    setIsValidating(true);
    
    // Simulate validation process
    setTimeout(() => {
      const results = {
        identity: validateIdentity(),
        prompt: validatePrompt(),
        model: validateModel(),
        tools: validateTools(),
        safety: validateSafety(),
        performance: validatePerformance()
      };
      
      setValidationResults(results);
      updateAgentData({ validated: Object.values(results).every(r => r.valid) });
      setIsValidating(false);
    }, 1500);
  }, [validateIdentity, validatePrompt, validateModel, validateTools, validateSafety, validatePerformance, updateAgentData]);

  useEffect(() => {
    validateConfiguration();
  }, [validateConfiguration]);

  const getValidationIcon = (result) => {
    if (isValidating) return '⏳';
    return result.valid ? '✅' : result.issues.length > 0 ? '⚠️' : '❌';
  };

  const getValidationColor = (result) => {
    if (isValidating) return '#81A1C1';
    return result.valid ? '#A3BE8C' : '#EBCB8B';
  };

  const overallValid = Object.values(validationResults).every(r => r.valid);
  const criticalIssues = Object.values(validationResults).filter(r => !r.valid).length;

  return (
    <div style={{ maxWidth: 800, margin: '0 auto' }}>
      <div style={{ marginBottom: 32 }}>
        <h2 style={{ color: '#61dafb', fontSize: 28, margin: 0, marginBottom: 8 }}>
          Review & Validate
        </h2>
        <p style={{ color: '#D8DEE9', fontSize: 16, margin: 0, opacity: 0.8 }}>
          Review your agent configuration and resolve any issues before deployment.
        </p>
      </div>

      {/* Overall Status */}
      <Card padding="large" style={{ marginBottom: 32, background: overallValid ? '#A3BE8C10' : '#EBCB8B10' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <div style={{ fontSize: 48 }}>
            {isValidating ? '⏳' : overallValid ? '✅' : '⚠️'}
          </div>
          <div>
            <h3 style={{ 
              color: isValidating ? '#81A1C1' : overallValid ? '#A3BE8C' : '#EBCB8B', 
              fontSize: 24, 
              margin: 0, 
              marginBottom: 4 
            }}>
              {isValidating ? 'Validating Configuration...' : 
               overallValid ? 'Configuration Valid' : 
               `${criticalIssues} Issue${criticalIssues !== 1 ? 's' : ''} Found`}
            </h3>
            <p style={{ color: '#D8DEE9', fontSize: 16, margin: 0, opacity: 0.8 }}>
              {isValidating ? 'Please wait while we validate your agent settings.' :
               overallValid ? 'Your agent is ready for deployment!' : 
               'Please review and fix the issues below before proceeding.'}
            </p>
          </div>
        </div>
      </Card>

      {/* Validation Results */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: 16, marginBottom: 32 }}>
        {[
          { key: 'identity', title: 'Agent Identity', description: 'Name, description, and use case' },
          { key: 'prompt', title: 'System Prompt', description: 'Prompt quality and structure' },
          { key: 'model', title: 'Model Configuration', description: 'Provider, model, and parameters' },
          { key: 'tools', title: 'Tools & Capabilities', description: 'Tool selection and compatibility' },
          { key: 'safety', title: 'Safety & Compliance', description: 'Guardrails and security measures' },
          { key: 'performance', title: 'Performance Optimization', description: 'Configuration efficiency' }
        ].map(section => (
          <Card key={section.key} padding="medium">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 12, flex: 1 }}>
                <div style={{ 
                  fontSize: 24, 
                  color: getValidationColor(validationResults[section.key]) 
                }}>
                  {getValidationIcon(validationResults[section.key])}
                </div>
                <div style={{ flex: 1 }}>
                  <h4 style={{ color: '#ECEFF4', fontSize: 16, margin: 0, marginBottom: 4 }}>
                    {section.title}
                  </h4>
                  <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                    {section.description}
                  </p>
                  {validationResults[section.key].issues.length > 0 && (
                    <div style={{ marginTop: 8 }}>
                      {validationResults[section.key].issues.map((issue, index) => (
                        <div
                          key={index}
                          style={{
                            color: '#EBCB8B',
                            fontSize: 13,
                            marginBottom: 4,
                            display: 'flex',
                            alignItems: 'center',
                            gap: 6
                          }}
                        >
                          <span>•</span>
                          <span>{issue}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </div>
          </Card>
        ))}
      </div>

      {/* Agent Summary */}
      <Card title="🤖 Agent Summary" padding="medium" style={{ marginBottom: 32 }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 16 }}>
          <div>
            <h4 style={{ color: '#61dafb', fontSize: 14, margin: 0, marginBottom: 4 }}>
              {agentData.avatar || '🤖'} {agentData.name || 'Unnamed Agent'}
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: 0, opacity: 0.8 }}>
              {agentData.useCase || 'No use case specified'}
            </p>
          </div>
          <div>
            <h4 style={{ color: '#A3BE8C', fontSize: 14, margin: 0, marginBottom: 4 }}>
              Model Provider
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: 0, opacity: 0.8 }}>
              {agentData.provider || 'Not selected'} - {agentData.model || 'No model'}
            </p>
          </div>
          <div>
            <h4 style={{ color: '#EBCB8B', fontSize: 14, margin: 0, marginBottom: 4 }}>
              Tools Selected
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: 0, opacity: 0.8 }}>
              {(agentData.selectedTools || []).length} tool{(agentData.selectedTools || []).length !== 1 ? 's' : ''}
            </p>
          </div>
          <div>
            <h4 style={{ color: '#B48EAD', fontSize: 14, margin: 0, marginBottom: 4 }}>
              Runtime
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: 0, opacity: 0.8 }}>
              {agentData.runtime === 'agentcore' ? 'AgentCore' : 'Strands'} Runtime
            </p>
          </div>
        </div>
      </Card>

      {/* Re-validate Button */}
      <div style={{ textAlign: 'center' }}>
        <Button
          variant="outline"
          onClick={validateConfiguration}
          loading={isValidating}
          disabled={isValidating}
        >
          {isValidating ? 'Validating...' : 'Re-validate Configuration'}
        </Button>
      </div>
    </div>
  );
}; 