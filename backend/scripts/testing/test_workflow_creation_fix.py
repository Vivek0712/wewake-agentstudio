#!/usr/bin/env python3

"""
Test script to verify that the workflow creation fix works correctly
for multi-agent workflows through the agent_service.save_workflow_state path
"""

import boto3
import json
import sys
import os
import uuid
from datetime import datetime
from decimal import Decimal

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from services.dynamodb_service import DynamoDBService
from services.agent_service import AgentService

def test_agent_service_workflow_creation():
    """Test workflow creation through agent_service.save_workflow_state"""
    
    print("🧪 Testing Agent Service Workflow Creation Fix")
    print("=" * 60)
    
    dynamodb_service = DynamoDBService()
    agent_service = AgentService(dynamodb_service)
    
    test_user_id = f'test-workflow-creation-fix-{uuid.uuid4()}'
    
    # Test Case 1: Multi-agent workflow with explicit type
    print("\n📋 Test Case 1: Multi-agent workflow with explicit type")
    print("-" * 50)
    
    multi_agent_data = {
        'name': 'Test Multi-Agent Workflow',
        'description': 'Testing multi-agent workflow creation through agent service',
        'type': 'multi_agent',  # Explicit type
        'topology': 'agent-as-tools',  # Explicit topology
        'agents': [],  # Empty agents array for multi-agent
        'connections': [],
        'settings': {}
    }
    
    workflow_id = str(uuid.uuid4())
    
    try:
        result = agent_service.save_workflow_state(test_user_id, workflow_id, multi_agent_data)
        
        if result['success']:
            print(f"✅ Multi-agent workflow created successfully!")
            print(f"   Workflow ID: {workflow_id}")
            
            # Verify the workflow was created correctly
            verify_result = dynamodb_service.get_workflow(test_user_id, workflow_id)
            
            if verify_result['success']:
                workflow = verify_result['data']
                print(f"   Type: {workflow.get('type')}")
                print(f"   Flow Type: {workflow.get('configuration', {}).get('flowType')}")
                print(f"   Topology: {workflow.get('configuration', {}).get('topology')}")
                print(f"   Agents Count: {len(workflow.get('configuration', {}).get('agents', []))}")
                
                # Check if it's correctly classified as multi-agent
                is_correct = (
                    workflow.get('type') == 'multi_agent' and
                    workflow.get('configuration', {}).get('flowType') == 'multi-agent' and
                    workflow.get('configuration', {}).get('topology') == 'agent-as-tools'
                )
                
                print(f"   Correctly configured: {'✅ Yes' if is_correct else '❌ No'}")
                
                if is_correct:
                    print("   🎉 Multi-agent workflow creation is working correctly!")
                else:
                    print("   ❌ Multi-agent workflow creation still has issues")
                
                return is_correct
            else:
                print(f"❌ Failed to verify workflow: {verify_result.get('error')}")
                return False
        else:
            print(f"❌ Failed to create multi-agent workflow: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Exception creating multi-agent workflow: {e}")
        return False

def test_agent_service_single_agent_workflow():
    """Test single-agent workflow creation through agent_service.save_workflow_state"""
    
    print("\n📋 Test Case 2: Single-agent workflow with explicit type")
    print("-" * 50)
    
    dynamodb_service = DynamoDBService()
    agent_service = AgentService(dynamodb_service)
    
    test_user_id = f'test-single-agent-fix-{uuid.uuid4()}'
    
    single_agent_data = {
        'name': 'Test Single Agent Workflow',
        'description': 'Testing single-agent workflow creation through agent service',
        'type': 'single_agent',  # Explicit type
        'agents': [{
            'name': 'Test Agent',
            'description': 'A test single agent',
            'modelProvider': 'bedrock',
            'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
            'systemPrompt': 'You are a helpful AI assistant.',
            'selectedTools': [],
            'toolConfigurations': {},
            'customTools': [],
            'mcp': {'enabled': False, 'clients': []},
            'memory': {'enabled': False}
        }],
        'connections': [],
        'settings': {}
    }
    
    workflow_id = str(uuid.uuid4())
    
    try:
        result = agent_service.save_workflow_state(test_user_id, workflow_id, single_agent_data)
        
        if result['success']:
            print(f"✅ Single-agent workflow created successfully!")
            print(f"   Workflow ID: {workflow_id}")
            
            # Verify the workflow was created correctly
            verify_result = dynamodb_service.get_workflow(test_user_id, workflow_id)
            
            if verify_result['success']:
                workflow = verify_result['data']
                print(f"   Type: {workflow.get('type')}")
                print(f"   Flow Type: {workflow.get('configuration', {}).get('flowType')}")
                print(f"   Topology: {workflow.get('configuration', {}).get('topology')}")
                print(f"   Agents Count: {len(workflow.get('configuration', {}).get('agents', []))}")
                
                # Check if it's correctly classified as single-agent
                is_correct = (
                    workflow.get('type') == 'single_agent' and
                    workflow.get('configuration', {}).get('flowType') == 'single-agent' and
                    len(workflow.get('configuration', {}).get('agents', [])) == 1
                )
                
                print(f"   Correctly configured: {'✅ Yes' if is_correct else '❌ No'}")
                
                if is_correct:
                    print("   🎉 Single-agent workflow creation is working correctly!")
                else:
                    print("   ❌ Single-agent workflow creation still has issues")
                
                return is_correct
            else:
                print(f"❌ Failed to verify workflow: {verify_result.get('error')}")
                return False
        else:
            print(f"❌ Failed to create single-agent workflow: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Exception creating single-agent workflow: {e}")
        return False

def test_agent_service_implicit_type_detection():
    """Test workflow creation with implicit type detection based on agent count"""
    
    print("\n📋 Test Case 3: Implicit type detection based on agent count")
    print("-" * 50)
    
    dynamodb_service = DynamoDBService()
    agent_service = AgentService(dynamodb_service)
    
    test_user_id = f'test-implicit-type-{uuid.uuid4()}'
    
    # Test with multiple agents (should be detected as multi-agent)
    multi_agent_implicit_data = {
        'name': 'Test Implicit Multi-Agent',
        'description': 'Testing implicit multi-agent detection',
        'agents': [
            {
                'name': 'Agent 1',
                'description': 'First agent',
                'modelProvider': 'bedrock',
                'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
                'systemPrompt': 'You are agent 1.',
                'selectedTools': [],
                'toolConfigurations': {},
                'customTools': [],
                'mcp': {'enabled': False, 'clients': []},
                'memory': {'enabled': False}
            },
            {
                'name': 'Agent 2',
                'description': 'Second agent',
                'modelProvider': 'bedrock',
                'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
                'systemPrompt': 'You are agent 2.',
                'selectedTools': [],
                'toolConfigurations': {},
                'customTools': [],
                'mcp': {'enabled': False, 'clients': []},
                'memory': {'enabled': False}
            }
        ],
        'connections': [],
        'settings': {}
    }
    
    workflow_id = str(uuid.uuid4())
    
    try:
        result = agent_service.save_workflow_state(test_user_id, workflow_id, multi_agent_implicit_data)
        
        if result['success']:
            print(f"✅ Implicit multi-agent workflow created successfully!")
            print(f"   Workflow ID: {workflow_id}")
            
            # Verify the workflow was created correctly
            verify_result = dynamodb_service.get_workflow(test_user_id, workflow_id)
            
            if verify_result['success']:
                workflow = verify_result['data']
                print(f"   Type: {workflow.get('type')}")
                print(f"   Flow Type: {workflow.get('configuration', {}).get('flowType')}")
                print(f"   Agents Count: {len(workflow.get('configuration', {}).get('agents', []))}")
                
                # Check if it's correctly detected as multi-agent
                is_correct = (
                    workflow.get('type') == 'multi_agent' and
                    workflow.get('configuration', {}).get('flowType') == 'multi-agent' and
                    len(workflow.get('configuration', {}).get('agents', [])) == 2
                )
                
                print(f"   Correctly detected: {'✅ Yes' if is_correct else '❌ No'}")
                
                if is_correct:
                    print("   🎉 Implicit type detection is working correctly!")
                else:
                    print("   ❌ Implicit type detection still has issues")
                
                return is_correct
            else:
                print(f"❌ Failed to verify workflow: {verify_result.get('error')}")
                return False
        else:
            print(f"❌ Failed to create implicit multi-agent workflow: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Exception creating implicit multi-agent workflow: {e}")
        return False

def cleanup_test_data():
    """Clean up test data"""
    
    print(f"\n🧹 Cleaning up test data...")
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Scan for test workflows and delete them
        scan_kwargs = {}
        last_evaluated_key = None
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = dynamodb_service.table.scan(**scan_kwargs)
            items = response.get('Items', [])
            
            # Delete test workflows
            for item in items:
                user_id = item.get('user_id', '')
                workflow_id = item.get('workflow_id', '')
                name = item.get('name', '')
                
                if ('test-workflow-creation-fix' in user_id or 
                    'test-single-agent-fix' in user_id or 
                    'test-implicit-type' in user_id or
                    'Test Multi-Agent Workflow' in name or
                    'Test Single Agent Workflow' in name or
                    'Test Implicit Multi-Agent' in name):
                    
                    try:
                        result = dynamodb_service.delete_workflow(user_id, workflow_id)
                        if result['success']:
                            print(f"   ✅ Deleted test workflow: {name}")
                        else:
                            print(f"   ⚠️  Failed to delete test workflow: {name}")
                    except Exception as e:
                        print(f"   ⚠️  Error deleting test workflow: {e}")
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
                
    except Exception as e:
        print(f"   ⚠️  Cleanup failed: {e}")

def main():
    """Main test function"""
    
    print("🔧 Workflow Creation Fix Test")
    print("=" * 60)
    
    try:
        # Run all tests
        test1_passed = test_agent_service_workflow_creation()
        test2_passed = test_agent_service_single_agent_workflow()
        test3_passed = test_agent_service_implicit_type_detection()
        
        # Summary
        print(f"\n🎯 Test Results Summary:")
        print(f"   Multi-agent workflow creation: {'✅ Passed' if test1_passed else '❌ Failed'}")
        print(f"   Single-agent workflow creation: {'✅ Passed' if test2_passed else '❌ Failed'}")
        print(f"   Implicit type detection: {'✅ Passed' if test3_passed else '❌ Failed'}")
        
        all_passed = test1_passed and test2_passed and test3_passed
        
        if all_passed:
            print(f"\n🎉 All tests passed! Workflow creation fix is working correctly.")
            print(f"   Multi-agent workflows will now be created with proper type and configuration.")
        else:
            print(f"\n❌ Some tests failed. Workflow creation fix needs more work.")
        
        # Cleanup
        cleanup_test_data()
        
        return all_passed
        
    except Exception as e:
        print(f"\n💥 Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
