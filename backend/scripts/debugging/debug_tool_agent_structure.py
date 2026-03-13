#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.strands_code_generator import StrandsCodeGenerator

def debug_tool_agent_structure():
    """Debug the tool agent structure being generated"""
    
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
    
    print("🔍 Debugging Tool Agent Structure...")
    
    try:
        result = generator.generate_complete_workflow(agent_as_tools_data)
        
        # Find all tool agent files
        tool_agent_files = [f for f in result.keys() if f.startswith('tool_agent/')]
        
        print(f"Tool agent files ({len(tool_agent_files)}):")
        for file in sorted(tool_agent_files):
            print(f"   {file}")
        
        # Check for specific missing files
        expected_files = [
            'tool_agent/main.py',
            'tool_agent/requirements.txt',
            'tool_agent/.env',
            'tool_agent/README.md',
            'tool_agent/agents/__init__.py',
            'tool_agent/agents/tool_agent.py',  # This should exist
            'tool_agent/tools/__init__.py',
            'tool_agent/tools/tools.py',
            'tool_agent/utils/__init__.py',
            'tool_agent/utils/mcp_utils.py',
            'tool_agent/utils/memory_utils.py',
            'tool_agent/utils/iam.py',
            'tool_agent/utils/auth_utils.py'
        ]
        
        print(f"\nChecking expected files:")
        missing_files = []
        for expected_file in expected_files:
            if expected_file in result:
                print(f"   ✅ {expected_file}")
            else:
                print(f"   ❌ {expected_file} - MISSING")
                missing_files.append(expected_file)
        
        if missing_files:
            print(f"\n❌ Missing files: {missing_files}")
        else:
            print(f"\n✅ All expected files present")
        
        # Check what's actually in the agents directory
        tool_agent_agents_files = [f for f in tool_agent_files if f.startswith('tool_agent/agents/')]
        print(f"\nTool agent agents directory files:")
        for file in tool_agent_agents_files:
            print(f"   {file}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_tool_agent_structure()
