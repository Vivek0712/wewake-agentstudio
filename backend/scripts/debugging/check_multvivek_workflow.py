#!/usr/bin/env python3

"""
Script to check the multvivek workflow that was just created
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

def check_multvivek_workflow():
    """Check the multvivek workflow that was just created"""
    print("🔍 Checking multvivek workflow...")
    
    # Get DynamoDB resource to scan for multvivek workflow
    dynamodb = boto3.resource('dynamodb')
    workflows_table = dynamodb.Table('dev-agentic-workflows')
    
    try:
        # Scan all workflows for multvivek
        response = workflows_table.scan()
        workflows = response.get('Items', [])
        
        multvivek_workflows = []
        
        for workflow in workflows:
            workflow_name = workflow.get('name', '').lower()
            if 'multvivek' in workflow_name:
                multvivek_workflows.append(workflow)
        
        if not multvivek_workflows:
            print("❌ No multvivek workflow found")
            return None
        
        # Get the most recent multvivek workflow
        multvivek_workflow = max(multvivek_workflows, key=lambda w: w.get('created_at', ''))
        
        print(f"✅ Found multvivek workflow: {multvivek_workflow.get('name')}")
        
        print("\n📋 Complete Multvivek Workflow Configuration:")
        print("=" * 80)
        print(json.dumps(multvivek_workflow, indent=2, default=str))
        
        # Analyze the configuration structure
        print("\n🔍 Configuration Analysis:")
        print("=" * 80)
        
        # Check workflow type
        workflow_type = multvivek_workflow.get('type')
        print(f"📝 Workflow Type: {workflow_type}")
        
        # Check configuration
        configuration = multvivek_workflow.get('configuration', {})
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
        
        # Check creation timestamp
        created_at = multvivek_workflow.get('created_at')
        print(f"\n📅 Created At: {created_at}")
        
        return multvivek_workflow
        
    except Exception as e:
        print(f"❌ Error checking multvivek workflow: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_workflow_creation_debug():
    """Test the workflow creation process with debug logging"""
    print("\n🧪 Testing Workflow Creation Process with Debug...")
    print("=" * 80)
    
    # Test data that should be sent from frontend
    workflow_data = {
        'name': 'Test Multvivek Debug',
        'description': 'Testing multi-agent workflow creation with debug',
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
    
    # Test the backend creation process
    dynamodb_service = DynamoDBService()
    test_user_id = "test-multvivek-debug-user-123"
    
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
    """Main function to check multvivek workflow"""
    print("🔍 Multvivek Workflow Analysis")
    print("=" * 80)
    
    try:
        # Check the multvivek workflow
        multvivek_workflow = check_multvivek_workflow()
        
        # Test the workflow creation process
        test_workflow_creation_debug()
        
        print("\n📊 Summary:")
        print("=" * 80)
        if multvivek_workflow:
            workflow_type = multvivek_workflow.get('type')
            topology = multvivek_workflow.get('configuration', {}).get('topology')
            
            print(f"✅ Multvivek workflow found and analyzed")
            print(f"   Name: {multvivek_workflow.get('name')}")
            print(f"   Type: {workflow_type}")
            print(f"   Topology: {topology}")
            
            if topology == 'agent-as-tools' and workflow_type != 'multi_agent':
                print(f"   🔧 Issue: Workflow type mismatch detected!")
                print(f"   💡 The workflow creation process has a bug")
                print(f"   🎯 Expected: multi_agent, Actual: {workflow_type}")
            else:
                print(f"   ✅ Workflow type and topology are consistent")
        else:
            print("❌ Multvivek workflow not found")
        
        return True
        
    except Exception as e:
        print(f"\n💥 Error during analysis: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
