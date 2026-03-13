#!/usr/bin/env python3

"""
Comprehensive test to verify multi-agent workflow creation and display
"""

import sys
import os
import json

# Add the backend directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from src.services.dynamodb_service import DynamoDBService

def test_comprehensive_workflow_creation():
    """Test creating and verifying multi-agent workflows with Agent as Tools topology"""
    
    print("🧪 Comprehensive Multi-Agent Workflow Creation Test")
    print("=" * 60)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-comprehensive-user-123'
    
    # Test 1: Create multi-agent workflow with Agent as Tools topology
    print("\n📝 Test 1: Creating Multi-Agent Workflow with Agent as Tools")
    print("-" * 50)
    
    workflow_data = {
        'name': 'Test Multi-Agent Workflow',
        'description': 'Testing multi-agent workflow creation with Agent as Tools topology',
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
    result = dynamodb_service.create_workflow(user_id, workflow_data)
    
    if result['success']:
        workflow_id = result['workflow_id']
        print(f"✅ Workflow created successfully!")
        print(f"   Workflow ID: {workflow_id}")
        
        # Test 2: Retrieve and verify the workflow
        print("\n🔍 Test 2: Retrieving and Verifying Workflow")
        print("-" * 50)
        
        get_result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if get_result['success']:
            workflow = get_result['data']
            print("✅ Workflow retrieved successfully!")
            
            # Verify the workflow properties
            print("\n📊 Workflow Properties:")
            print(f"   Name: {workflow.get('name')}")
            print(f"   Type: {workflow.get('type')}")
            print(f"   Status: {workflow.get('status')}")
            print(f"   Flow Type: {workflow.get('configuration', {}).get('flowType')}")
            print(f"   Topology: {workflow.get('configuration', {}).get('topology')}")
            print(f"   Agents Count: {len(workflow.get('configuration', {}).get('agents', []))}")
            
            # Verify the workflow type is correct
            expected_type = 'multi_agent'
            actual_type = workflow.get('type')
            
            if actual_type == expected_type:
                print(f"✅ Type verification: {actual_type} (correct)")
            else:
                print(f"❌ Type verification: {actual_type} (expected {expected_type})")
            
            # Verify the topology is correct
            expected_topology = 'agent-as-tools'
            actual_topology = workflow.get('configuration', {}).get('topology')
            
            if actual_topology == expected_topology:
                print(f"✅ Topology verification: {actual_topology} (correct)")
            else:
                print(f"❌ Topology verification: {actual_topology} (expected {expected_topology})")
            
            # Verify the flow type is correct
            expected_flow_type = 'multi-agent'
            actual_flow_type = workflow.get('configuration', {}).get('flowType')
            
            if actual_flow_type == expected_flow_type:
                print(f"✅ Flow Type verification: {actual_flow_type} (correct)")
            else:
                print(f"❌ Flow Type verification: {actual_flow_type} (expected {expected_flow_type})")
            
        else:
            print(f"❌ Failed to retrieve workflow: {get_result['error']}")
    
    else:
        print(f"❌ Failed to create workflow: {result['error']}")
    
    # Test 3: List workflows and verify the new workflow appears correctly
    print("\n📋 Test 3: Listing Workflows")
    print("-" * 50)
    
    list_result = dynamodb_service.list_workflows(user_id)
    
    if list_result['success']:
        workflows = list_result.get('workflows', [])
        print(f"✅ Found {len(workflows)} workflows")
        
        # Find our test workflow
        test_workflow = None
        for wf in workflows:
            if wf.get('name') == 'Test Multi-Agent Workflow':
                test_workflow = wf
                break
        
        if test_workflow:
            print("✅ Test workflow found in list!")
            print(f"   Type: {test_workflow.get('type')}")
            print(f"   Topology: {test_workflow.get('configuration', {}).get('topology')}")
        else:
            print("❌ Test workflow not found in list")
    else:
        print(f"❌ Failed to list workflows: {list_result['error']}")
    
    # Cleanup
    print("\n🧹 Cleanup")
    print("-" * 50)
    
    if 'workflow_id' in locals():
        delete_result = dynamodb_service.delete_workflow(user_id, workflow_id)
        if delete_result['success']:
            print("✅ Test workflow deleted successfully")
        else:
            print(f"❌ Failed to delete test workflow: {delete_result['error']}")
    
    print("\n🎉 Comprehensive test completed!")

if __name__ == "__main__":
    test_comprehensive_workflow_creation()
