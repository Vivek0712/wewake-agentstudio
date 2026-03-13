// Test the topology-based logic for determining multi-agent workflows

// Test cases
const testCases = [
  {
    name: "Single Agent - No Topology",
    workflow: {
      type: 'agent',
      agents: [{ name: 'Agent 1' }],
      configuration: {}
    },
    expected: false
  },
  {
    name: "Single Agent - Agent as Tools Topology",
    workflow: {
      type: 'workflow',
      agents: [{ name: 'Agent 1' }],
      configuration: { topology: 'agent-as-tools' }
    },
    expected: true
  },
  {
    name: "Multiple Agents - No Topology",
    workflow: {
      type: 'workflow',
      agents: [{ name: 'Agent 1' }, { name: 'Agent 2' }],
      configuration: {}
    },
    expected: false
  },
  {
    name: "Multiple Agents - Agent as Tools Topology",
    workflow: {
      type: 'workflow',
      agents: [{ name: 'Agent 1' }, { name: 'Agent 2' }],
      configuration: { topology: 'agent-as-tools' }
    },
    expected: true
  },
  {
    name: "Multiple Agents - Swarm Topology",
    workflow: {
      type: 'workflow',
      agents: [{ name: 'Agent 1' }, { name: 'Agent 2' }],
      configuration: { topology: 'swarm' }
    },
    expected: true
  }
];

// Test function
function testTopologyLogic() {
  console.log("🧪 Testing Topology-Based Multi-Agent Logic...\n");
  
  testCases.forEach((testCase, index) => {
    const topology = testCase.workflow?.configuration?.topology;
    const isMultiAgent = topology === 'agent-as-tools' || topology === 'swarm';
    
    const passed = isMultiAgent === testCase.expected;
    
    console.log(`Test ${index + 1}: ${testCase.name}`);
    console.log(`  Agents: ${testCase.workflow.agents.length}`);
    console.log(`  Topology: ${topology || 'none'}`);
    console.log(`  Expected: ${testCase.expected}`);
    console.log(`  Actual: ${isMultiAgent}`);
    console.log(`  Result: ${passed ? '✅ PASS' : '❌ FAIL'}\n`);
  });
  
  console.log("🎉 Topology logic test completed!");
}

// Run the test
testTopologyLogic();
