#!/usr/bin/env python3

"""
Test script to verify the fix for mult2 workflow type issue.
This tests that explicit type field is respected by the backend.
"""

import boto3
import json
import uuid
from datetime import datetime
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from services.dynamodb_service import DynamoDBService

def test_mult2_workflow_creation():
    """Test creating a workflow like mult2 with explicit multi_agent type"""
    
    print("🧪 Testing mult2 Workflow Type Fix")
    print("=" * 45)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-mult2-fix-user-123'
    
    # Create workflow data similar to what mult2 should be
    workflow_data = {
        'name': 'mult2',
        'description': 'Multi-agent workflow with Agent as Tools topology',
        'status': 'draft',
        'type': 'multi_agent',  # Explicit type from frontend
        'configuration': {
            'flowType': 'multi-agent',
            'topology': 'agent-as-tools',  # Agent as Tools pattern
            'agents': [],  # Empty agents array (will be populated later)
            'connections': [],
            'settings': {}
        }
    }
    
    print(f"Creating workflow with explicit type: {workflow_data['type']}")
    print(f"Configuration flowType: {workflow_data['configuration']['flowType']}")
    print(f"Configuration topology: {workflow_data['configuration']['topology']}")
    
    result = dynamodb_service.create_workflow(user_id, workflow_data)
    
    if result['success']:
        workflow_id = result['workflow_id']
        print(f"✅ Workflow created successfully!")
        print(f"   Workflow ID: {workflow_id}")
        
        # Verify the workflow was created with correct type
        verify_result = dynamodb_service.get_workflow(user_id, workflow_id)
        if verify_result['success']:
            workflow = verify_result['data']
            workflow_type = workflow.get('type')
            flow_type = workflow.get('configuration', {}).get('flowType')
            topology = workflow.get('configuration', {}).get('topology')
            
            print(f"\n🔍 Verification Results:")
            print(f"   Workflow type: {workflow_type}")
            print(f"   Flow type: {flow_type}")
            print(f"   Topology: {topology}")
            print(f"   Agents count: {len(workflow.get('configuration', {}).get('agents', []))}")
            
            # Check if type is correct
            type_correct = workflow_type == 'multi_agent'
            flow_type_correct = flow_type == 'multi-agent'
            topology_correct = topology == 'agent-as-tools'
            
            print(f"\n✅ Type verification:")
            print(f"   Workflow type correct: {'✅' if type_correct else '❌'}")
            print(f"   Flow type correct: {'✅' if flow_type_correct else '❌'}")
            print(f"   Topology correct: {'✅' if topology_correct else '❌'}")
            
            if type_correct and flow_type_correct and topology_correct:
                print(f"\n🎉 SUCCESS: mult2-style workflow correctly created as multi_agent!")
            else:
                print(f"\n❌ FAILED: mult2-style workflow incorrectly created!")
            
            # Clean up
            cleanup_result = dynamodb_service.delete_workflow(user_id, workflow_id)
            if cleanup_result['success']:
                print(f"   Cleanup: ✅")
            else:
                print(f"   Cleanup: ❌ {cleanup_result.get('error')}")
            
            return type_correct and flow_type_correct and topology_correct
        else:
            print(f"❌ Failed to verify workflow: {verify_result.get('error')}")
            return False
    else:
        print(f"❌ Failed to create workflow: {result.get('error')}")
        return False

def test_backend_type_respect():
    """Test that backend respects explicit type field"""
    
    print(f"\n🧪 Testing Backend Type Respect")
    print("=" * 40)
    
    dynamodb_service = DynamoDBService()
    
    # Test cases for explicit type respect
    test_cases = [
        {
            'name': 'Explicit multi_agent with empty agents (like mult2)',
            'data': {
                'name': 'test-multi-agent',
                'type': 'multi_agent',  # Explicit choice
                'configuration': {
                    'flowType': 'multi-agent',
                    'topology': 'agent-as-tools',
                    'agents': []  # Empty agents
                }
            },
            'expected_type': 'multi_agent'
        },
        {
            'name': 'Explicit single_agent with empty agents',
            'data': {
                'name': 'test-single-agent',
                'type': 'single_agent',  # Explicit choice
                'configuration': {
                    'flowType': 'single-agent',
                    'agents': []  # Empty agents
                }
            },
            'expected_type': 'single_agent'
        },
        {
            'name': 'No explicit type (fallback to computed)',
            'data': {
                'name': 'test-computed',
                'configuration': {
                    'flowType': 'multi-agent',
                    'agents': [{'name': 'Agent1'}, {'name': 'Agent2'}]  # Multiple agents
                }
            },
            'expected_type': 'multi_agent'  # Should be computed from agents count
        }
    ]
    
    all_passed = True
    
    for test_case in test_cases:
        computed_type = dynamodb_service._compute_effective_type(test_case['data'])
        passed = computed_type == test_case['expected_type']
        
        print(f"   {test_case['name']}: {'✅' if passed else '❌'} (got: {computed_type}, expected: {test_case['expected_type']})")
        
        if not passed:
            all_passed = False
    
    return all_passed

def test_actual_workflow_creation():
    """Test actual workflow creation with explicit type"""
    
    print(f"\n🧪 Testing Actual Workflow Creation")
    print("=" * 45)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-actual-creation-user-123'
    
    # Test both single and multi-agent workflows
    test_workflows = [
        {
            'name': 'test-single-agent-workflow',
            'type': 'single_agent',
            'expected_type': 'single_agent',
            'description': 'Single agent workflow test'
        },
        {
            'name': 'test-multi-agent-workflow',
            'type': 'multi_agent',
            'expected_type': 'multi_agent',
            'description': 'Multi agent workflow test (like mult2)'
        }
    ]
    
    all_passed = True
    
    for test_workflow in test_workflows:
        print(f"\nTesting {test_workflow['name']}...")
        
        workflow_data = {
            'name': test_workflow['name'],
            'description': test_workflow['description'],
            'status': 'draft',
            'type': test_workflow['type'],  # Explicit type
            'configuration': {
                'flowType': 'single-agent' if test_workflow['type'] == 'single_agent' else 'multi-agent',
                'topology': None if test_workflow['type'] == 'single_agent' else 'agent-as-tools',
                'agents': [],
                'connections': [],
                'settings': {}
            }
        }
        
        result = dynamodb_service.create_workflow(user_id, workflow_data)
        
        if result['success']:
            workflow_id = result['workflow_id']
            
            # Verify the workflow
            verify_result = dynamodb_service.get_workflow(user_id, workflow_id)
            if verify_result['success']:
                workflow = verify_result['data']
                actual_type = workflow.get('type')
                
                type_correct = actual_type == test_workflow['expected_type']
                print(f"   {test_workflow['name']}: {'✅' if type_correct else '❌'} (got: {actual_type}, expected: {test_workflow['expected_type']})")
                
                if not type_correct:
                    all_passed = False
                
                # Clean up
                cleanup_result = dynamodb_service.delete_workflow(user_id, workflow_id)
                if not cleanup_result['success']:
                    print(f"   ⚠️  Cleanup failed: {cleanup_result.get('error')}")
            else:
                print(f"   ❌ Verification failed: {verify_result.get('error')}")
                all_passed = False
        else:
            print(f"   ❌ Creation failed: {result.get('error')}")
            all_passed = False
    
    return all_passed

def main():
    """Main test function"""
    print("🧪 mult2 Workflow Type Fix Test")
    print("=" * 50)
    
    try:
        # Test 1: mult2-style workflow creation
        test1_success = test_mult2_workflow_creation()
        
        # Test 2: Backend type respect
        test2_success = test_backend_type_respect()
        
        # Test 3: Actual workflow creation
        test3_success = test_actual_workflow_creation()
        
        # Summary
        print(f"\n🎯 Test Results Summary:")
        print(f"   mult2-style workflow creation: {'✅' if test1_success else '❌'}")
        print(f"   Backend type respect: {'✅' if test2_success else '❌'}")
        print(f"   Actual workflow creation: {'✅' if test3_success else '❌'}")
        
        if test1_success and test2_success and test3_success:
            print(f"\n🎉 All tests passed! mult2 workflow type fix is working correctly.")
            print(f"\n📝 Fix Summary:")
            print(f"   • Backend now respects explicit 'type' field from frontend")
            print(f"   • Explicit 'multi_agent' type overrides computed type")
            print(f"   • Agent as Tools workflows will be correctly created as multi_agent")
            print(f"   • mult2 and similar workflows should now work correctly")
            return True
        else:
            print(f"\n❌ Some tests failed!")
            return False
            
    except Exception as e:
        print(f"\n💥 Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
