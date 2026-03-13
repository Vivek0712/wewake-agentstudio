#!/usr/bin/env python3

"""
Script to check the multi-tool1 workflow specifically
"""

import boto3
import json
import sys
import os
from datetime import datetime
from decimal import Decimal

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from services.dynamodb_service import DynamoDBService

def check_multi_tool1_workflow():
    """Check the specific multi-tool1 workflow"""
    print("🔍 Checking multi-tool1 workflow specifically...")
    
    # Known multi-tool1 workflow details from previous scan
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    workflow_id = "91ef838b-fae1-4edd-af47-37a2c3d37a23"
    
    dynamodb_service = DynamoDBService()
    
    try:
        result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if result['success']:
            workflow = result['data']
            print(f"✅ Found multi-tool1 workflow: {workflow.get('name', 'Unknown')}")
            
            print("\n📋 Complete Multi-Tool1 Workflow Configuration:")
            print("=" * 80)
            print(json.dumps(workflow, indent=2, default=str))
            
            # Analyze the configuration structure
            print("\n🔍 Configuration Analysis:")
            print("=" * 80)
            
            # Check workflow type
            workflow_type = workflow.get('type')
            print(f"📝 Workflow Type: {workflow_type}")
            
            # Check configuration
            configuration = workflow.get('configuration', {})
            flow_type = configuration.get('flowType')
            topology = configuration.get('topology')
            print(f"📝 Flow Type: {flow_type}")
            print(f"📝 Topology: {topology}")
            
            # Check agents
            agents = configuration.get('agents', [])
            print(f"📝 Agents Count: {len(agents)}")
            
            if agents:
                for i, agent in enumerate(agents):
                    agent_name = agent.get('name', 'Unknown')
                    agent_type = agent.get('modelProvider', 'Unknown')
                    print(f"   Agent {i+1}: {agent_name} ({agent_type})")
                    
                    # Check if this agent has any specific configuration
                    agent_config = agent.get('configuration', {})
                    if agent_config:
                        print(f"     Has configuration: {len(agent_config)} fields")
                    
                    # Check for role or position in multi-agent setup
                    role = agent.get('role')
                    if role:
                        print(f"     Role: {role}")
            else:
                print("   ⚠️  No agents configured")
            
            # Check if this should be multi-agent based on topology
            if topology == 'agent-as-tools':
                print(f"\n🎯 Agent as Tools Analysis:")
                print(f"   Expected Type: multi_agent")
                print(f"   Actual Type: {workflow_type}")
                print(f"   Status: {'✅ Correct' if workflow_type == 'multi_agent' else '❌ Incorrect'}")
                
                if workflow_type != 'multi_agent':
                    print(f"   🔧 Issue: Workflow created as {workflow_type} but should be multi_agent")
                    print(f"   💡 This indicates a workflow creation process issue")
            
            # Check agent builder state
            builder_state = workflow.get('agent_builder_state', {})
            if builder_state:
                print(f"\n📝 Agent Builder State: {len(builder_state)} fields")
                print(json.dumps(builder_state, indent=2, default=str))
            else:
                print(f"\n📝 Agent Builder State: Empty")
            
            return workflow
        else:
            print(f"❌ Failed to get multi-tool1 workflow: {result.get('error')}")
            return None
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        return None

def check_workflow_creation_process():
    """Check the workflow creation process for multi-agent workflows"""
    print("\n🔍 Checking Workflow Creation Process...")
    print("=" * 80)
    
    # Test creating a multi-agent workflow with agent-as-tools topology
    dynamodb_service = DynamoDBService()
    test_user_id = "test-multi-agent-user-123"
    
    print("🧪 Testing Multi-Agent Workflow Creation Process")
    print("-" * 50)
    
    # Test data that should be sent from frontend
    workflow_data = {
        'name': 'Test Multi-Agent Agent as Tools',
        'description': 'Testing multi-agent workflow creation with agent-as-tools topology',
        'status': 'draft',
        'type': 'multi_agent',  # Explicit type from frontend
        'configuration': {
            'flowType': 'multi-agent',
            'topology': 'agent-as-tools',
            'agents': [],  # Empty agents array (will be populated later)
            'connections': [],
            'settings': {}
        }
    }
    
    print("📤 Sending workflow data:")
    print(json.dumps(workflow_data, indent=2))
    
    # Create the workflow
    result = dynamodb_service.create_workflow(test_user_id, workflow_data)
    
    if result['success']:
        workflow_id = result['workflow_id']
        print(f"\n✅ Test workflow created successfully!")
        print(f"   Workflow ID: {workflow_id}")
        
        # Get the created workflow to verify
        created_result = dynamodb_service.get_workflow(test_user_id, workflow_id)
        if created_result['success']:
            created_workflow = created_result['data']
            created_type = created_workflow.get('type')
            created_topology = created_workflow.get('configuration', {}).get('topology')
            
            print(f"   Created Type: {created_type}")
            print(f"   Created Topology: {created_topology}")
            print(f"   Status: {'✅ Correct' if created_type == 'multi_agent' else '❌ Incorrect'}")
            
            if created_type != 'multi_agent':
                print(f"   🔧 Issue: Backend created workflow as {created_type} instead of multi_agent")
                print(f"   💡 This indicates a backend workflow creation issue")
            else:
                print(f"   ✅ Backend workflow creation process is working correctly")
        
        # Clean up test workflow
        try:
            dynamodb_service.delete_workflow(test_user_id, workflow_id)
            print(f"   🧹 Test workflow cleaned up")
        except:
            print(f"   ⚠️  Could not clean up test workflow")
    else:
        print(f"\n❌ Test workflow creation failed: {result.get('error')}")

def main():
    """Main function to check multi-tool1 workflow and creation process"""
    print("🔍 Multi-Tool1 Workflow and Creation Process Analysis")
    print("=" * 80)
    
    try:
        # Check the specific multi-tool1 workflow
        multi_tool1_workflow = check_multi_tool1_workflow()
        
        # Check the workflow creation process
        check_workflow_creation_process()
        
        print("\n📊 Summary:")
        print("=" * 80)
        if multi_tool1_workflow:
            workflow_type = multi_tool1_workflow.get('type')
            topology = multi_tool1_workflow.get('configuration', {}).get('topology')
            
            print(f"✅ Multi-tool1 workflow found and analyzed")
            print(f"   Name: {multi_tool1_workflow.get('name')}")
            print(f"   Type: {workflow_type}")
            print(f"   Topology: {topology}")
            
            if topology == 'agent-as-tools' and workflow_type != 'multi_agent':
                print(f"   🔧 Issue: Workflow type mismatch detected!")
                print(f"   💡 The workflow creation process may have an issue")
                print(f"   🎯 Expected: multi_agent, Actual: {workflow_type}")
            else:
                print(f"   ✅ Workflow type and topology are consistent")
        else:
            print("❌ Multi-tool1 workflow not found or could not be retrieved")
        
        return True
        
    except Exception as e:
        print(f"\n💥 Error during analysis: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
