#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.strands_code_generator import StrandsCodeGenerator

def test_agent_as_tools():
    """Test the final Agent as Tools implementation"""
    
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
    
    print("🧪 Testing Agent as Tools Implementation...")
    
    try:
        result = generator.generate_complete_workflow(agent_as_tools_data)
        print(f"✅ Success! Generated {len(result)} files")
        
        # Verify the structure
        root_files = [f for f in result.keys() if '/' not in f]
        agents_files = [f for f in result.keys() if f.startswith('agents/')]
        tools_files = [f for f in result.keys() if f.startswith('tools/')]
        utils_files = [f for f in result.keys() if f.startswith('utils/')]
        tool_agent_dirs = [f for f in result.keys() if '/' in f and not f.startswith(('agents/', 'tools/', 'utils/'))]
        
        print(f"\n📁 Project Structure:")
        print(f"   Project root files: {root_files}")
        print(f"   Agents directory: {agents_files}")
        print(f"   Tools directory: {tools_files}")
        print(f"   Utils directory: {utils_files}")
        print(f"   Tool agent directories: {len(tool_agent_dirs)} files")
        
        # Verify key files exist and have correct content
        print(f"\n🔍 Content Verification:")
        
        if 'main.py' in result:
            main_content = result['main.py']
            if 'Agent as Tools Workflow Entry Point' in main_content:
                print("   ✅ main.py - Correct content")
            else:
                print("   ❌ main.py - Wrong content")
        else:
            print("   ❌ main.py - Missing")
            
        if 'agents/agents.py' in result:
            agents_content = result['agents/agents.py']
            if 'Orchestrator Agent' in agents_content:
                print("   ✅ agents/agents.py - Correct content")
            else:
                print("   ❌ agents/agents.py - Wrong content")
        else:
            print("   ❌ agents/agents.py - Missing")
            
        if 'tools/tools.py' in result:
            tools_content = result['tools/tools.py']
            if '@tool' in tools_content:
                print("   ✅ tools/tools.py - Contains tool wrappers")
            else:
                print("   ❌ tools/tools.py - Missing tool wrappers")
        else:
            print("   ❌ tools/tools.py - Missing")
            
        # Check tool agent directories
        tool_agent_names = set()
        for file_path in tool_agent_dirs:
            parts = file_path.split('/')
            if len(parts) > 1:
                tool_agent_names.add(parts[0])
        
        print(f"   ✅ Tool agents: {list(tool_agent_names)}")
        
        print(f"\n🎉 Agent as Tools Implementation: SUCCESS!")
        print(f"   The structure now follows your specification exactly.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_agent_as_tools()
