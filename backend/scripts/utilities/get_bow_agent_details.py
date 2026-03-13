#!/usr/bin/env python3

"""
Script to fetch and display details of the "bow" agent from the database.
This agent is found in the gffgfg workflow.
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

def get_bow_agent_details():
    """Fetch and display details of the 'bow' agent"""
    
    print("🔍 Fetching details for 'bow' agent")
    print("=" * 60)
    
    try:
        dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        workflows_table = dynamodb.Table('dev-agentic-workflows')
        
        # Scan the workflows table to find the workflow containing the 'bow' agent
        response = workflows_table.scan()
        workflows = response.get('Items', [])
        
        found_agent = None
        workflow_info = None
        
        for workflow in workflows:
            workflow_name = workflow.get('name', 'Unknown')
            workflow_id = workflow.get('workflow_id', 'Unknown')
            user_id = workflow.get('user_id', 'Unknown')
            workflow_type = workflow.get('type', 'Unknown')
            
            # Check agents in workflow configuration
            config = workflow.get('configuration', {})
            agents = config.get('agents', [])
            
            for i, agent in enumerate(agents):
                agent_name = agent.get('name', 'Unnamed Agent')
                
                if agent_name == "bow":
                    found_agent = agent
                    workflow_info = {
                        'workflow_name': workflow_name,
                        'workflow_id': workflow_id,
                        'user_id': user_id,
                        'workflow_type': workflow_type,
                        'agent_index': i
                    }
                    break
            
            if found_agent:
                break
        
        if not found_agent:
            print("❌ Agent 'bow' not found in any workflow")
            return False
        
        print(f"✅ Found 'bow' agent in workflow: {workflow_info['workflow_name']}")
        print(f"   Workflow ID: {workflow_info['workflow_id']}")
        print(f"   User ID: {workflow_info['user_id']}")
        print(f"   Workflow Type: {workflow_info['workflow_type']}")
        print(f"   Agent Index: {workflow_info['agent_index']}")
        print()
        
        # Display agent details
        print("🤖 Agent Details:")
        print("-" * 40)
        
        # Basic information
        print(f"📋 Basic Information:")
        print(f"   Name: {found_agent.get('name', 'N/A')}")
        print(f"   Description: {found_agent.get('description', 'N/A')}")
        
        # Model information
        print(f"\n🤖 Model Configuration:")
        print(f"   Model Provider: {found_agent.get('modelProvider', 'N/A')}")
        print(f"   Model ID: {found_agent.get('modelId', 'N/A')}")
        system_prompt = found_agent.get('systemPrompt', 'N/A')
        print(f"   System Prompt: {system_prompt}")
        
        # Tools information
        print(f"\n🛠️ Tools Configuration:")
        selected_tools = found_agent.get('selectedTools', [])
        print(f"   Selected Tools Count: {len(selected_tools)}")
        if selected_tools:
            print(f"   Selected Tools: {', '.join(selected_tools)}")
        else:
            print(f"   Selected Tools: None")
        
        tool_configs = found_agent.get('toolConfigurations', {})
        print(f"   Tool Configurations Count: {len(tool_configs)}")
        if tool_configs:
            print(f"   Tool Configurations: {list(tool_configs.keys())}")
        
        custom_tools = found_agent.get('customTools', [])
        print(f"   Custom Tools Count: {len(custom_tools)}")
        if custom_tools:
            print(f"   Custom Tools: {custom_tools}")
        
        # MCP configuration
        print(f"\n🔌 MCP Configuration:")
        mcp_config = found_agent.get('mcp', {})
        print(f"   MCP Enabled: {mcp_config.get('enabled', False)}")
        mcp_clients = mcp_config.get('clients', [])
        print(f"   MCP Clients Count: {len(mcp_clients)}")
        if mcp_clients:
            for j, client in enumerate(mcp_clients, 1):
                print(f"     Client #{j}: {client.get('name', 'N/A')} ({client.get('command', 'N/A')})")
        
        # Memory configuration
        print(f"\n🧠 Memory Configuration:")
        memory_config = found_agent.get('memory', {})
        print(f"   Memory Enabled: {memory_config.get('enabled', False)}")
        
        # Configuration details
        print(f"\n⚙️ Configuration Details:")
        config = found_agent.get('configuration', {})
        if config:
            print(f"   Configuration Keys: {list(config.keys())}")
        else:
            print(f"   Configuration: None")
        
        # Public configuration
        print(f"\n🌐 Public Configuration:")
        public_config = found_agent.get('public_configuration', {})
        if public_config:
            print(f"   Public Configuration Keys: {list(public_config.keys())}")
        else:
            print(f"   Public Configuration: None")
        
        # Placeholder configuration
        print(f"\n📝 Placeholder Configuration:")
        placeholder_config = found_agent.get('placeholder_config', {})
        if placeholder_config:
            print(f"   Placeholder Config Keys: {list(placeholder_config.keys())}")
        else:
            print(f"   Placeholder Configuration: None")
        
        # Source information
        print(f"\n📂 Source Information:")
        print(f"   Source: {found_agent.get('source', 'N/A')}")
        
        # Is placeholder flag
        print(f"\n🏷️ Metadata:")
        print(f"   Is Placeholder: {found_agent.get('is_placeholder', False)}")
        
        # Display full JSON
        print(f"\n📄 Full Agent Data (JSON):")
        print(json.dumps(found_agent, indent=2, default=str))
        
        return True
        
    except Exception as e:
        print(f"❌ Error fetching agent details: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main function"""
    print("🔍 Bow Agent Details Viewer")
    print("=" * 60)
    
    success = get_bow_agent_details()
    
    if success:
        print(f"\n✅ Successfully retrieved details for 'bow' agent")
    else:
        print(f"\n❌ Failed to retrieve details for 'bow' agent")
        sys.exit(1)

if __name__ == '__main__':
    main()
