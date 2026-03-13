#!/usr/bin/env python3

"""
Script to list available DynamoDB tables and search for agents.
This will help us find where the "test-2" agent is stored.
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

def list_dynamodb_tables():
    """List all available DynamoDB tables"""
    
    print("📋 Available DynamoDB Tables")
    print("=" * 50)
    
    try:
        dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        dynamodb_client = boto3.client('dynamodb', region_name='us-east-1')
        
        # List all tables
        response = dynamodb_client.list_tables()
        tables = response.get('TableNames', [])
        
        if not tables:
            print("❌ No tables found")
            return []
        
        print(f"✅ Found {len(tables)} table(s):")
        for i, table_name in enumerate(tables, 1):
            print(f"   {i}. {table_name}")
        
        return tables
        
    except Exception as e:
        print(f"❌ Error listing tables: {e}")
        return []

def search_agents_in_workflows_table():
    """Search for agents in the workflows table"""
    
    print(f"\n🔍 Searching for agents in workflows table")
    print("=" * 50)
    
    try:
        dynamodb_service = DynamoDBService()
        
        # Get all workflows
        response = dynamodb_service.list_workflows()
        
        if not response['success']:
            print(f"❌ Failed to list workflows: {response.get('error')}")
            return False
        
        workflows = response.get('workflows', [])
        print(f"📊 Found {len(workflows)} workflow(s)")
        
        # Search for agents in workflow configurations
        found_agents = []
        
        for workflow in workflows:
            workflow_name = workflow.get('name', 'Unknown')
            workflow_id = workflow.get('workflow_id', 'Unknown')
            
            # Check agents in workflow configuration
            config = workflow.get('configuration', {})
            agents = config.get('agents', [])
            
            if agents:
                print(f"\n📋 Workflow: {workflow_name} (ID: {workflow_id})")
                print(f"   Agents count: {len(agents)}")
                
                for i, agent in enumerate(agents):
                    agent_name = agent.get('name', 'Unnamed Agent')
                    print(f"   Agent {i+1}: {agent_name}")
                    
                    # Check if this is the agent we're looking for
                    if agent_name == "test-2":
                        found_agents.append({
                            'workflow_name': workflow_name,
                            'workflow_id': workflow_id,
                            'agent_index': i,
                            'agent_data': agent
                        })
        
        # Display found agents
        if found_agents:
            print(f"\n🎯 Found {len(found_agents)} instance(s) of 'test-2' agent:")
            for i, found_agent in enumerate(found_agents, 1):
                print(f"\n🤖 Instance #{i}:")
                print(f"   Workflow: {found_agent['workflow_name']}")
                print(f"   Workflow ID: {found_agent['workflow_id']}")
                print(f"   Agent Index: {found_agent['agent_index']}")
                
                # Display agent details
                agent_data = found_agent['agent_data']
                print(f"\n📋 Agent Details:")
                print(f"   Name: {agent_data.get('name', 'N/A')}")
                print(f"   Description: {agent_data.get('description', 'N/A')}")
                print(f"   Model Provider: {agent_data.get('modelProvider', 'N/A')}")
                print(f"   Model ID: {agent_data.get('modelId', 'N/A')}")
                print(f"   System Prompt: {agent_data.get('systemPrompt', 'N/A')[:100]}{'...' if len(agent_data.get('systemPrompt', '')) > 100 else ''}")
                
                # Display tools
                selected_tools = agent_data.get('selectedTools', [])
                print(f"   Selected Tools: {', '.join(selected_tools) if selected_tools else 'None'}")
                
                # Display full JSON
                print(f"\n📄 Full Agent Data:")
                print(json.dumps(agent_data, indent=2, default=str))
        else:
            print(f"\n❌ No agent named 'test-2' found in workflows")
        
        return True
        
    except Exception as e:
        print(f"❌ Error searching workflows: {e}")
        import traceback
        traceback.print_exc()
        return False

def search_agents_in_agents_table():
    """Search for agents in the dedicated agents table"""
    
    print(f"\n🔍 Searching for agents in dedicated agents table")
    print("=" * 50)
    
    try:
        # Try different possible table names
        possible_table_names = ['agents', 'dev-agentic-agents', 'agentic-agents']
        
        dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        
        for table_name in possible_table_names:
            try:
                print(f"🔍 Trying table: {table_name}")
                table = dynamodb.Table(table_name)
                
                # Try to scan the table
                response = table.scan(
                    FilterExpression='#name = :name',
                    ExpressionAttributeNames={
                        '#name': 'name'
                    },
                    ExpressionAttributeValues={
                        ':name': 'test-2'
                    }
                )
                
                agents = response.get('Items', [])
                
                if agents:
                    print(f"✅ Found {len(agents)} agent(s) in table '{table_name}':")
                    for i, agent in enumerate(agents, 1):
                        print(f"\n🤖 Agent #{i}:")
                        print(f"   ID: {agent.get('id', 'N/A')}")
                        print(f"   Name: {agent.get('name', 'N/A')}")
                        print(f"   Description: {agent.get('description', 'N/A')}")
                        print(f"   User ID: {agent.get('user_id', 'N/A')}")
                        
                        # Display full JSON
                        print(f"\n📄 Full Agent Data:")
                        print(json.dumps(agent, indent=2, default=str))
                    
                    return True
                else:
                    print(f"   No agents found in table '{table_name}'")
                    
            except Exception as e:
                print(f"   ❌ Error accessing table '{table_name}': {e}")
                continue
        
        print(f"❌ No agents found in any agents table")
        return False
        
    except Exception as e:
        print(f"❌ Error searching agents table: {e}")
        return False

def main():
    """Main function"""
    print("🔍 Agent Search and Table Discovery")
    print("=" * 60)
    
    # List available tables
    tables = list_dynamodb_tables()
    
    if not tables:
        print("❌ No tables available")
        return
    
    # Search for agents in workflows table
    search_agents_in_workflows_table()
    
    # Search for agents in dedicated agents table
    search_agents_in_agents_table()
    
    print(f"\n✅ Search completed")

if __name__ == '__main__':
    main()
