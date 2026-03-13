#!/usr/bin/env python3
"""
Test script to verify updated multi-agent code generation
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.strands_code_generator import StrandsCodeGenerator

def test_updated_multi_agent_generation():
    """Test updated multi-agent code generation with single-agent structure"""
    print("🧪 Testing Updated Multi-Agent Code Generation...")
    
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
        
        print(f"✅ Generated {len(code_files)} files:")
        for filename in sorted(code_files.keys()):
            print(f"   📄 {filename}")
        
        # Check for expected files
        expected_files = [
            'main.py',
            '.env',
            'requirements.txt',
            'README.md',
            # Research Agent files
            'research_agent/agents/research_agent.py',
            'research_agent/tools/__init__.py',
            'research_agent/tools/tools.py',
            'research_agent/utils/__init__.py',
            'research_agent/utils/mcp_utils.py',
            'research_agent/utils/memory_utils.py',
            'research_agent/utils/iam.py',
            'research_agent/utils/auth_utils.py',
            'research_agent/main.py',
            'research_agent/requirements.txt',
            'research_agent/.env',
            'research_agent/README.md',
            # Writing Agent files
            'writing_agent/agents/writing_agent.py',
            'writing_agent/tools/__init__.py',
            'writing_agent/tools/tools.py',
            'writing_agent/utils/__init__.py',
            'writing_agent/utils/mcp_utils.py',
            'writing_agent/utils/memory_utils.py',
            'writing_agent/utils/iam.py',
            'writing_agent/utils/auth_utils.py',
            'writing_agent/main.py',
            'writing_agent/requirements.txt',
            'writing_agent/.env',
            'writing_agent/README.md'
        ]
        
        missing_files = []
        for expected_file in expected_files:
            if expected_file not in code_files:
                missing_files.append(expected_file)
        
        if missing_files:
            print(f"❌ Missing files: {missing_files}")
            return False
        else:
            print("✅ All expected files generated!")
        
        # Check main.py content
        main_content = code_files.get('main.py', '')
        if 'Test_Multi-Agent_WorkflowWorkflow' in main_content:
            print("✅ Main.py contains correct workflow class")
        else:
            print("❌ Main.py missing workflow class")
            return False
        
        # Check research agent files
        research_agent_content = code_files.get('research_agent/agents/research_agent.py', '')
        if 'research_agent_agent = Agent(' in research_agent_content:
            print("✅ Research agent file contains correct agent creation")
        else:
            print("❌ Research agent file missing agent creation")
            return False
        
        # Check writing agent files
        writing_agent_content = code_files.get('writing_agent/agents/writing_agent.py', '')
        if 'writing_agent_agent = Agent(' in writing_agent_content:
            print("✅ Writing agent file contains correct agent creation")
        else:
            print("❌ Writing agent file missing agent creation")
            return False
        
        # Check that each agent has complete single-agent structure
        research_agent_files = [f for f in code_files.keys() if f.startswith('research_agent/')]
        writing_agent_files = [f for f in code_files.keys() if f.startswith('writing_agent/')]
        
        print(f"✅ Research agent has {len(research_agent_files)} files (complete single-agent structure)")
        print(f"✅ Writing agent has {len(writing_agent_files)} files (complete single-agent structure)")
        
        # Check that global config files are NOT present
        global_config_files = ['workflow_config.json', 'agent_registry.json', 'deployment_config.json']
        found_config_files = [f for f in global_config_files if f in code_files]
        
        if found_config_files:
            print(f"❌ Global config files found (should be removed): {found_config_files}")
            return False
        else:
            print("✅ Global config files correctly removed")
        
        print("🎉 Updated multi-agent generation test passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

if __name__ == "__main__":
    success = test_updated_multi_agent_generation()
    sys.exit(0 if success else 1)
