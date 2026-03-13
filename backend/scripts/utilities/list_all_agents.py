#!/usr/bin/env python3

"""
Script to list all agents in the database.
This will show all agents in both the agents table and workflows table.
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

def list_agents_table():
    """List all agents in the dedicated agents table"""
    
    print("📋 Agents in dedicated agents table")
    print("=" * 50)
    
    try:
        dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        agents_table = dynamodb.Table('agents')
        
        # Scan the table to get all agents
        response = agents_table.scan()
        agents = response.get('Items', [])
        
        if not agents:
            print("❌ No agents found in agents table")
            return False
        
        print(f"✅ Found {len(agents)} agent(s) in agents table:")
        print()
        
        for i, agent in enumerate(agents, 1):
            print(f"🤖 Agent #{i}:")
            print(f"   ID: {agent.get('id', 'N/A')}")
            print(f"   Name: {agent.get('name', 'N/A')}")
            print(f"   Description: {agent.get('description', 'N/A')}")
            print(f"   User ID: {agent.get('user_id', 'N/A')}")
            print(f"   Created At: {agent.get('created_at', 'N/A')}")
            print(f"   Model Provider: {agent.get('modelProvider', 'N/A')}")
            print(f"   Model ID: {agent.get('modelId', 'N/A')}")
            
            # Show selected tools
            selected_tools = agent.get('selectedTools', [])
            if selected_tools:
                print(f"   Selected Tools: {', '.join(selected_tools)}")
            else:
                print(f"   Selected Tools: None")
            
            print("-" * 40)
        
        return True
        
    except Exception as e:
        print(f"❌ Error listing agents table: {e}")
        import traceback
        traceback.print_exc()
        return False

def list_agents_in_workflows():
    """List all agents found in workflows"""
    
    print("\n📋 Agents in workflows table")
    print("=" * 50)
    
    try:
        dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        workflows_table = dynamodb.Table('dev-agentic-workflows')
        
        # Scan the workflows table
        response = workflows_table.scan()
        workflows = response.get('Items', [])
        
        print(f"📊 Found {len(workflows)} workflow(s)")
        
        # Collect all agents from workflows
        all_agents = []
        
        for workflow in workflows:
            workflow_name = workflow.get('name', 'Unknown')
            workflow_id = workflow.get('workflow_id', 'Unknown')
            user_id = workflow.get('user_id', 'Unknown')
            workflow_type = workflow.get('type', 'Unknown')
            
            # Check agents in workflow configuration
            config = workflow.get('configuration', {})
            agents = config.get('agents', [])
            
            if agents:
                print(f"\n📋 Workflow: {workflow_name} (Type: {workflow_type})")
                print(f"   Workflow ID: {workflow_id}")
                print(f"   User ID: {user_id}")
                print(f"   Agents count: {len(agents)}")
                
                for i, agent in enumerate(agents):
                    agent_name = agent.get('name', 'Unnamed Agent')
                    agent_description = agent.get('description', 'No description')
                    model_provider = agent.get('modelProvider', 'N/A')
                    model_id = agent.get('modelId', 'N/A')
                    
                    print(f"   Agent {i+1}: {agent_name}")
                    print(f"     Description: {agent_description}")
                    print(f"     Model: {model_provider} - {model_id}")
                    
                    # Show selected tools
                    selected_tools = agent.get('selectedTools', [])
                    if selected_tools:
                        print(f"     Tools: {', '.join(selected_tools)}")
                    else:
                        print(f"     Tools: None")
                    
                    all_agents.append({
                        'name': agent_name,
                        'workflow_name': workflow_name,
                        'workflow_id': workflow_id,
                        'user_id': user_id,
                        'workflow_type': workflow_type,
                        'agent_data': agent
                    })
        
        if all_agents:
            print(f"\n📊 Summary: Found {len(all_agents)} total agent(s) across all workflows")
            
            # Show unique agent names
            unique_names = list(set([agent['name'] for agent in all_agents]))
            print(f"📝 Unique agent names: {', '.join(unique_names)}")
        else:
            print(f"\n❌ No agents found in any workflows")
        
        return True
        
    except Exception as e:
        print(f"❌ Error listing workflows: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main function"""
    print("🔍 List All Agents in Database")
    print("=" * 60)
    
    # List agents in dedicated agents table
    found_in_agents = list_agents_table()
    
    # List agents in workflows table
    found_in_workflows = list_agents_in_workflows()
    
    print(f"\n✅ Listing completed")
    
    if not found_in_agents and not found_in_workflows:
        print("❌ No agents found in any table")

if __name__ == '__main__':
    main()
