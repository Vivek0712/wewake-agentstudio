#!/usr/bin/env python3
"""
Test script to verify multi-agent structure matches the specified pattern
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.strands_code_generator import StrandsCodeGenerator

def test_multi_agent_structure():
    """Test that multi-agent structure matches the specified pattern"""
    print("🧪 Testing Multi-Agent Structure Pattern...")
    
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
        
        # Check for expected structure
        expected_structure = {
            # Global files
            'main.py': 'Main workflow orchestration',
            '.env': 'Global environment variables',
            'requirements.txt': 'Global requirements',
            'README.md': 'Workflow README',
            
            # Research Agent (complete single-agent structure)
            'research_agent/agents/research_agent.py': 'Research agent main file',
            'research_agent/tools/__init__.py': 'Research agent tools init',
            'research_agent/tools/tools.py': 'Research agent tools',
            'research_agent/utils/__init__.py': 'Research agent utils init',
            'research_agent/utils/mcp_utils.py': 'Research agent MCP utils',
            'research_agent/utils/memory_utils.py': 'Research agent memory utils',
            'research_agent/utils/iam.py': 'Research agent IAM utils',
            'research_agent/utils/auth_utils.py': 'Research agent auth utils',
            'research_agent/main.py': 'Research agent main',
            'research_agent/requirements.txt': 'Research agent requirements',
            'research_agent/.env': 'Research agent env',
            'research_agent/README.md': 'Research agent README',
            
            # Writing Agent (complete single-agent structure)
            'writing_agent/agents/writing_agent.py': 'Writing agent main file',
            'writing_agent/tools/__init__.py': 'Writing agent tools init',
            'writing_agent/tools/tools.py': 'Writing agent tools',
            'writing_agent/utils/__init__.py': 'Writing agent utils init',
            'writing_agent/utils/mcp_utils.py': 'Writing agent MCP utils',
            'writing_agent/utils/memory_utils.py': 'Writing agent memory utils',
            'writing_agent/utils/iam.py': 'Writing agent IAM utils',
            'writing_agent/utils/auth_utils.py': 'Writing agent auth utils',
            'writing_agent/main.py': 'Writing agent main',
            'writing_agent/requirements.txt': 'Writing agent requirements',
            'writing_agent/.env': 'Writing agent env',
            'writing_agent/README.md': 'Writing agent README'
        }
        
        # Check each expected file
        missing_files = []
        for expected_file, description in expected_structure.items():
            if expected_file not in code_files:
                missing_files.append(f"{expected_file} ({description})")
        
        if missing_files:
            print(f"❌ Missing files:")
            for missing in missing_files:
                print(f"   - {missing}")
            return False
        else:
            print("✅ All expected files present!")
        
        # Check that each agent has complete single-agent structure
        research_agent_files = [f for f in code_files.keys() if f.startswith('research_agent/')]
        writing_agent_files = [f for f in code_files.keys() if f.startswith('writing_agent/')]
        
        print(f"✅ Research agent has {len(research_agent_files)} files (complete single-agent structure)")
        print(f"✅ Writing agent has {len(writing_agent_files)} files (complete single-agent structure)")
        
        # Verify the structure matches the specified pattern
        print("\n📁 Generated Structure:")
        print("project_root/")
        print("├── main.py                    # Main workflow orchestration")
        print("├── .env                       # Global environment variables")
        print("├── requirements.txt           # Global requirements")
        print("├── README.md                  # Workflow README")
        print("├── research_agent/            # First agent (complete single-agent structure)")
        print("│   ├── agents/")
        print("│   │   └── research_agent.py")
        print("│   ├── tools/")
        print("│   │   ├── __init__.py")
        print("│   │   └── tools.py")
        print("│   ├── utils/")
        print("│   │   ├── __init__.py")
        print("│   │   ├── mcp_utils.py")
        print("│   │   ├── memory_utils.py")
        print("│   │   ├── iam.py")
        print("│   │   └── auth_utils.py")
        print("│   ├── main.py")
        print("│   ├── requirements.txt")
        print("│   ├── .env")
        print("│   └── README.md")
        print("├── writing_agent/             # Second agent (complete single-agent structure)")
        print("│   ├── agents/")
        print("│   │   └── writing_agent.py")
        print("│   ├── tools/")
        print("│   │   ├── __init__.py")
        print("│   │   └── tools.py")
        print("│   ├── utils/")
        print("│   │   ├── __init__.py")
        print("│   │   ├── mcp_utils.py")
        print("│   │   ├── memory_utils.py")
        print("│   │   ├── iam.py")
        print("│   │   └── auth_utils.py")
        print("│   ├── main.py")
        print("│   ├── requirements.txt")
        print("│   ├── .env")
        print("│   └── README.md")
        print("└── ...")
        
        # Check that no global config files are present
        global_config_files = ['workflow_config.json', 'agent_registry.json', 'deployment_config.json']
        found_config_files = [f for f in global_config_files if f in code_files]
        
        if found_config_files:
            print(f"❌ Global config files found (should be removed): {found_config_files}")
            return False
        else:
            print("✅ Global config files correctly removed")
        
        print("\n🎉 Multi-agent structure test passed!")
        print("✅ Structure matches the specified pattern exactly!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

if __name__ == "__main__":
    success = test_multi_agent_structure()
    sys.exit(0 if success else 1)
