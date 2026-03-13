#!/usr/bin/env python3

"""
Test script to verify that multi-agent workflows are correctly created with proper type.
This tests the fix for the issue where Agent as Tools workflows were being created as single-agent.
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

def test_multi_agent_workflow_creation():
    """Test creating a multi-agent workflow with Agent as Tools topology"""
    
    print("🧪 Testing Multi-Agent Workflow Type Fix")
    print("=" * 50)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-multi-agent-fix-user-123'
    
    # Test 1: Multi-agent workflow with explicit type
    print("Test 1: Multi-agent workflow with explicit type field")
    
    workflow_data = {
        'name': 'Test Agent as Tools Workflow',
        'description': 'Testing multi-agent type fix',
        'status': 'draft',
        'type': 'multi_agent',  # Explicitly set type
        'configuration': {
            'flowType': 'multi-agent',
            'topology': 'agent-as-tools',
            'agents': [],  # Empty agents array (will be populated later)
            'connections': [],
            'settings': {}
        }
    }
    
    result = dynamodb_service.create_workflow(user_id, workflow_data)
    
    if result['success']:
        workflow_id = result['workflow_id']
        print(f"✅ Multi-agent workflow created successfully!")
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
        print(f"❌ Failed to create multi-agent workflow: {result.get('error')}")
        return False

def test_multi_agent_with_agents():
    """Test creating a multi-agent workflow with actual agents"""
    
    print(f"\nTest 2: Multi-agent workflow with actual agents")
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-multi-agent-agents-user-123'
    
    # Create orchestrator agent
    orchestrator_agent = {
        'name': 'Test Orchestrator',
        'description': 'Test orchestrator agent',
        'modelProvider': 'bedrock',
        'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
        'systemPrompt': 'You are a test orchestrator.'
    }
    
    # Create tool agent
    tool_agent = {
        'name': 'Test Tool Agent',
        'description': 'Test tool agent',
        'modelProvider': 'bedrock',
        'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
        'systemPrompt': 'You are a test tool agent.'
    }
    
    workflow_data = {
        'name': 'Test Agent as Tools with Agents',
        'description': 'Testing multi-agent with actual agents',
        'status': 'draft',
        'type': 'multi_agent',  # Explicitly set type
        'configuration': {
            'flowType': 'multi-agent',
            'topology': 'agent-as-tools',
            'agents': [orchestrator_agent, tool_agent],  # Two agents
            'connections': [],
            'settings': {}
        }
    }
    
    result = dynamodb_service.create_workflow(user_id, workflow_data)
    
    if result['success']:
        workflow_id = result['workflow_id']
        print(f"✅ Multi-agent workflow with agents created successfully!")
        
        # Verify the workflow
        verify_result = dynamodb_service.get_workflow(user_id, workflow_id)
        if verify_result['success']:
            workflow = verify_result['data']
            workflow_type = workflow.get('type')
            agents = workflow.get('configuration', {}).get('agents', [])
            
            print(f"   Workflow type: {workflow_type}")
            print(f"   Agents count: {len(agents)}")
            
            type_correct = workflow_type == 'multi_agent'
            agents_correct = len(agents) == 2
            
            print(f"   Type correct: {'✅' if type_correct else '❌'}")
            print(f"   Agents count correct: {'✅' if agents_correct else '❌'}")
            
            # Clean up
            cleanup_result = dynamodb_service.delete_workflow(user_id, workflow_id)
            if cleanup_result['success']:
                print(f"   Cleanup: ✅")
            
            return type_correct and agents_correct
        else:
            print(f"❌ Failed to verify workflow: {verify_result.get('error')}")
            return False
    else:
        print(f"❌ Failed to create multi-agent workflow: {result.get('error')}")
        return False

def test_backend_type_computation():
    """Test the backend type computation logic"""
    
    print(f"\nTest 3: Backend type computation logic")
    
    dynamodb_service = DynamoDBService()
    
    # Test cases
    test_cases = [
        {
            'name': 'Explicit multi_agent type',
            'data': {
                'type': 'multi_agent',
                'configuration': {'flowType': 'multi-agent', 'agents': []}
            },
            'expected': 'multi_agent'
        },
        {
            'name': 'Explicit single_agent type',
            'data': {
                'type': 'single_agent',
                'configuration': {'flowType': 'single-agent', 'agents': []}
            },
            'expected': 'single_agent'
        },
        {
            'name': 'FlowType multi-agent',
            'data': {
                'configuration': {'flowType': 'multi-agent', 'agents': []}
            },
            'expected': 'multi_agent'
        },
        {
            'name': 'FlowType single-agent',
            'data': {
                'configuration': {'flowType': 'single-agent', 'agents': []}
            },
            'expected': 'single_agent'
        },
        {
            'name': 'Multiple agents (fallback)',
            'data': {
                'configuration': {'agents': [{'name': 'Agent1'}, {'name': 'Agent2'}]}
            },
            'expected': 'multi_agent'
        },
        {
            'name': 'Single agent (fallback)',
            'data': {
                'configuration': {'agents': [{'name': 'Agent1'}]}
            },
            'expected': 'single_agent'
        }
    ]
    
    all_passed = True
    
    for test_case in test_cases:
        computed_type = dynamodb_service._compute_effective_type(test_case['data'])
        passed = computed_type == test_case['expected']
        
        print(f"   {test_case['name']}: {'✅' if passed else '❌'} (got: {computed_type}, expected: {test_case['expected']})")
        
        if not passed:
            all_passed = False
    
    return all_passed

def main():
    """Main test function"""
    print("🧪 Multi-Agent Workflow Type Fix Test")
    print("=" * 60)
    
    try:
        # Test 1: Multi-agent workflow creation
        test1_success = test_multi_agent_workflow_creation()
        
        # Test 2: Multi-agent with agents
        test2_success = test_multi_agent_with_agents()
        
        # Test 3: Backend type computation
        test3_success = test_backend_type_computation()
        
        # Summary
        print(f"\n🎯 Test Results Summary:")
        print(f"   Multi-agent workflow creation: {'✅' if test1_success else '❌'}")
        print(f"   Multi-agent with agents: {'✅' if test2_success else '❌'}")
        print(f"   Backend type computation: {'✅' if test3_success else '❌'}")
        
        if test1_success and test2_success and test3_success:
            print(f"\n🎉 All tests passed! Multi-agent workflow type fix is working correctly.")
            print(f"\n📝 Fix Summary:")
            print(f"   • Frontend now explicitly sets 'type' field for multi-agent workflows")
            print(f"   • Backend correctly respects explicit type field")
            print(f"   • Agent as Tools workflows will be created as multi_agent type")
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
