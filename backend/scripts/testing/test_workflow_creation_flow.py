#!/usr/bin/env python3

"""
Simple test to verify workflow creation flow works correctly.
This test simulates the exact user flow:
1. Create New workflow
2. Step 1: Enter name and description
3. Step 2: Select Multi-Agent
4. Step 3: Select Agent as Tools
"""

import boto3
import json
import uuid
from datetime import datetime
from decimal import Decimal
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from services.dynamodb_service import DynamoDBService

def test_workflow_creation_flow():
    """Test the complete workflow creation flow"""
    
    print("🧪 Testing Workflow Creation Flow")
    print("=" * 50)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-workflow-creation-flow-123'
    
    # Step 1: User enters name and description
    workflow_name = "Test Multi-Agent Workflow"
    workflow_description = "Testing the complete workflow creation flow"
    
    # Step 2: User selects "Multi-Agent" workflow type
    print("Step 2: User selects 'Multi-Agent' workflow type")
    workflow_type = 'multi_agent'  # Explicit user choice
    
    # Step 3: User selects "Agent as Tools" topology
    print("Step 3: User selects 'Agent as Tools' topology")
    topology = 'agent-as-tools'
    
    # Create the workflow config exactly as the frontend would
    workflow_config = {
        'name': workflow_name,
        'description': workflow_description,
        'status': 'draft',
        'type': workflow_type,  # Explicitly set the type based on user choice
        'configuration': {
            'flowType': 'multi-agent',  # Map to flowType format
            'topology': topology,  # Set the pattern/topology chosen by user
            'agents': [],  # Empty agents array (agents will be added later)
            'connections': [],
            'settings': {}
        }
    }
    
    print(f"\n📤 Creating workflow...")
    
    # Create the workflow
    result = dynamodb_service.create_workflow(user_id, workflow_config)
    
    if result['success']:
        workflow_id = result['workflow_id']
        print(f"\n✅ Workflow created successfully!")
        print(f"   Workflow ID: {workflow_id}")
        print(f"   Type: {workflow_config['type']}")
        print(f"   Topology: {workflow_config['configuration']['topology']}")
        
        # Verify the workflow was created correctly
        stored_result = dynamodb_service.get_workflow(user_id, workflow_id)
        if stored_result['success']:
            stored_workflow = stored_result['data']
            print(f"\n📊 Verification:")
            print(f"   Stored Type: {stored_workflow.get('type')}")
            print(f"   Stored Flow Type: {stored_workflow.get('configuration', {}).get('flowType')}")
            print(f"   Stored Topology: {stored_workflow.get('configuration', {}).get('topology')}")
            print(f"   Agents Count: {len(stored_workflow.get('configuration', {}).get('agents', []))}")
            
            # Check if everything is correct
            type_correct = stored_workflow.get('type') == 'multi_agent'
            flow_type_correct = stored_workflow.get('configuration', {}).get('flowType') == 'multi-agent'
            topology_correct = stored_workflow.get('configuration', {}).get('topology') == 'agent-as-tools'
            agents_empty = len(stored_workflow.get('configuration', {}).get('agents', [])) == 0
            
            print(f"\n🎯 Results:")
            print(f"   Type Correct: {'✅' if type_correct else '❌'}")
            print(f"   Flow Type Correct: {'✅' if flow_type_correct else '❌'}")
            print(f"   Topology Correct: {'✅' if topology_correct else '❌'}")
            print(f"   Agents Empty (Expected): {'✅' if agents_empty else '❌'}")
            
            all_correct = type_correct and flow_type_correct and topology_correct and agents_empty
            
            # Cleanup
            cleanup_result = dynamodb_service.delete_workflow(user_id, workflow_id)
            if cleanup_result['success']:
                print(f"\n🧹 Cleanup: ✅ Workflow deleted")
            else:
                print(f"\n🧹 Cleanup: ⚠️ Failed to delete workflow")
            
            return all_correct
        else:
            print(f"❌ Failed to retrieve workflow: {stored_result.get('error')}")
            return False
    else:
        print(f"❌ Failed to create workflow: {result.get('error')}")
        return False

def main():
    """Main test function"""
    print("🔍 Workflow Creation Flow Test")
    print("=" * 50)
    
    try:
        success = test_workflow_creation_flow()
        
        if success:
            print(f"\n🎉 Test PASSED! Workflow creation flow is working correctly.")
            print("\n📝 Summary:")
            print("   • Multi-agent workflows are created with correct type: 'multi_agent'")
            print("   • Topology is correctly set: 'agent-as-tools'")
            print("   • Empty agents array is correct (agents added later)")
            print("   • No computed type determination - explicit types are used")
            return True
        else:
            print(f"\n❌ Test FAILED! Workflow creation flow has issues.")
            return False
            
    except Exception as e:
        print(f"\n💥 Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
