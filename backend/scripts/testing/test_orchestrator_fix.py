#!/usr/bin/env python3
"""
Test script to verify that orchestrator logic is NOT used in multi-agent structure
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.strands_code_generator import StrandsCodeGenerator

def test_orchestrator_fix():
    """Test that orchestrator logic is not used in multi-agent structure"""
    print("🧪 Testing Orchestrator Logic Fix...")
    
    # Create code generator
    generator = StrandsCodeGenerator()
    
    # Sample multi-agent workflow data
    workflow_data = {
        'id': 'test-workflow-123',
        'name': 'Test Multi-Agent Workflow',
        'description': 'A test multi-agent workflow for verification',
        'agents': [
            {
                'id': 'agent-1',
                'name': 'Research Agent',
                'description': 'Agent for research tasks',
                'systemPrompt': 'You are a research assistant. Help with finding and analyzing information.',
                'modelProvider': 'bedrock',
                'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
                'region': 'us-west-2',
                'temperature': 0.7,
                'maxTokens': 4096,
                'topP': 0.8,
                'streaming': True,
                'selectedTools': ['web_search'],
                'customTools': [],
                'marketplaceTools': []
            },
            {
                'id': 'agent-2',
                'name': 'Writing Agent',
                'description': 'Agent for writing tasks',
                'systemPrompt': 'You are a writing assistant. Help with creating and editing content.',
                'modelProvider': 'bedrock',
                'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
                'region': 'us-west-2',
                'temperature': 0.8,
                'maxTokens': 4096,
                'topP': 0.9,
                'streaming': True,
                'selectedTools': ['rss'],
                'customTools': [
                    {
                        'name': 'Custom Writing Tool',
                        'description': 'A custom tool for writing',
                        'code': '@tool\ndef custom_writing_tool(content: str):\n    """Custom writing tool"""\n    return f"Processed: {content}"'
                    }
                ],
                'marketplaceTools': []
            }
        ]
    }
    
    try:
        # Generate multi-agent workflow code
        code_files = generator.generate_complete_workflow(workflow_data)
        
        print(f"✅ Generated {len(code_files)} files")
        
        # Check that each agent has the correct single-agent structure
        research_agent_tools = code_files.get('research_agent/tools/tools.py', '')
        writing_agent_tools = code_files.get('writing_agent/tools/tools.py', '')
        
        print("\n🔍 Checking Research Agent Tools:")
        print("   Expected: Single-agent tools (custom tools, marketplace tools)")
        print("   Actual: ", end="")
        
        # Check if research agent tools contains orchestrator logic
        if 'from strands import tool' in research_agent_tools and 'custom_writing_tool' not in research_agent_tools:
            print("✅ Correct - Single-agent tools")
        else:
            print("❌ Wrong - Contains orchestrator logic")
            return False
        
        print("\n🔍 Checking Writing Agent Tools:")
        print("   Expected: Single-agent tools (custom tools, marketplace tools)")
        print("   Actual: ", end="")
        
        # Check if writing agent tools contains orchestrator logic
        if 'custom_writing_tool' in writing_agent_tools and 'from strands import tool' in writing_agent_tools:
            print("✅ Correct - Single-agent tools with custom tool")
        else:
            print("❌ Wrong - Missing custom tool or contains orchestrator logic")
            return False
        
        # Check that no agent has orchestrator-specific imports
        research_agent_main = code_files.get('research_agent/agents/research_agent.py', '')
        writing_agent_main = code_files.get('writing_agent/agents/writing_agent.py', '')
        
        print("\n🔍 Checking Agent Main Files:")
        
        # Check for orchestrator-specific patterns
        orchestrator_patterns = [
            'orchestrator',
            'tool_agent',
            'from ...',
            'Agent as Tools',
            'coordinate tool agents'
        ]
        
        for pattern in orchestrator_patterns:
            if pattern in research_agent_main:
                print(f"   ❌ Research agent contains orchestrator pattern: '{pattern}'")
                return False
            if pattern in writing_agent_main:
                print(f"   ❌ Writing agent contains orchestrator pattern: '{pattern}'")
                return False
        
        print("   ✅ No orchestrator patterns found in agent main files")
        
        # Check that each agent has the correct single-agent structure
        print("\n🔍 Checking Agent Structure:")
        
        # Research agent should have its own tools, not wrapped agent tools
        if 'web_search' in research_agent_main and 'custom_writing_tool' not in research_agent_main:
            print("   ✅ Research agent has correct single-agent structure")
        else:
            print("   ❌ Research agent has wrong structure")
            return False
        
        # Writing agent should have its own tools, not wrapped agent tools
        if 'rss' in writing_agent_main and 'custom_writing_tool' in writing_agent_main:
            print("   ✅ Writing agent has correct single-agent structure")
        else:
            print("   ❌ Writing agent has wrong structure")
            return False
        
        print("\n🎉 Orchestrator logic fix test passed!")
        print("✅ All agents have correct single-agent structure")
        print("✅ No orchestrator logic is being used")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

if __name__ == "__main__":
    success = test_orchestrator_fix()
    sys.exit(0 if success else 1)
