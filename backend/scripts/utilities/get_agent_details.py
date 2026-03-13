#!/usr/bin/env python3

"""
Script to fetch and display agent details from the database.
This script will search for an agent with the name "test-2" and display its full details.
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

def get_agent_details(agent_name="test-2"):
    """Fetch and display agent details from the database"""
    
    print(f"🔍 Fetching agent details for: '{agent_name}'")
    print("=" * 60)
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Get all agents for all users (since we don't know the user_id)
        # We'll need to scan the agents table
        dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        agents_table = dynamodb.Table('dev-agentic-agents')
        
        # Scan the table to find the agent
        response = agents_table.scan(
            FilterExpression='#name = :name',
            ExpressionAttributeNames={
                '#name': 'name'
            },
            ExpressionAttributeValues={
                ':name': agent_name
            }
        )
        
        agents = response.get('Items', [])
        
        if not agents:
            print(f"❌ No agent found with name '{agent_name}'")
            return False
        
        print(f"✅ Found {len(agents)} agent(s) with name '{agent_name}':")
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
            print(f"   System Prompt: {agent.get('systemPrompt', 'N/A')[:100]}{'...' if len(agent.get('systemPrompt', '')) > 100 else ''}")
            
            # Display tools information
            print(f"\n🛠️ Tools Configuration:")
            selected_tools = agent.get('selectedTools', [])
            print(f"   Selected Tools Count: {len(selected_tools)}")
            if selected_tools:
                print(f"   Selected Tools: {', '.join(selected_tools)}")
            
            tool_configs = agent.get('toolConfigurations', {})
            print(f"   Tool Configurations Count: {len(tool_configs)}")
            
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
            
            # Display full JSON if requested
            print(f"\n📄 Full Agent Data (JSON):")
            print(json.dumps(agent, indent=2, default=str))
            
            if i < len(agents):
                print("\n" + "="*60 + "\n")
        
        return True
        
    except Exception as e:
        print(f"❌ Error fetching agent details: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main function"""
    print("🔍 Agent Details Viewer")
    print("=" * 60)
    
    # You can change the agent name here if needed
    agent_name = "test-2"
    
    success = get_agent_details(agent_name)
    
    if success:
        print(f"\n✅ Successfully retrieved details for agent '{agent_name}'")
    else:
        print(f"\n❌ Failed to retrieve details for agent '{agent_name}'")
        sys.exit(1)

if __name__ == '__main__':
    main()
