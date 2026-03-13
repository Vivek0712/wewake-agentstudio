#!/usr/bin/env python3

"""
Script to check the bib-1 workflow that has missing topology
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

def find_bib1_workflow():
    """Find the bib-1 workflow in the database"""
    
    print("🔍 Searching for bib-1 workflow...")
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Scan all workflows to find bib-1
        scan_kwargs = {}
        found_workflows = []
        last_evaluated_key = None
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = dynamodb_service.table.scan(**scan_kwargs)
            items = response.get('Items', [])
            
            # Look for workflows with name containing 'bib-1'
            for item in items:
                workflow_name = item.get('name', '')
                if 'bib-1' in workflow_name.lower():
                    found_workflows.append(item)
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
        
        if found_workflows:
            print(f"✅ Found {len(found_workflows)} workflow(s) with 'bib-1' in the name:")
            for i, workflow in enumerate(found_workflows):
                print(f"   {i+1}. {workflow.get('name')} (ID: {workflow.get('workflow_id')})")
                print(f"      Type: {workflow.get('type')}")
                print(f"      Status: {workflow.get('status')}")
                print(f"      Created: {workflow.get('created_at')}")
            return found_workflows
        else:
            print("❌ No workflows found with 'bib-1' in the name")
            return []
            
    except Exception as e:
        print(f"❌ Error searching for bib-1 workflow: {e}")
        return []

def analyze_bib1_workflow(workflow):
    """Analyze the bib-1 workflow in detail"""
    
    print(f"\n🔍 Analyzing bib-1 workflow: {workflow.get('name')}")
    print("=" * 80)
    
    # Basic workflow info
    print(f"📝 Workflow ID: {workflow.get('workflow_id')}")
    print(f"📝 User ID: {workflow.get('user_id')}")
    print(f"📝 Name: {workflow.get('name')}")
    print(f"📝 Description: {workflow.get('description')}")
    print(f"📝 Status: {workflow.get('status')}")
    print(f"📝 Created: {workflow.get('created_at')}")
    print(f"📝 Updated: {workflow.get('updated_at')}")
    
    # Type analysis
    workflow_type = workflow.get('type')
    print(f"\n🎯 Type Analysis:")
    print(f"   Current Type: {workflow_type}")
    
    # Configuration analysis
    configuration = workflow.get('configuration', {})
    print(f"\n📋 Configuration Analysis:")
    print(f"   Flow Type: {configuration.get('flowType')}")
    print(f"   Topology: {configuration.get('topology')}")
    print(f"   Agents Count: {len(configuration.get('agents', []))}")
    print(f"   Connections Count: {len(configuration.get('connections', []))}")
    
    # Agents analysis
    agents = configuration.get('agents', [])
    print(f"\n🤖 Agents Analysis:")
    print(f"   Agents Array Type: {type(agents)}")
    print(f"   Agents Array Length: {len(agents)}")
    
    if agents:
        for i, agent in enumerate(agents):
            print(f"\n   Agent {i+1}:")
            print(f"     Name: {agent.get('name')}")
            print(f"     Description: {agent.get('description')}")
            print(f"     Model Provider: {agent.get('modelProvider')}")
            print(f"     Model ID: {agent.get('modelId')}")
            print(f"     Selected Tools: {len(agent.get('selectedTools', []))}")
            print(f"     Custom Tools: {len(agent.get('customTools', []))}")
            
            # Check for role or position in multi-agent setup
            role = agent.get('role')
            if role:
                print(f"     Role: {role}")
            
            # Check if this is a placeholder agent
            is_placeholder = agent.get('is_placeholder', False)
            if is_placeholder:
                print(f"     ⚠️  This is a placeholder agent")
    else:
        print("   ⚠️  No agents configured")
    
    # Check if this should be multi-agent based on user intent
    print(f"\n🔍 Multi-Agent Intent Analysis:")
    
    # Check if topology suggests multi-agent intent
    topology = configuration.get('topology')
    if topology == 'agent-as-tools':
        print(f"   ✅ Topology 'agent-as-tools' suggests multi-agent intent")
    elif topology:
        print(f"   ⚠️  Topology '{topology}' suggests multi-agent intent")
    else:
        print(f"   ❌ No topology set - unclear intent")
    
    # Check if flow type suggests multi-agent intent
    flow_type = configuration.get('flowType')
    if flow_type == 'multi-agent':
        print(f"   ✅ Flow type 'multi-agent' suggests multi-agent intent")
    elif flow_type == 'single-agent':
        print(f"   ❌ Flow type 'single-agent' suggests single-agent intent")
    else:
        print(f"   ⚠️  Flow type '{flow_type}' - unclear intent")
    
    # Check if agents count suggests multi-agent intent
    agents_count = len(agents)
    if agents_count > 1:
        print(f"   ✅ {agents_count} agents suggests multi-agent intent")
    elif agents_count == 1:
        print(f"   ⚠️  1 agent - could be single-agent or multi-agent with one agent")
    else:
        print(f"   ⚠️  0 agents - could be multi-agent (agents added later) or empty single-agent")
    
    # Determine if this should be multi-agent
    should_be_multi_agent = (
        topology == 'agent-as-tools' or 
        flow_type == 'multi-agent' or 
        agents_count > 1
    )
    
    print(f"\n🎯 Conclusion:")
    print(f"   Should be multi-agent: {'✅ Yes' if should_be_multi_agent else '❌ No'}")
    print(f"   Current type: {workflow_type}")
    print(f"   Type mismatch: {'❌ Yes' if should_be_multi_agent and workflow_type != 'multi_agent' else '✅ No'}")
    print(f"   Missing topology: {'❌ Yes' if should_be_multi_agent and not topology else '✅ No'}")
    
    return should_be_multi_agent and workflow_type != 'multi_agent'

def fix_bib1_workflow(workflow):
    """Fix the bib-1 workflow to have proper topology"""
    
    print(f"\n🔧 Fixing bib-1 workflow to have proper topology...")
    
    user_id = workflow.get('user_id')
    workflow_id = workflow.get('workflow_id')
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Prepare the fix
        print(f"   Updating workflow configuration...")
        
        # Update the workflow configuration
        updated_configuration = workflow.get('configuration', {}).copy()
        updated_configuration['topology'] = 'agent-as-tools'  # Set the topology
        
        # Prepare the update
        updates = {
            'configuration': updated_configuration,
            'updated_at': datetime.now().isoformat()
        }
        
        # Apply the fix
        result = dynamodb_service.update_workflow(user_id, workflow_id, updates)
        
        if result['success']:
            print(f"   ✅ Successfully fixed bib-1 workflow!")
            print(f"   📝 New topology: agent-as-tools")
            return True
        else:
            print(f"   ❌ Failed to fix workflow: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error fixing workflow: {e}")
        return False

def main():
    """Main function to check and fix bib-1 workflow"""
    
    print("🔍 bib-1 Workflow Investigation and Fix")
    print("=" * 80)
    
    try:
        # Step 1: Find the bib-1 workflow
        bib1_workflows = find_bib1_workflow()
        
        if not bib1_workflows:
            print("\n❌ No bib-1 workflow found. Please check the workflow name.")
            return False
        
        # Step 2: Analyze the workflow
        needs_fixing = False
        for workflow in bib1_workflows:
            analyze_bib1_workflow(workflow)
            
            # Check if topology is missing
            topology = workflow.get('configuration', {}).get('topology')
            if not topology and workflow.get('type') == 'multi_agent':
                needs_fixing = True
                print(f"\n🔧 This workflow needs to be fixed!")
                print(f"   ❌ Missing topology - should be 'agent-as-tools'")
                
                # Ask if user wants to fix it
                response = input("\nDo you want to fix this workflow? (y/n): ").lower().strip()
                if response in ['y', 'yes']:
                    if fix_bib1_workflow(workflow):
                        print(f"\n🎉 bib-1 workflow has been successfully fixed!")
                        print(f"   It should now have proper topology.")
                    else:
                        print(f"\n❌ Failed to fix the workflow.")
                else:
                    print(f"\n⏭️  Skipping fix for this workflow.")
        
        if not needs_fixing:
            print(f"\n✅ All bib-1 workflows are correctly configured!")
        
        return True
        
    except Exception as e:
        print(f"\n💥 Investigation failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
