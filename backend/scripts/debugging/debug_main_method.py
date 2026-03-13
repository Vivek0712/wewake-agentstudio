#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.strands_code_generator import StrandsCodeGenerator

def debug_main_method():
    """Debug the main generate_complete_workflow method"""
    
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
    
    print("Testing generate_complete_workflow method...")
    
    try:
        result = generator.generate_complete_workflow(agent_as_tools_data)
        print(f"Result type: {type(result)}")
        
        if isinstance(result, dict):
            print(f"✅ Success! Generated {len(result)} files")
            
            # Show the structure
            root_files = [f for f in result.keys() if '/' not in f]
            agents_files = [f for f in result.keys() if f.startswith('agents/')]
            tools_files = [f for f in result.keys() if f.startswith('tools/')]
            utils_files = [f for f in result.keys() if f.startswith('utils/')]
            tool_agent_dirs = [f for f in result.keys() if '/' in f and not f.startswith(('agents/', 'tools/', 'utils/'))]
            
            print(f"Project root files: {root_files}")
            print(f"Agents directory: {agents_files}")
            print(f"Tools directory: {tools_files}")
            print(f"Utils directory: {utils_files}")
            print(f"Tool agent directories: {len(tool_agent_dirs)} files")
            
            # Check if main.py exists and contains the right content
            if 'main.py' in result:
                main_content = result['main.py']
                if 'Agent as Tools Workflow Entry Point' in main_content:
                    print("✅ main.py has correct content")
                else:
                    print("❌ main.py has wrong content")
                    print(main_content[:200])
            else:
                print("❌ main.py missing")
                
            # Check if agents/agents.py exists
            if 'agents/agents.py' in result:
                agents_content = result['agents/agents.py']
                if 'Orchestrator Agent' in agents_content:
                    print("✅ agents/agents.py has correct content")
                else:
                    print("❌ agents/agents.py has wrong content")
                    print(agents_content[:200])
            else:
                print("❌ agents/agents.py missing")
                
        else:
            print(f"❌ Failed! Result is a string: {result[:200]}...")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_main_method()
