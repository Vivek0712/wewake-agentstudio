#!/usr/bin/env python3
"""
Script to fetch and display all user data from DynamoDB tables
"""
import sys
import os
import json
from decimal import Decimal

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend', 'src'))

from services.dynamodb_service import DynamoDBService

def decimal_default(obj):
    """JSON serializer for Decimal objects"""
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")

def fetch_all_data():
    """Fetch all data from DynamoDB tables"""
    
    print("=" * 80)
    print("FETCHING ALL USER DATA FROM DYNAMODB")
    print("=" * 80)
    print()
    
    # Initialize DynamoDB service
    db_service = DynamoDBService()
    
    # 1. Fetch all workflows
    print("📊 WORKFLOWS TABLE")
    print("-" * 80)
    try:
        workflows_response = db_service.table.scan()
        workflows = workflows_response.get('Items', [])
        
        # Handle pagination
        while 'LastEvaluatedKey' in workflows_response:
            workflows_response = db_service.table.scan(
                ExclusiveStartKey=workflows_response['LastEvaluatedKey']
            )
            workflows.extend(workflows_response.get('Items', []))
        
        print(f"Total workflows found: {len(workflows)}")
        print()
        
        # Group by user
        workflows_by_user = {}
        for workflow in workflows:
            user_id = workflow.get('user_id', 'unknown')
            if user_id not in workflows_by_user:
                workflows_by_user[user_id] = []
            workflows_by_user[user_id].append(workflow)
        
        for user_id, user_workflows in workflows_by_user.items():
            print(f"\n  User: {user_id}")
            print(f"  Total workflows: {len(user_workflows)}")
            for wf in user_workflows:
                print(f"    - {wf.get('name', 'Untitled')} (ID: {wf.get('workflow_id', 'N/A')})")
                print(f"      Status: {wf.get('status', 'N/A')}, Type: {wf.get('type', 'N/A')}")
                print(f"      Created: {wf.get('created_at', 'N/A')}")
        print()
        
    except Exception as e:
        print(f"❌ Error fetching workflows: {e}")
        print()
    
    # 2. Fetch all user stats
    print("\n📈 USER STATS TABLE")
    print("-" * 80)
    try:
        stats_response = db_service.stats_table.scan()
        stats = stats_response.get('Items', [])
        
        # Handle pagination
        while 'LastEvaluatedKey' in stats_response:
            stats_response = db_service.stats_table.scan(
                ExclusiveStartKey=stats_response['LastEvaluatedKey']
            )
            stats.extend(stats_response.get('Items', []))
        
        print(f"Total stats records found: {len(stats)}")
        print()
        
        # Group by user
        stats_by_user = {}
        for stat in stats:
            user_id = stat.get('user_id', 'unknown')
            if user_id not in stats_by_user:
                stats_by_user[user_id] = []
            stats_by_user[user_id].append(stat)
        
        for user_id, user_stats in stats_by_user.items():
            print(f"\n  User: {user_id}")
            for stat in user_stats:
                print(f"    {stat.get('stat_type', 'N/A')}: {stat.get('count', 0)}")
        print()
        
    except Exception as e:
        print(f"❌ Error fetching stats: {e}")
        print()
    
    # 3. Fetch all agents
    print("\n🤖 AGENTS TABLE")
    print("-" * 80)
    try:
        agents_response = db_service.agents_table.scan()
        agents = agents_response.get('Items', [])
        
        # Handle pagination
        while 'LastEvaluatedKey' in agents_response:
            agents_response = db_service.agents_table.scan(
                ExclusiveStartKey=agents_response['LastEvaluatedKey']
            )
            agents.extend(agents_response.get('Items', []))
        
        print(f"Total agents found: {len(agents)}")
        print()
        
        # Group by user
        agents_by_user = {}
        for agent in agents:
            user_id = agent.get('user_id', 'unknown')
            if user_id not in agents_by_user:
                agents_by_user[user_id] = []
            agents_by_user[user_id].append(agent)
        
        for user_id, user_agents in agents_by_user.items():
            print(f"\n  User: {user_id}")
            print(f"  Total agents: {len(user_agents)}")
            for agent in user_agents:
                print(f"    - {agent.get('name', 'Untitled')} (ID: {agent.get('id', 'N/A')})")
                print(f"      Status: {agent.get('status', 'N/A')}")
        print()
        
    except Exception as e:
        print(f"❌ Error fetching agents: {e}")
        print()
    
    # 4. Fetch all tools
    print("\n🛠️  TOOLS TABLE")
    print("-" * 80)
    try:
        tools_response = db_service.tools_table.scan()
        tools = tools_response.get('Items', [])
        
        # Handle pagination
        while 'LastEvaluatedKey' in tools_response:
            tools_response = db_service.tools_table.scan(
                ExclusiveStartKey=tools_response['LastEvaluatedKey']
            )
            tools.extend(tools_response.get('Items', []))
        
        print(f"Total tools found: {len(tools)}")
        print()
        
        # Group by user
        tools_by_user = {}
        for tool in tools:
            user_id = tool.get('user_id', 'unknown')
            if user_id not in tools_by_user:
                tools_by_user[user_id] = []
            tools_by_user[user_id].append(tool)
        
        for user_id, user_tools in tools_by_user.items():
            print(f"\n  User: {user_id}")
            print(f"  Total tools: {len(user_tools)}")
            for tool in user_tools:
                print(f"    - {tool.get('name', 'Untitled')} (ID: {tool.get('id', 'N/A')})")
                print(f"      Status: {tool.get('status', 'N/A')}")
        print()
        
    except Exception as e:
        print(f"❌ Error fetching tools: {e}")
        print()
    
    # 5. Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    
    all_user_ids = set()
    all_user_ids.update(workflows_by_user.keys() if 'workflows_by_user' in locals() else [])
    all_user_ids.update(agents_by_user.keys() if 'agents_by_user' in locals() else [])
    all_user_ids.update(tools_by_user.keys() if 'tools_by_user' in locals() else [])
    
    print(f"Total unique users: {len(all_user_ids)}")
    print(f"Total workflows: {len(workflows) if 'workflows' in locals() else 0}")
    print(f"Total agents: {len(agents) if 'agents' in locals() else 0}")
    print(f"Total tools: {len(tools) if 'tools' in locals() else 0}")
    print()
    
    # Export to JSON file
    print("\n📝 Exporting detailed data to JSON...")
    export_data = {
        'workflows': [json.loads(json.dumps(w, default=decimal_default)) for w in workflows] if 'workflows' in locals() else [],
        'stats': [json.loads(json.dumps(s, default=decimal_default)) for s in stats] if 'stats' in locals() else [],
        'agents': [json.loads(json.dumps(a, default=decimal_default)) for a in agents] if 'agents' in locals() else [],
        'tools': [json.loads(json.dumps(t, default=decimal_default)) for t in tools] if 'tools' in locals() else []
    }
    
    output_file = 'all_user_data_export.json'
    with open(output_file, 'w') as f:
        json.dump(export_data, f, indent=2, default=decimal_default)
    
    print(f"✅ Data exported to: {output_file}")
    print()

if __name__ == "__main__":
    try:
        fetch_all_data()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


