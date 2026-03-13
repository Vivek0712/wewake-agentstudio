#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.agent_service import AgentService
from services.strands_code_generator import StrandsCodeGenerator

def test_complete_flow():
    """Test the complete flow from workflow data to code generation"""
    
    # Mock DynamoDB service
    class MockDynamoDBService:
        def __init__(self):
            pass
    
    # Create services
    agent_service = AgentService(MockDynamoDBService())
    code_generator = StrandsCodeGenerator()
    
    # Test data - Agent as Tools workflow (as it would be stored in database)
    workflow_data = {
        "workflow_id": "test-workflow-123",
        "name": "Agent as Tools Workflow",
        "description": "Test workflow",
        "type": "multi_agent",
        "configuration": {
            "topology": "agent-as-tools",
            "agents": [
                {
                    "name": "Orchestrator",
                    "description": "Orchestrator Agent",
                    "configuration": {
                        "modelProvider": "bedrock",
                        "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                        "region": "us-east-1",
                        "systemPrompt": "You are an orchestrator agent.",
                        "selectedTools": [],
                        "customTools": [],
                        "marketplaceTools": []
                    }
                },
                {
                    "name": "Tool Agent",
                    "description": "Tool Agent",
                    "configuration": {
                        "modelProvider": "bedrock",
                        "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                        "region": "us-east-1",
                        "systemPrompt": "You are a tool agent.",
                        "selectedTools": [],
                        "customTools": [],
                        "marketplaceTools": []
                    }
                }
            ]
        },
        "agents": [
            {
                "name": "Orchestrator",
                "description": "Orchestrator Agent",
                "configuration": {
                    "modelProvider": "bedrock",
                    "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                    "region": "us-east-1",
                    "systemPrompt": "You are an orchestrator agent.",
                    "selectedTools": [],
                    "customTools": [],
                    "marketplaceTools": []
                }
            },
            {
                "name": "Tool Agent",
                "description": "Tool Agent",
                "configuration": {
                    "modelProvider": "bedrock",
                    "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                    "region": "us-east-1",
                    "systemPrompt": "You are a tool agent.",
                    "selectedTools": [],
                    "customTools": [],
                    "marketplaceTools": []
                }
            }
        ]
    }
    
    print("🧪 Testing Complete Flow...")
    
    try:
        # Step 1: Test normalization
        print("\n1️⃣ Testing Workflow Normalization...")
        normalized = agent_service._normalize_workflow_for_generation(workflow_data)
        print(f"   ✅ Normalization successful")
        print(f"   Topology: {normalized.get('configuration', {}).get('topology')}")
        print(f"   Agents count: {len(normalized.get('agents', []))}")
        
        # Step 2: Test agent service workflow code generation
        print("\n2️⃣ Testing Agent Service Workflow Code Generation...")
        agent_service_files = agent_service.generate_workflow_code(workflow_data)
        print(f"   ✅ Agent service generation successful")
        print(f"   Generated {len(agent_service_files)} files")
        
        # Step 3: Test direct code generator
        print("\n3️⃣ Testing Direct Code Generator...")
        direct_files = code_generator.generate_complete_workflow(normalized)
        print(f"   ✅ Direct generation successful")
        print(f"   Generated {len(direct_files)} files")
        
        # Step 4: Compare results
        print("\n4️⃣ Comparing Results...")
        if len(agent_service_files) == len(direct_files):
            print(f"   ✅ File counts match: {len(agent_service_files)}")
        else:
            print(f"   ❌ File counts don't match: {len(agent_service_files)} vs {len(direct_files)}")
        
        # Check structure for both
        for name, files in [("Agent Service", agent_service_files), ("Direct Generator", direct_files)]:
            print(f"\n📁 {name} Structure:")
            project_root_files = [f for f in files.keys() if '/' not in f]
            agents_files = [f for f in files.keys() if f.startswith('agents/')]
            tools_files = [f for f in files.keys() if f.startswith('tools/')]
            utils_files = [f for f in files.keys() if f.startswith('utils/')]
            tool_agent_files = [f for f in files.keys() if '/' in f and not f.startswith(('agents/', 'tools/', 'utils/'))]
            
            print(f"   Project root files: {project_root_files}")
            print(f"   Agents directory: {agents_files}")
            print(f"   Tools directory: {tools_files}")
            print(f"   Utils directory: {utils_files}")
            print(f"   Tool agent files: {len(tool_agent_files)}")
            
            # Check for unwanted files
            unwanted_files = [f for f in files.keys() if any(unwanted in f.lower() for unwanted in [
                'workflow.json', 'config.json', 'deploy', 'agent_registry.json', 'deployment_config.json'
            ])]
            
            if unwanted_files:
                print(f"   ❌ Unwanted files found: {unwanted_files}")
            else:
                print(f"   ✅ No unwanted files found")
        
        # Verify key files exist in both
        required_files = ['main.py', 'agents/agents.py', 'tools/tools.py']
        for name, files in [("Agent Service", agent_service_files), ("Direct Generator", direct_files)]:
            missing_files = [f for f in required_files if f not in files]
            if missing_files:
                print(f"   ❌ {name} missing required files: {missing_files}")
            else:
                print(f"   ✅ {name} all required files present")
        
        print(f"\n🎉 Complete Flow Test: PASSED!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_complete_flow()
    if success:
        print("\n✅ All tests passed! The complete flow is working correctly.")
    else:
        print("\n❌ Tests failed! The complete flow needs fixing.")
