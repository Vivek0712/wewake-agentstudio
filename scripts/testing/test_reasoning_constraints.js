// Test file to demonstrate reasoning constraints validation
// This simulates the behavior of the ModelCapabilitiesStep component

const agentData = {
  temperature: 0.7,
  topP: 0.8,
  maxTokens: 4096,
  modelCapabilities: {
    reasoning: {
      enabled: true,
      budgetTokens: 4096
    }
  }
};

// Validation function (same as in the component)
const validateReasoningConstraints = (capabilities) => {
  const reasoningEnabled = capabilities.reasoning && typeof capabilities.reasoning === 'object' && capabilities.reasoning.enabled;
  
  if (reasoningEnabled) {
    const budgetTokens = capabilities.reasoning.budgetTokens || 4096;
    const currentMaxTokens = agentData.maxTokens || 4096;
    const currentTopP = agentData.topP || 0.8;
    const currentTemperature = agentData.temperature || 0.7;
    
    const constraints = {
      warnings: [],
      changes: {}
    };
    
    // Rule 1: top_p must be >= 0.95 when thinking is enabled
    if (currentTopP < 0.95) {
      constraints.warnings.push(`top_p must be ≥ 0.95 (current: ${currentTopP})`);
      constraints.changes.topP = 0.95;
    }
    
    // Rule 2: temperature may only be set to 1 when thinking is enabled
    if (currentTemperature !== 1) {
      constraints.warnings.push(`temperature must be 1.0 (current: ${currentTemperature})`);
      constraints.changes.temperature = 1;
    }
    
    // Rule 3: max_tokens must be greater than thinking.budget_tokens
    if (currentMaxTokens <= budgetTokens) {
      const newMaxTokens = budgetTokens + 1024;
      constraints.warnings.push(`max_tokens must be > ${budgetTokens} (current: ${currentMaxTokens})`);
      constraints.changes.maxTokens = newMaxTokens;
    }
    
    return constraints;
  }
  
  return { warnings: [], changes: {} };
};

// Test the validation
console.log('🧠 Testing Reasoning Constraints Validation');
console.log('Current agent data:', agentData);

const constraints = validateReasoningConstraints(agentData.modelCapabilities);

console.log('\n📋 Validation Results:');
console.log('Warnings:', constraints.warnings);
console.log('Required Changes:', constraints.changes);

if (constraints.warnings.length > 0) {
  console.log('\n🎯 UI would show:');
  console.log('- Yellow warning box with constraint details');
  console.log('- "Apply Changes" button to automatically fix the issues');
  console.log('- When clicked, would update agentData with:', constraints.changes);
} else {
  console.log('\n✅ All constraints are satisfied!');
}

// Simulate applying changes
if (Object.keys(constraints.changes).length > 0) {
  console.log('\n🔧 Applying Changes...');
  const updatedAgentData = { ...agentData, ...constraints.changes };
  console.log('Updated agent data:', updatedAgentData);
  
  // Re-validate to confirm fixes
  const newConstraints = validateReasoningConstraints(updatedAgentData.modelCapabilities);
  console.log('\n✅ After applying changes:');
  console.log('Warnings remaining:', newConstraints.warnings.length);
  console.log('All constraints satisfied:', newConstraints.warnings.length === 0);
}
