#!/usr/bin/env python3

"""
Detailed script to get mul8 configuration and related configurations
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

def get_mul8_workflow_details():
    """Get detailed information about the mul8 workflow"""
    print("🔍 Getting detailed mul8 workflow configuration...")
    
    # Known mul8 workflow details from previous scan
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    workflow_id = "2345a778-8f4f-4db5-a143-940584072858"
    
    dynamodb_service = DynamoDBService()
    
    try:
        result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if result['success']:
            workflow = result['data']
            print(f"✅ Found mul8 workflow: {workflow.get('name', 'Unknown')}")
            
            print("\n📋 Complete Mul8 Workflow Configuration:")
            print("=" * 80)
            print(json.dumps(workflow, indent=2, default=str))
            
            # Analyze the configuration structure
            print("\n🔍 Configuration Analysis:")
            print("=" * 80)
            
            # Check if this is a placeholder or incomplete configuration
            agents = workflow.get('configuration', {}).get('agents', [])
            if not agents:
                print("⚠️  No agents configured in this workflow")
                print("   This appears to be an empty or placeholder workflow")
            
            # Check agent builder state
            builder_state = workflow.get('agent_builder_state', {})
            if builder_state:
                print(f"📝 Agent Builder State: {len(builder_state)} fields")
                print(f"   Keys: {list(builder_state.keys())}")
            else:
                print("📝 Agent Builder State: Empty")
            
            # Check marketplace config
            marketplace_config = workflow.get('marketplace_config', {})
            if marketplace_config:
                print(f"🌐 Marketplace Config: {len(marketplace_config)} fields")
                print(f"   Keys: {list(marketplace_config.keys())}")
            else:
                print("🌐 Marketplace Config: Empty")
            
            # Check for any patterns or related configurations
            print("\n🔍 Looking for related configurations...")
            check_for_related_configs(user_id)
            
            return workflow
        else:
            print(f"❌ Failed to get mul8 workflow: {result.get('error')}")
            return None
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        return None

def check_for_related_configs(user_id):
    """Check for other configurations by the same user or with similar patterns"""
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Get all workflows by this user
        result = dynamodb_service.list_workflows(user_id)
        
        if result['success']:
            workflows = result['workflows']
            print(f"📊 Found {len(workflows)} workflows by this user:")
            
            for workflow in workflows:
                workflow_name = workflow.get('name', 'Unknown')
                workflow_id = workflow.get('workflow_id', 'Unknown')
                workflow_type = workflow.get('type', 'Unknown')
                workflow_status = workflow.get('status', 'Unknown')
                
                print(f"   • {workflow_name} (ID: {workflow_id})")
                print(f"     Type: {workflow_type}, Status: {workflow_status}")
                
                # Check if this workflow has any agents configured
                agents = workflow.get('configuration', {}).get('agents', [])
                if agents:
                    print(f"     Agents: {len(agents)} configured")
                    for i, agent in enumerate(agents):
                        agent_name = agent.get('name', 'Unknown')
                        agent_model = agent.get('modelProvider', 'Unknown')
                        print(f"       Agent {i+1}: {agent_name} ({agent_model})")
                else:
                    print(f"     Agents: None configured")
                
                print()
        else:
            print(f"❌ Failed to get user workflows: {result.get('error')}")
            
    except Exception as e:
        print(f"❌ Error checking related configs: {e}")

def check_for_mul8_patterns():
    """Check for any patterns or naming conventions related to mul8"""
    print("\n🔍 Checking for mul8-related patterns in database...")
    
    try:
        # Get DynamoDB resource to scan all workflows
        dynamodb = boto3.resource('dynamodb')
        workflows_table = dynamodb.Table('dev-agentic-workflows')
        
        # Scan all workflows for any mul8-related patterns
        response = workflows_table.scan()
        workflows = response.get('Items', [])
        
        mul8_patterns = []
        
        for workflow in workflows:
            workflow_name = workflow.get('name', '').lower()
            workflow_description = workflow.get('description', '').lower()
            
            # Check for various mul8-related patterns
            patterns = ['mul8', 'multi', 'mult', '8', 'multi-agent', 'multi_agent']
            
            for pattern in patterns:
                if pattern in workflow_name or pattern in workflow_description:
                    mul8_patterns.append({
                        'workflow_id': workflow.get('workflow_id'),
                        'user_id': workflow.get('user_id'),
                        'name': workflow.get('name'),
                        'description': workflow.get('description'),
                        'pattern_found': pattern,
                        'type': workflow.get('type'),
                        'status': workflow.get('status')
                    })
                    break
        
        if mul8_patterns:
            print(f"📊 Found {len(mul8_patterns)} workflows with mul8-related patterns:")
            for pattern in mul8_patterns:
                print(f"   • {pattern['name']} (ID: {pattern['workflow_id']})")
                print(f"     Pattern: {pattern['pattern_found']}")
                print(f"     Type: {pattern['type']}, Status: {pattern['status']}")
                print(f"     Description: {pattern['description']}")
                print()
        else:
            print("✅ No mul8-related patterns found in other workflows")
            
    except Exception as e:
        print(f"❌ Error checking for patterns: {e}")

def check_agent_builder_state():
    """Check if there's any agent builder state for mul8"""
    print("\n🔍 Checking agent builder state for mul8...")
    
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    workflow_id = "2345a778-8f4f-4db5-a143-940584072858"
    
    dynamodb_service = DynamoDBService()
    
    try:
        result = dynamodb_service.get_agent_builder_state(user_id, workflow_id)
        
        if result['success']:
            builder_state = result.get('data', {})
            if builder_state:
                print("✅ Found agent builder state:")
                print(json.dumps(builder_state, indent=2, default=str))
            else:
                print("📝 Agent builder state is empty")
        else:
            print(f"❌ Failed to get agent builder state: {result.get('error')}")
            
    except Exception as e:
        print(f"❌ Error checking agent builder state: {e}")

def main():
    """Main function to get detailed mul8 configuration"""
    print("🔍 Detailed Mul8 Configuration Analysis")
    print("=" * 80)
    
    try:
        # Get detailed mul8 workflow configuration
        mul8_workflow = get_mul8_workflow_details()
        
        # Check for related configurations
        check_for_mul8_patterns()
        
        # Check agent builder state
        check_agent_builder_state()
        
        print("\n📊 Summary:")
        print("=" * 80)
        if mul8_workflow:
            print("✅ Mul8 workflow found and analyzed")
            print(f"   Name: {mul8_workflow.get('name')}")
            print(f"   Type: {mul8_workflow.get('type')}")
            print(f"   Status: {mul8_workflow.get('status')}")
            print(f"   Created: {mul8_workflow.get('created_at')}")
            print(f"   Updated: {mul8_workflow.get('updated_at')}")
            
            # Check if this is a complete configuration
            agents = mul8_workflow.get('configuration', {}).get('agents', [])
            if agents:
                print(f"   Agents: {len(agents)} configured")
            else:
                print("   Agents: None configured (placeholder workflow)")
        else:
            print("❌ Mul8 workflow not found or could not be retrieved")
        
        return True
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
