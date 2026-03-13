#!/usr/bin/env python3

"""
Script to search for the "test-2" agent in the database.
This will search both the agents table and workflows table.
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

def search_agents_table():
    """Search for agents in the dedicated agents table"""
    
    print("🔍 Searching for 'test-2' agent in agents table")
    print("=" * 50)
    
    try:
        dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        agents_table = dynamodb.Table('agents')
        
        # Scan the table to find the agent
        response = agents_table.scan(
            FilterExpression='#name = :name',
            ExpressionAttributeNames={
                '#name': 'name'
            },
            ExpressionAttributeValues={
                ':name': 'test-2'
            }
        )
        
        agents = response.get('Items', [])
        
        if not agents:
            print(f"❌ No agent found with name 'test-2' in agents table")
            return False
        
        print(f"✅ Found {len(agents)} agent(s) with name 'test-2':")
        print()
        
        for i, agent in enumerate(agents, 1):
            print(f"🤖 Agent #{i}:")
            print("-" * 40)
            
            # Display basic information
            print(f"📋 Basic Information:")
            print(f"   ID: {agent.get('id', 'N/A')}")
            print(f"   Name: {agent.get('name', 'N/A')}")
            print(f"   Description: {agent.get('description', 'N/A')}")
            print(f"   User ID: {agent.get('user_id', 'N/A')}")
            print(f"   Created At: {agent.get('created_at', 'N/A')}")
            print(f"   Updated At: {agent.get('updated_at', 'N/A')}")
            
            # Display model information
            print(f"\n🤖 Model Configuration:")
            print(f"   Model Provider: {agent.get('modelProvider', 'N/A')}")
            print(f"   Model ID: {agent.get('modelId', 'N/A')}")
            system_prompt = agent.get('systemPrompt', 'N/A')
            print(f"   System Prompt: {system_prompt[:100]}{'...' if len(system_prompt) > 100 else ''}")
            
            # Display tools information
            print(f"\n🛠️ Tools Configuration:")
            selected_tools = agent.get('selectedTools', [])
            print(f"   Selected Tools Count: {len(selected_tools)}")
            if selected_tools:
                print(f"   Selected Tools: {', '.join(selected_tools)}")
            
            tool_configs = agent.get('toolConfigurations', {})
            print(f"   Tool Configurations Count: {len(tool_configs)}")
            if tool_configs:
                print(f"   Tool Configurations: {list(tool_configs.keys())}")
            
            custom_tools = agent.get('customTools', [])
            print(f"   Custom Tools Count: {len(custom_tools)}")
            
            # Display MCP configuration
            print(f"\n🔌 MCP Configuration:")
            mcp_config = agent.get('mcp', {})
            print(f"   MCP Enabled: {mcp_config.get('enabled', False)}")
            mcp_clients = mcp_config.get('clients', [])
            print(f"   MCP Clients Count: {len(mcp_clients)}")
            if mcp_clients:
                for j, client in enumerate(mcp_clients, 1):
                    print(f"     Client #{j}: {client.get('name', 'N/A')} ({client.get('command', 'N/A')})")
            
            # Display memory configuration
            print(f"\n🧠 Memory Configuration:")
            memory_config = agent.get('memory', {})
            print(f"   Memory Enabled: {memory_config.get('enabled', False)}")
            
            # Display configuration details
            print(f"\n⚙️ Configuration Details:")
            config = agent.get('configuration', {})
            if config:
                print(f"   Configuration Keys: {list(config.keys())}")
            else:
                print(f"   Configuration: None")
            
            # Display public configuration
            print(f"\n🌐 Public Configuration:")
            public_config = agent.get('public_configuration', {})
            if public_config:
                print(f"   Public Configuration Keys: {list(public_config.keys())}")
            else:
                print(f"   Public Configuration: None")
            
            # Display placeholder configuration
            print(f"\n📝 Placeholder Configuration:")
            placeholder_config = agent.get('placeholder_config', {})
            if placeholder_config:
                print(f"   Placeholder Config Keys: {list(placeholder_config.keys())}")
            else:
                print(f"   Placeholder Configuration: None")
            
            # Display source information
            print(f"\n📂 Source Information:")
            print(f"   Source: {agent.get('source', 'N/A')}")
            
            # Display is_placeholder flag
            print(f"\n🏷️ Metadata:")
            print(f"   Is Placeholder: {agent.get('is_placeholder', False)}")
            
            # Display full JSON
            print(f"\n📄 Full Agent Data (JSON):")
            print(json.dumps(agent, indent=2, default=str))
            
            if i < len(agents):
                print("\n" + "="*60 + "\n")
        
        return True
        
    except Exception as e:
        print(f"❌ Error searching agents table: {e}")
        import traceback
        traceback.print_exc()
        return False

def search_workflows_table():
    """Search for agents in the workflows table"""
    
    print("\n🔍 Searching for 'test-2' agent in workflows table")
    print("=" * 50)
    
    try:
        dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        workflows_table = dynamodb.Table('dev-agentic-workflows')
        
        # Scan the workflows table
        response = workflows_table.scan()
        workflows = response.get('Items', [])
        
        print(f"📊 Found {len(workflows)} workflow(s)")
        
        # Search for agents in workflow configurations
        found_agents = []
        
        for workflow in workflows:
            workflow_name = workflow.get('name', 'Unknown')
            workflow_id = workflow.get('workflow_id', 'Unknown')
            user_id = workflow.get('user_id', 'Unknown')
            
            # Check agents in workflow configuration
            config = workflow.get('configuration', {})
            agents = config.get('agents', [])
            
            if agents:
                for i, agent in enumerate(agents):
                    agent_name = agent.get('name', 'Unnamed Agent')
                    
                    # Check if this is the agent we're looking for
                    if agent_name == "test-2":
                        found_agents.append({
                            'workflow_name': workflow_name,
                            'workflow_id': workflow_id,
                            'user_id': user_id,
                            'agent_index': i,
                            'agent_data': agent
                        })
        
        # Display found agents
        if found_agents:
            print(f"\n🎯 Found {len(found_agents)} instance(s) of 'test-2' agent in workflows:")
            for i, found_agent in enumerate(found_agents, 1):
                print(f"\n🤖 Instance #{i}:")
                print(f"   Workflow: {found_agent['workflow_name']}")
                print(f"   Workflow ID: {found_agent['workflow_id']}")
                print(f"   User ID: {found_agent['user_id']}")
                print(f"   Agent Index: {found_agent['agent_index']}")
                
                # Display agent details
                agent_data = found_agent['agent_data']
                print(f"\n📋 Agent Details:")
                print(f"   Name: {agent_data.get('name', 'N/A')}")
                print(f"   Description: {agent_data.get('description', 'N/A')}")
                print(f"   Model Provider: {agent_data.get('modelProvider', 'N/A')}")
                print(f"   Model ID: {agent_data.get('modelId', 'N/A')}")
                system_prompt = agent_data.get('systemPrompt', 'N/A')
                print(f"   System Prompt: {system_prompt[:100]}{'...' if len(system_prompt) > 100 else ''}")
                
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

def main():
    """Main function"""
    print("🔍 Search for 'test-2' Agent")
    print("=" * 60)
    
    # Search in agents table
    found_in_agents = search_agents_table()
    
    # Search in workflows table
    found_in_workflows = search_workflows_table()
    
    if found_in_agents or found_in_workflows:
        print(f"\n✅ Search completed successfully")
    else:
        print(f"\n❌ Agent 'test-2' not found in any table")

if __name__ == '__main__':
    main()
