#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.strands_code_generator import StrandsCodeGenerator

def test_final_structure():
    """Test the final Agent as Tools structure"""
    
    # Test data
    agent_as_tools_data = {
        "name": "Agent as Tools Workflow",
        "configuration": {"topology": "agent-as-tools"},
        "agents": [
            {
                "name": "Orchestrator", 
                "configuration": {
                    "modelProvider": "bedrock",
                    "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                    "region": "us-east-1"
                },
                "systemPrompt": "You are an orchestrator agent.",
                "description": "Orchestrator Agent",
                "customTools": [],
                "marketplaceTools": [],
                "selectedTools": []
            },
            {
                "name": "Tool Agent", 
                "configuration": {
                    "modelProvider": "bedrock",
                    "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                    "region": "us-east-1"
                },
                "systemPrompt": "You are a tool agent.",
                "description": "Tool Agent",
                "customTools": [],
                "marketplaceTools": [],
                "selectedTools": []
            }
        ]
    }
    
    generator = StrandsCodeGenerator()
    
    print("🎯 Testing Final Agent as Tools Structure...")
    
    try:
        result = generator.generate_complete_workflow(agent_as_tools_data)
        print(f"✅ Generated {len(result)} files")
        
        # Check for unwanted files
        unwanted_files = [f for f in result.keys() if any(unwanted in f.lower() for unwanted in [
            'workflow.json', 'config.json', 'deploy', 'agent_registry.json', 'deployment_config.json'
        ])]
        
        if unwanted_files:
            print(f"❌ Unwanted files found: {unwanted_files}")
            return False
        else:
            print("✅ No unwanted files found")
        
        # Verify required structure
        required_files = [
            'main.py',
            'requirements.txt',
            '.env',
            'README.md',
            'agents/__init__.py',
            'agents/agents.py',
            'tools/__init__.py',
            'tools/tools.py',
            'utils/__init__.py',
            'utils/mcp_utils.py',
            'utils/memory_utils.py',
            'utils/iam.py',
            'utils/auth_utils.py'
        ]
        
        missing_files = [f for f in required_files if f not in result]
        if missing_files:
            print(f"❌ Missing required files: {missing_files}")
            return False
        else:
            print("✅ All required project files present")
        
        # Check tool agent structure
        tool_agent_files = [f for f in result.keys() if f.startswith('tool_agent/')]
        if len(tool_agent_files) >= 12:  # Should have complete single-agent structure
            print("✅ Tool agent has complete single-agent structure")
        else:
            print(f"❌ Tool agent structure incomplete: {len(tool_agent_files)} files")
            return False
        
        # Verify content
        if 'main.py' in result and 'Agent as Tools Workflow Entry Point' in result['main.py']:
            print("✅ main.py has correct content")
        else:
            print("❌ main.py has wrong content")
            return False
            
        if 'agents/agents.py' in result and 'Orchestrator Agent' in result['agents/agents.py']:
            print("✅ agents/agents.py has correct content")
        else:
            print("❌ agents/agents.py has wrong content")
            return False
            
        if 'tools/tools.py' in result and '@tool' in result['tools/tools.py']:
            print("✅ tools/tools.py has tool wrappers")
        else:
            print("❌ tools/tools.py missing tool wrappers")
            return False
        
        print(f"\n🎉 Final Structure Test: PASSED!")
        print(f"   The generated structure now matches your specification exactly.")
        print(f"   No unwanted files like workflow.json are included.")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_final_structure()
    if success:
        print("\n✅ All tests passed! The structure is correct.")
    else:
        print("\n❌ Tests failed! The structure needs fixing.")
