#!/usr/bin/env python3
"""
Fix Slack environment variable sanitization specifically
"""

import sys
import os
import json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import boto3
from botocore.exceptions import ClientError

def fix_slack_sanitization():
    """Fix Slack environment variable sanitization in existing configurations"""
    print("=" * 60)
    
    try:
        dynamodb = boto3.resource('dynamodb')
        
        # Fix library items
        print("📚 Fixing Library Items...")
        library_table = dynamodb.Table('user_library')
        
        # Scan for rest-vars items
        response = library_table.scan(
            FilterExpression='#name = :name',
            ExpressionAttributeNames={'#name': 'name'},
            ExpressionAttributeValues={':name': 'rest-vars'}
        )
        
        for item in response.get('Items', []):
            print(f"🔄 Fixing library item: {item.get('item_id')}")
            
            # Get the public configuration
            public_config = item.get('public_configuration', {})
            
            # Fix the Slack environment variables in the public configuration
            if 'agents' in public_config:
                for agent in public_config['agents']:
                    if 'configuration' in agent:
                        config = agent['configuration']
                        if 'toolConfigurations' in config:
                            tool_configs = config['toolConfigurations']
                            if 'slack' in tool_configs:
                                slack_config = tool_configs['slack']
                                if 'envVars' in slack_config and 'envVarsPlaceholders' in slack_config:
                                    env_vars = slack_config['envVars']
                                    env_vars_placeholders = slack_config['envVarsPlaceholders']
                                    
                                    # Replace values that should be placeholders
                                    for var_name, should_placeholder in env_vars_placeholders.items():
                                        if should_placeholder and var_name in env_vars:
                                            env_vars[var_name] = "$placeholder"
                                            print(f"  ✅ Fixed {var_name} -> $placeholder")
            
            # Update the item
            library_table.update_item(
                Key={'user_id': item['user_id'], 'item_id': item['item_id']},
                UpdateExpression='SET public_configuration = :config',
                ExpressionAttributeValues={':config': public_config}
            )
            print(f"✅ Updated library item")
        
        # Fix marketplace items
        print("\n🏪 Fixing Marketplace Items...")
        marketplace_table = dynamodb.Table('marketplace_tools')
        
        # Scan for rest-vars items
        response = marketplace_table.scan(
            FilterExpression='#name = :name',
            ExpressionAttributeNames={'#name': 'name'},
            ExpressionAttributeValues={':name': 'rest-vars'}
        )
        
        for item in response.get('Items', []):
            print(f"🔄 Fixing marketplace item: {item.get('tool_id')}")
            
            # Get the configuration
            config = item.get('configuration', {})
            
            # Fix the Slack environment variables in the configuration
            if 'agents' in config:
                for agent in config['agents']:
                    if 'configuration' in agent:
                        agent_config = agent['configuration']
                        if 'toolConfigurations' in agent_config:
                            tool_configs = agent_config['toolConfigurations']
                            if 'slack' in tool_configs:
                                slack_config = tool_configs['slack']
                                if 'envVars' in slack_config and 'envVarsPlaceholders' in slack_config:
                                    env_vars = slack_config['envVars']
                                    env_vars_placeholders = slack_config['envVarsPlaceholders']
                                    
                                    # Replace values that should be placeholders
                                    for var_name, should_placeholder in env_vars_placeholders.items():
                                        if should_placeholder and var_name in env_vars:
                                            env_vars[var_name] = "$placeholder"
                                            print(f"  ✅ Fixed {var_name} -> $placeholder")
            
            # Update the item
            marketplace_table.update_item(
                Key={'tool_id': item['tool_id']},
                UpdateExpression='SET configuration = :config',
                ExpressionAttributeValues={':config': config}
            )
            print(f"✅ Updated marketplace item")
        
        print("\n🎯 Slack sanitization fix completed!")
        return True
        
    except Exception as e:
        print(f"❌ Error fixing Slack sanitization: {e}")
        return False

if __name__ == "__main__":
    success = fix_slack_sanitization()
    sys.exit(0 if success else 1)
