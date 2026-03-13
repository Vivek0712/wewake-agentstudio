#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.strands_code_generator import StrandsCodeGenerator

def debug_agent_as_tools():
    """Debug the Agent as Tools workflow generation"""
    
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
                "description": "Orchestrator agent",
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
                "description": "Tool agent",
                "customTools": [],
                "marketplaceTools": [],
                "selectedTools": []
            }
        ]
    }
    
    generator = StrandsCodeGenerator()
    
    print("Testing step by step...")
    
    # Test 1: Check if _generate_agent_as_tools_main exists
    try:
        main_content = generator._generate_agent_as_tools_main(agent_as_tools_data)
        print("✅ _generate_agent_as_tools_main works")
    except Exception as e:
        print(f"❌ _generate_agent_as_tools_main failed: {e}")
        return
    
    # Test 2: Check if _generate_orchestrator_agent exists
    try:
        agent_content = generator._generate_orchestrator_agent(agent_as_tools_data)
        print("✅ _generate_orchestrator_agent works")
    except Exception as e:
        print(f"❌ _generate_orchestrator_agent failed: {e}")
        return
    
    # Test 3: Check if _generate_orchestrator_tools exists
    try:
        tools_content = generator._generate_orchestrator_tools(agent_as_tools_data)
        print("✅ _generate_orchestrator_tools works")
    except Exception as e:
        print(f"❌ _generate_orchestrator_tools failed: {e}")
        return
    
    # Test 4: Check if _generate_global_requirements exists
    try:
        requirements = generator._generate_global_requirements(agent_as_tools_data)
        print("✅ _generate_global_requirements works")
    except Exception as e:
        print(f"❌ _generate_global_requirements failed: {e}")
        return
    
    # Test 5: Check if _generate_global_env_file exists
    try:
        env_file = generator._generate_global_env_file(agent_as_tools_data)
        print("✅ _generate_global_env_file works")
    except Exception as e:
        print(f"❌ _generate_global_env_file failed: {e}")
        return
    
    # Test 6: Check if _generate_workflow_readme exists
    try:
        readme = generator._generate_workflow_readme(agent_as_tools_data)
        print("✅ _generate_workflow_readme works")
    except Exception as e:
        print(f"❌ _generate_workflow_readme failed: {e}")
        return
    
    # Test 7: Check if generate_single_agent_code works for tool agents
    try:
        tool_agent = agent_as_tools_data["agents"][1]
        single_agent_files = generator.generate_single_agent_code(tool_agent)
        print("✅ generate_single_agent_code works for tool agents")
    except Exception as e:
        print(f"❌ generate_single_agent_code failed for tool agents: {e}")
        return
    
    # Test 8: Try the full method
    try:
        result = generator._generate_agent_as_tools_workflow(agent_as_tools_data)
        print(f"✅ _generate_agent_as_tools_workflow works! Generated {len(result)} files")
        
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
        
    except Exception as e:
        print(f"❌ _generate_agent_as_tools_workflow failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_agent_as_tools()
