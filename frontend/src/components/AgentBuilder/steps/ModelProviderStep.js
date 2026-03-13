import React, { useState } from 'react';
import { Input, Card } from '../../ui';

// Bedrock Models Catalog
const BEDROCK_MODELS = [
  {
    id: 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
    name: 'Claude 3.7 Sonnet',
    provider: 'Anthropic',
    description: 'Latest Claude 3.7 model with excellent reasoning and coding capabilities',
    category: 'general',
    features: ['reasoning', 'coding', 'multimodal'],
    maxTokens: 4096,
    defaultTemperature: 0.7
  },
  {
    id: 'anthropic.claude-3-5-sonnet-20241022-v1:0',
    name: 'Claude 3.5 Sonnet',
    provider: 'Anthropic',
    description: 'Fast and efficient Claude model for general tasks',
    category: 'general',
    features: ['reasoning', 'coding'],
    maxTokens: 4096,
    defaultTemperature: 0.7
  },
  {
    id: 'anthropic.claude-3-haiku-20240307-v1:0',
    name: 'Claude 3 Haiku',
    provider: 'Anthropic',
    description: 'Fast and cost-effective model for simple tasks',
    category: 'general',
    features: ['fast', 'cost-effective'],
    maxTokens: 4096,
    defaultTemperature: 0.7
  },
  {
    id: 'us.amazon.nova-premier-v1:0',
    name: 'Amazon Nova Premier',
    provider: 'Amazon',
    description: 'Amazon\'s most capable model for complex reasoning',
    category: 'general',
    features: ['reasoning', 'coding', 'multimodal'],
    maxTokens: 8192,
    defaultTemperature: 0.7
  },
  {
    id: 'us.amazon.nova-sonnet-v1:0',
    name: 'Amazon Nova Sonnet',
    provider: 'Amazon',
    description: 'Balanced performance and cost for most use cases',
    category: 'general',
    features: ['reasoning', 'coding'],
    maxTokens: 4096,
    defaultTemperature: 0.7
  },
  {
    id: 'amazon.nova-lite-v1:0',
    name: 'Amazon Nova Lite',
    provider: 'Amazon',
    description: 'Lightweight and cost-effective model for simple tasks',
    category: 'general',
    features: ['fast', 'cost-effective'],
    maxTokens: 4096,
    defaultTemperature: 0.7
  },
  {
    id: 'us.meta.llama3-2-90b-instruct-v1:0',
    name: 'Llama 3.2 90B',
    provider: 'Meta',
    description: 'Large open model with excellent performance',
    category: 'general',
    features: ['reasoning', 'coding'],
    maxTokens: 4096,
    defaultTemperature: 0.7
  },
  {
    id: 'us.meta.llama3-2-70b-instruct-v1:0',
    name: 'Llama 3.2 70B',
    provider: 'Meta',
    description: 'Efficient large model for general tasks',
    category: 'general',
    features: ['reasoning', 'coding'],
    maxTokens: 4096,
    defaultTemperature: 0.7
  }
];

const ModelProviderStep = ({ agentData, updateAgentData, errors = {} }) => {
  const [selectedModel, setSelectedModel] = useState(
    BEDROCK_MODELS.find(m => m.id === agentData.modelId) || BEDROCK_MODELS[0]
  );

  // Initialize default values if not set
  React.useEffect(() => {
    if (!agentData.modelId) {
      const defaultModel = BEDROCK_MODELS[0];
      updateAgentData({
        modelId: defaultModel.id,
        temperature: agentData.temperature ?? 0.3,
        maxTokens: agentData.maxTokens ?? defaultModel.maxTokens,
        topP: agentData.topP ?? 0.8,
        region: agentData.region || 'us-east-1',
        stopSequences: agentData.stopSequences || ''
      });
    }
  }, [agentData.modelId, agentData.temperature, agentData.maxTokens, agentData.topP, agentData.region, agentData.stopSequences, updateAgentData]);

  // Keep selectedModel in sync with agentData
  React.useEffect(() => {
    const model = BEDROCK_MODELS.find(m => m.id === agentData.modelId);
    if (model && model.id !== selectedModel?.id) {
      setSelectedModel(model);
    }
  }, [agentData.modelId, selectedModel?.id]);

  const handleModelChange = (modelId) => {
    const model = BEDROCK_MODELS.find(m => m.id === modelId);
    if (!model) return;
    
    setSelectedModel(model);
    // Update agentData with selected model's ID and configurations
    updateAgentData({
      modelId: modelId,
      temperature: agentData.temperature ?? model.defaultTemperature,
      maxTokens: agentData.maxTokens ?? model.maxTokens,
      // Preserve other settings if they exist, otherwise use defaults
      topP: agentData.topP ?? 0.8,
      region: agentData.region || 'us-east-1',
      streaming: agentData.streaming !== false,
      stopSequences: agentData.stopSequences || ''
    });
  };

  const handleChange = (field, value) => {
    updateAgentData({ [field]: value });
  };

  const handleSliderChange = (field, value) => {
    updateAgentData({ [field]: parseFloat(value) });
  };

  const handleCheckboxChange = (field, checked) => {
    updateAgentData({ [field]: checked });
  };

  return (
    <div style={{ maxWidth: 1000, margin: '0 auto' }}>
      <div style={{ marginBottom: 32 }}>
        <h2 style={{ color: '#61dafb', fontSize: 28, margin: 0, marginBottom: 8 }}>
          Choose Model Provider
        </h2>
        <p style={{ color: '#D8DEE9', fontSize: 16, margin: 0, opacity: 0.8 }}>
          Select the AI model provider and specific model that will power your agent. Different providers offer different capabilities and pricing.
        </p>
        <div style={{ 
          marginTop: 12, 
          padding: 12, 
          backgroundColor: '#A3BE8C20', 
          border: '1px solid #A3BE8C', 
          borderRadius: 6 
        }}>
          <p style={{ color: '#A3BE8C', fontSize: 14, margin: 0, fontWeight: 600 }}>
            ✅ Currently Supported: AWS Bedrock Models
          </p>
          <p style={{ color: '#D8DEE9', fontSize: 13, margin: '4px 0 0', opacity: 0.8 }}>
            Other providers (OpenAI, Google, etc.) will be available in future updates.
          </p>
        </div>
      </div>

      {/* Debug Information (Development Only) */}
      {process.env.NODE_ENV === 'development' && (
        <div style={{
          marginBottom: 16,
          padding: 12,
          backgroundColor: '#2E3440',
          border: '1px solid #3B4252',
          borderRadius: 6,
          fontSize: 12,
          color: '#D8DEE9'
        }}>
          <strong>🔧 Debug Info:</strong>
          <div>Model ID: {agentData.modelId || 'Not set'}</div>
          <div>Temperature: {agentData.temperature || 'Not set'}</div>
          <div>Top P: {agentData.topP || 'Not set'}</div>
          <div>Max Tokens: {agentData.maxTokens || 'Not set'}</div>
          <div>Region: {agentData.region || 'Not set'}</div>

          <div>Stop Sequences: {agentData.stopSequences || 'Not set'}</div>
        </div>
      )}

      {/* Error Display */}
      {(errors.modelProvider || errors.modelId) && (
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
            {errors.modelProvider && <li>{errors.modelProvider}</li>}
            {errors.modelId && <li>{errors.modelId}</li>}
          </ul>
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 32 }}>
        {/* Left Column - Model Selection */}
        <div>
          <Card title="🤖 Select Model" padding="medium" style={{ marginBottom: 24 }}>
            <div style={{ marginBottom: 16 }}>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                Choose from available Bedrock models. Each model has different capabilities and pricing.
              </p>
      </div>

            <div style={{ display: 'grid', gap: 12 }}>
              {BEDROCK_MODELS.map((model) => (
                <div
                key={model.id}
                onClick={() => handleModelChange(model.id)}
                style={{
                    padding: 16,
                    border: agentData.modelId === model.id ? '2px solid #61dafb' : '1px solid #3B4252',
                    borderRadius: 8,
                    background: agentData.modelId === model.id ? '#61dafb10' : '#2E3440',
                  cursor: 'pointer',
                    transition: 'all 0.2s ease'
                }}
              >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 8 }}>
                  <div>
                      <h4 style={{ color: '#61dafb', fontSize: 16, margin: 0, marginBottom: 4 }}>
                      {model.name}
                    </h4>
                      <p style={{ color: '#D8DEE9', fontSize: 12, margin: 0, opacity: 0.8 }}>
                        {model.provider}
                      </p>
                    </div>
                    <div style={{
                      width: 20,
                      height: 20,
                      borderRadius: '50%',
                      border: '2px solid #61dafb',
                      background: agentData.modelId === model.id ? '#61dafb' : 'transparent',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center'
                    }}>
                      {agentData.modelId === model.id && (
                        <div style={{
                          width: 8,
                          height: 8,
                          borderRadius: '50%',
                          background: '#181A20'
                        }} />
                      )}
                    </div>
                  </div>
                  
                  <p style={{ color: '#D8DEE9', fontSize: 13, margin: '0 0 8px', opacity: 0.8 }}>
                      {model.description}
                    </p>
                  
                  <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                    {model.features.map((feature) => (
                      <span
                        key={feature}
                        style={{
                          background: '#3B4252',
                          color: '#D8DEE9',
                          padding: '4px 8px',
                          borderRadius: 4,
                          fontSize: 11,
                          fontWeight: 600
                        }}
                      >
                        {feature}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
                </div>
              </Card>

          {/* Model Information */}
          {selectedModel && (
            <Card title="📊 Model Information" padding="medium">
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                <div>
                  <h4 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 8px', fontWeight: 600 }}>
                    Model Details
                  </h4>
                  <div style={{ color: '#D8DEE9', fontSize: 13 }}>
                    <p style={{ margin: '4px 0' }}><strong>Name:</strong> {selectedModel.name}</p>
                    <p style={{ margin: '4px 0' }}><strong>Provider:</strong> {selectedModel.provider}</p>
                    <p style={{ margin: '4px 0' }}><strong>Max Tokens:</strong> {selectedModel.maxTokens.toLocaleString()}</p>
                    <p style={{ margin: '4px 0' }}><strong>Category:</strong> {selectedModel.category}</p>
                  </div>
                </div>
                
                <div>
                  <h4 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 8px', fontWeight: 600 }}>
                    Features
                  </h4>
                  <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                    {selectedModel.features.map((feature) => (
                      <span
                        key={feature}
                        style={{
                          background: '#A3BE8C20',
                          color: '#A3BE8C',
                          padding: '4px 8px',
                          borderRadius: 4,
                          fontSize: 11,
                          fontWeight: 600
                        }}
                      >
                        {feature}
                      </span>
            ))}
          </div>
                </div>
              </div>
            </Card>
          )}
        </div>

        {/* Right Column - Model Configuration */}
        <div>
          <Card title="⚙️ Model Configuration" padding="medium" style={{ marginBottom: 24 }}>
            <div style={{ display: 'grid', gap: 16 }}>
              <div>
                <label style={{ 
                  display: 'block', 
                  color: '#D8DEE9', 
                  fontSize: 14, 
                  marginBottom: 8,
                  fontWeight: 600
                }}>
                  Model ID
                </label>
                <input
                  type="text"
                  value={agentData.modelId || selectedModel?.id || ''}
                  onChange={(e) => {
                    handleChange('modelId', e.target.value);
                    // Update selected model if the entered ID matches a model in the catalog
                    const matchedModel = BEDROCK_MODELS.find(m => m.id === e.target.value);
                    if (matchedModel) {
                      setSelectedModel(matchedModel);
                      // Sync configurations if model matches
                      updateAgentData({
                        modelId: e.target.value,
                        temperature: agentData.temperature || matchedModel.defaultTemperature,
                        maxTokens: agentData.maxTokens || matchedModel.maxTokens
                      });
                    }
                  }}
                  style={{
                    width: '100%',
                    padding: '12px 16px',
                    borderRadius: 8,
                    border: errors.modelId ? '2px solid #BF616A' : '1px solid #3B4252',
                    background: '#2E3440',
                    color: '#D8DEE9',
                    fontSize: 14
                  }}
                  placeholder="us.anthropic.claude-3-7-sonnet-20250219-v1:0"
                />
                {errors.modelId && (
                  <span style={{ color: '#BF616A', fontSize: 12, marginTop: 4 }}>
                    {errors.modelId}
                  </span>
            )}
          </div>

              {/* Temperature Slider */}
              <div>
                <label style={{ 
                  display: 'block', 
                  color: '#D8DEE9', 
                  fontSize: 14, 
                  marginBottom: 8,
                  fontWeight: 600
                }}>
                  Temperature: {agentData.temperature}
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={agentData.temperature}
                  onChange={(e) => handleSliderChange('temperature', e.target.value)}
                  style={{
                    width: '100%',
                    height: 6,
                    borderRadius: 3,
                    background: '#3B4252',
                    outline: 'none',
                    cursor: 'pointer'
                  }}
                />
                <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 4 }}>
                  <span style={{ color: '#6B7280', fontSize: 11 }}>Deterministic (0)</span>
                  <span style={{ color: '#6B7280', fontSize: 11 }}>Creative (1)</span>
                </div>
                <p style={{ color: '#6B7280', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                  Controls randomness in responses. Lower values = more focused, higher values = more creative.
                </p>
              </div>

              {/* Top P Slider */}
              <div>
                <label style={{ 
                  display: 'block', 
                  color: '#D8DEE9', 
                  fontSize: 14, 
                  marginBottom: 8,
                  fontWeight: 600
                }}>
                  Top P: {agentData.topP}
                </label>
                <input
                  type="range"
              min="0"
                  max="1"
              step="0.1"
                  value={agentData.topP}
                  onChange={(e) => handleSliderChange('topP', e.target.value)}
                  style={{
                    width: '100%',
                    height: 6,
                    borderRadius: 3,
                    background: '#3B4252',
                    outline: 'none',
                    cursor: 'pointer'
                  }}
                />
                <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 4 }}>
                  <span style={{ color: '#6B7280', fontSize: 11 }}>Focused (0)</span>
                  <span style={{ color: '#6B7280', fontSize: 11 }}>Diverse (1)</span>
                </div>
                <p style={{ color: '#6B7280', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                  Controls diversity via nucleus sampling. Lower values = more focused responses.
                </p>
              </div>

            <Input
              label="Max Tokens"
              type="number"
                value={agentData.maxTokens}
                onChange={(e) => handleChange('maxTokens', parseInt(e.target.value))}
                min={1}
                max={selectedModel.maxTokens}
                hint={`Maximum tokens to generate (max: ${selectedModel.maxTokens})`}
            />

            {/* Streaming Toggle */}
            <div>
              <label style={{ 
                display: 'flex', 
                alignItems: 'center', 
                gap: 8, 
                marginBottom: 8,
                cursor: 'pointer'
              }}>
                <input
                  type="checkbox"
                  checked={agentData.streaming !== false}
                  onChange={(e) => handleCheckboxChange('streaming', e.target.checked)}
                  style={{ margin: 0, borderRadius: 4 }}
                />
                <span style={{ 
                  color: '#D8DEE9', 
                  fontSize: 14, 
                  fontWeight: 600 
                }}>
                  Enable Streaming
                </span>
              </label>
              <p style={{ color: '#6B7280', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                Enable real-time response streaming for better user experience
              </p>
            </div>

            {/* AWS Region */}
            <div>
              <label style={{ 
                display: 'block', 
                color: '#D8DEE9', 
                fontSize: 14, 
                marginBottom: 8,
                fontWeight: 600
              }}>
                AWS Region
              </label>
              <select
                value={agentData.region || 'us-east-1'}
                onChange={(e) => handleChange('region', e.target.value)}
                style={{
                  width: '100%',
                  padding: '12px 16px',
                  borderRadius: 8,
                  border: '1px solid #3B4252',
                  background: '#2E3440',
                  color: '#D8DEE9',
                  fontSize: 14
                }}
              >
                <option value="us-east-1">US East (N. Virginia) - us-east-1</option>
                <option value="us-west-2">US West (Oregon) - us-west-2</option>
                <option value="eu-west-1">Europe (Ireland) - eu-west-1</option>
                <option value="ap-southeast-1">Asia Pacific (Singapore) - ap-southeast-1</option>
              </select>
              <p style={{ color: '#6B7280', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                AWS region where Bedrock is available and configured.
              </p>
            </div>

            {/* Stop Sequences */}
            <div>
              <label style={{ 
                display: 'block', 
                color: '#D8DEE9', 
                fontSize: 14, 
                marginBottom: 8,
                fontWeight: 600
              }}>
                Stop Sequences (Optional)
              </label>
              <input
                type="text"
                value={agentData.stopSequences || ''}
                onChange={(e) => handleChange('stopSequences', e.target.value)}
                style={{
                  width: '100%',
                  padding: '12px 16px',
                  borderRadius: 8,
                  border: '1px solid #3B4252',
                  background: '#2E3440',
                  color: '#D8DEE9',
                  fontSize: 14
                }}
                placeholder="Enter sequences separated by commas (e.g., END, STOP, ###)"
              />
              <p style={{ color: '#6B7280', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                Sequences that will stop generation when encountered.
              </p>
            </div>


          </div>
          </Card>

        </div>
      </div>
    </div>
  );
};

export default ModelProviderStep; 