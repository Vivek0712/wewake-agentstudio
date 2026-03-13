#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.strands_code_generator import StrandsCodeGenerator

def debug_generated_structure():
    """Debug what files are being generated"""
    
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
    
    print("🔍 Debugging Generated Structure...")
    
    try:
        result = generator.generate_complete_workflow(agent_as_tools_data)
        print(f"Generated {len(result)} files")
        
        # Categorize files
        project_root_files = []
        agents_files = []
        tools_files = []
        utils_files = []
        tool_agent_files = []
        other_files = []
        
        for file_path in sorted(result.keys()):
            if '/' not in file_path:
                project_root_files.append(file_path)
            elif file_path.startswith('agents/'):
                agents_files.append(file_path)
            elif file_path.startswith('tools/'):
                tools_files.append(file_path)
            elif file_path.startswith('utils/'):
                utils_files.append(file_path)
            elif '/' in file_path and not file_path.startswith(('agents/', 'tools/', 'utils/')):
                tool_agent_files.append(file_path)
            else:
                other_files.append(file_path)
        
        print(f"\n📁 Project Root Files ({len(project_root_files)}):")
        for file in project_root_files:
            print(f"   {file}")
            
        print(f"\n🤖 Agents Directory ({len(agents_files)}):")
        for file in agents_files:
            print(f"   {file}")
            
        print(f"\n🔧 Tools Directory ({len(tools_files)}):")
        for file in tools_files:
            print(f"   {file}")
            
        print(f"\n📚 Utils Directory ({len(utils_files)}):")
        for file in utils_files:
            print(f"   {file}")
            
        print(f"\n🛠️ Tool Agent Files ({len(tool_agent_files)}):")
        for file in tool_agent_files:
            print(f"   {file}")
            
        if other_files:
            print(f"\n❓ Other Files ({len(other_files)}):")
            for file in other_files:
                print(f"   {file}")
        
        # Check for unwanted files
        unwanted_files = [f for f in result.keys() if any(unwanted in f.lower() for unwanted in ['workflow.json', 'config.json', 'deploy'])]
        if unwanted_files:
            print(f"\n⚠️ Unwanted Files Found:")
            for file in unwanted_files:
                print(f"   {file}")
        
        print(f"\n✅ Structure Analysis Complete")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_generated_structure()
