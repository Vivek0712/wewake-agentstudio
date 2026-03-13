#!/usr/bin/env python3

"""
Script to investigate how the vvike1 workflow was created and understand why
it doesn't match the user's intent (multi-agent with agent as tools)
"""

import boto3
import json
import sys
import os
from datetime import datetime, timedelta
from decimal import Decimal

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from services.dynamodb_service import DynamoDBService

def investigate_vvike1_creation():
    """Investigate how vvike1 workflow was created"""
    
    print("🔍 Investigating vvike1 Workflow Creation Process")
    print("=" * 80)
    
    # Known vvike1 workflow details
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    workflow_id = "4bad2895-9aae-487b-bc67-9ee099dfa973"
    created_at = "2025-08-26T04:59:26.637607+00:00"
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Get the workflow details
        result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if not result['success']:
            print(f"❌ Failed to get workflow: {result.get('error')}")
            return False
        
        workflow = result['data']
        
        print(f"📝 Workflow Details:")
        print(f"   Name: {workflow.get('name')}")
        print(f"   Type: {workflow.get('type')}")
        print(f"   Status: {workflow.get('status')}")
        print(f"   Created: {workflow.get('created_at')}")
        
        # Analyze the creation context
        print(f"\n🔍 Creation Context Analysis:")
        
        # Check if this was created through WorkflowCreationModal
        configuration = workflow.get('configuration', {})
        flow_type = configuration.get('flowType')
        topology = configuration.get('topology')
        agents = configuration.get('agents', [])
        
        print(f"   Flow Type: {flow_type}")
        print(f"   Topology: {topology}")
        print(f"   Agents Count: {len(agents)}")
        
        # Check if there are any clues about the creation path
        agent_builder_state = workflow.get('agent_builder_state', {})
        marketplace_config = workflow.get('marketplace_config', {})
        
        print(f"\n🔍 Creation Path Clues:")
        print(f"   Agent Builder State: {'Present' if agent_builder_state else 'Not present'}")
        print(f"   Marketplace Config: {'Present' if marketplace_config else 'Not present'}")
        
        # Check for any recent workflows by the same user
        print(f"\n🔍 Recent Workflows by Same User:")
        recent_workflows = find_recent_workflows_by_user(user_id, created_at)
        
        if recent_workflows:
            print(f"   Found {len(recent_workflows)} recent workflows:")
            for i, recent_workflow in enumerate(recent_workflows):
                print(f"     {i+1}. {recent_workflow.get('name')} - Type: {recent_workflow.get('type')} - Created: {recent_workflow.get('created_at')}")
        else:
            print(f"   No other recent workflows found")
        
        # Analyze the workflow structure to understand creation intent
        print(f"\n🔍 Workflow Structure Analysis:")
        
        # Check if this looks like it was created through different paths
        if flow_type == 'single-agent' and not topology and len(agents) == 0:
            print(f"   ⚠️  This looks like it was created through a simplified path")
            print(f"   ⚠️  Possibly created through AgentBuilder or direct API call")
            print(f"   ⚠️  Missing topology and flow type suggests incomplete creation")
        
        elif flow_type == 'single-agent' and len(agents) > 0:
            print(f"   ✅ This looks like a proper single-agent workflow")
            print(f"   ✅ Has agents configured")
        
        elif flow_type == 'multi-agent' and topology:
            print(f"   ✅ This looks like a proper multi-agent workflow")
            print(f"   ✅ Has topology configured")
        
        else:
            print(f"   ❓ Unclear creation pattern")
        
        # Check if this might be a workflow that was supposed to be multi-agent
        print(f"\n🔍 Multi-Agent Intent Analysis:")
        
        # Look for any clues that suggest multi-agent intent
        workflow_name = workflow.get('name', '').lower()
        description = workflow.get('description', '').lower()
        
        multi_agent_keywords = ['multi', 'agent', 'tools', 'orchestrator', 'collaboration']
        found_keywords = []
        
        for keyword in multi_agent_keywords:
            if keyword in workflow_name or keyword in description:
                found_keywords.append(keyword)
        
        if found_keywords:
            print(f"   🔍 Found multi-agent related keywords: {', '.join(found_keywords)}")
            print(f"   ⚠️  This might suggest multi-agent intent")
        else:
            print(f"   📝 No multi-agent keywords found in name or description")
        
        # Check if this was created around the same time as other multi-agent workflows
        print(f"\n🔍 Temporal Analysis:")
        
        # Look for other workflows created around the same time
        similar_time_workflows = find_workflows_around_time(created_at, timedelta(hours=1))
        
        if similar_time_workflows:
            print(f"   Found {len(similar_time_workflows)} workflows created around the same time:")
            for i, similar_workflow in enumerate(similar_time_workflows):
                print(f"     {i+1}. {similar_workflow.get('name')} - Type: {similar_workflow.get('type')} - Created: {similar_workflow.get('created_at')}")
                
                # Check if any of these are multi-agent
                if similar_workflow.get('type') == 'multi_agent':
                    print(f"        ✅ This is a multi-agent workflow created around the same time!")
        
        # Provide recommendations
        print(f"\n🎯 Recommendations:")
        
        if flow_type == 'single-agent' and not topology and len(agents) == 0:
            print(f"   🔧 This workflow appears to be incomplete or created through a different path")
            print(f"   🔧 It might have been intended as multi-agent but created as single-agent")
            print(f"   🔧 Recommendation: Recreate the workflow using the WorkflowCreationModal")
            print(f"   🔧 Or fix it by updating the type and configuration")
        
        elif flow_type == 'single-agent' and len(agents) > 0:
            print(f"   ✅ This appears to be a properly created single-agent workflow")
            print(f"   ✅ If you intended multi-agent, you may need to recreate it")
        
        return True
        
    except Exception as e:
        print(f"❌ Error investigating workflow creation: {e}")
        import traceback
        traceback.print_exc()
        return False

def find_recent_workflows_by_user(user_id, created_at, hours_back=24):
    """Find recent workflows by the same user"""
    
    try:
        dynamodb = boto3.resource('dynamodb')
        workflows_table = dynamodb.Table('dev-agentic-workflows')
        
        # Calculate time range
        created_time = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
        start_time = created_time - timedelta(hours=hours_back)
        
        # Scan for workflows by this user
        response = workflows_table.scan(
            FilterExpression='user_id = :user_id',
            ExpressionAttributeValues={
                ':user_id': user_id
            }
        )
        
        workflows = response.get('Items', [])
        
        # Filter by time
        recent_workflows = []
        for workflow in workflows:
            workflow_created = workflow.get('created_at')
            if workflow_created:
                try:
                    workflow_time = datetime.fromisoformat(workflow_created.replace('Z', '+00:00'))
                    if start_time <= workflow_time <= created_time:
                        recent_workflows.append(workflow)
                except:
                    continue
        
        return recent_workflows
        
    except Exception as e:
        print(f"Error finding recent workflows: {e}")
        return []

def find_workflows_around_time(created_at, time_window):
    """Find workflows created around the same time"""
    
    try:
        dynamodb = boto3.resource('dynamodb')
        workflows_table = dynamodb.Table('dev-agentic-workflows')
        
        # Calculate time range
        created_time = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
        start_time = created_time - time_window
        end_time = created_time + time_window
        
        # Scan all workflows
        response = workflows_table.scan()
        workflows = response.get('Items', [])
        
        # Filter by time
        similar_time_workflows = []
        for workflow in workflows:
            workflow_created = workflow.get('created_at')
            if workflow_created:
                try:
                    workflow_time = datetime.fromisoformat(workflow_created.replace('Z', '+00:00'))
                    if start_time <= workflow_time <= end_time:
                        similar_time_workflows.append(workflow)
                except:
                    continue
        
        return similar_time_workflows
        
    except Exception as e:
        print(f"Error finding workflows around time: {e}")
        return []

def main():
    """Main function to investigate vvike1 creation"""
    
    try:
        return investigate_vvike1_creation()
        
    except Exception as e:
        print(f"💥 Investigation failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
