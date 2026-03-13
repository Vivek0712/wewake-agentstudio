#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.agent_service import AgentService
from services.dynamodb_service import DynamoDBService

def test_workflow_normalization():
    """Test workflow normalization and structure generation"""
    
    # Mock DynamoDB service
    class MockDynamoDBService:
        def __init__(self):
            pass
    
    # Create agent service
    agent_service = AgentService(MockDynamoDBService())
    
    # Test data - Agent as Tools workflow
    agent_as_tools_workflow = {
        "workflow_id": "test-workflow-123",
        "name": "Agent as Tools Workflow",
        "description": "Test workflow",
        "configuration": {
            "topology": "agent-as-tools"
        },
        "agents": [
            {
                "name": "Orchestrator",
                "description": "Orchestrator Agent",
                "configuration": {
                    "modelProvider": "bedrock",
                    "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                    "region": "us-east-1",
                    "systemPrompt": "You are an orchestrator agent."
                }
            },
            {
                "name": "Tool Agent",
                "description": "Tool Agent",
                "configuration": {
                    "modelProvider": "bedrock",
                    "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                    "region": "us-east-1",
                    "systemPrompt": "You are a tool agent."
                }
            }
        ]
    }
    
    print("🧪 Testing Workflow Normalization...")
    
    try:
        # Test normalization
        normalized = agent_service._normalize_workflow_for_generation(agent_as_tools_workflow)
        print(f"✅ Normalization successful")
        print(f"   Topology: {normalized.get('configuration', {}).get('topology')}")
        print(f"   Agents count: {len(normalized.get('agents', []))}")
        
        # Test workflow code generation
        code_files = agent_service.generate_workflow_code(agent_as_tools_workflow)
        print(f"✅ Code generation successful")
        print(f"   Generated {len(code_files)} files")
        
        # Check structure
        project_root_files = [f for f in code_files.keys() if '/' not in f]
        agents_files = [f for f in code_files.keys() if f.startswith('agents/')]
        tools_files = [f for f in code_files.keys() if f.startswith('tools/')]
        utils_files = [f for f in code_files.keys() if f.startswith('utils/')]
        tool_agent_files = [f for f in code_files.keys() if '/' in f and not f.startswith(('agents/', 'tools/', 'utils/'))]
        
        print(f"\n📁 Generated Structure:")
        print(f"   Project root files: {project_root_files}")
        print(f"   Agents directory: {agents_files}")
        print(f"   Tools directory: {tools_files}")
        print(f"   Utils directory: {utils_files}")
        print(f"   Tool agent files: {len(tool_agent_files)}")
        
        # Check for unwanted files
        unwanted_files = [f for f in code_files.keys() if any(unwanted in f.lower() for unwanted in [
            'workflow.json', 'config.json', 'deploy', 'agent_registry.json', 'deployment_config.json'
        ])]
        
        if unwanted_files:
            print(f"❌ Unwanted files found: {unwanted_files}")
            return False
        else:
            print("✅ No unwanted files found")
        
        # Verify key files exist
        required_files = ['main.py', 'agents/agents.py', 'tools/tools.py']
        missing_files = [f for f in required_files if f not in code_files]
        
        if missing_files:
            print(f"❌ Missing required files: {missing_files}")
            return False
        else:
            print("✅ All required files present")
        
        print(f"\n🎉 Workflow Normalization Test: PASSED!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_workflow_normalization()
    if success:
        print("\n✅ All tests passed! The workflow normalization is working correctly.")
    else:
        print("\n❌ Tests failed! The workflow normalization needs fixing.")
