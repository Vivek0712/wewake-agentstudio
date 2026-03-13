import boto3
import json
import uuid
from typing import List, Dict, Optional, Any
from datetime import datetime
from decimal import Decimal
from botocore.exceptions import ClientError
from copy import deepcopy

class MarketplaceService:
    def __init__(self):
        self.dynamodb = boto3.resource('dynamodb')
        self.table_name = 'marketplace_tools'
        self.table = self.dynamodb.Table(self.table_name)
        # Ensure table exists; do not seed samples by default
        self._ensure_table_exists()
    
    def _convert_floats_to_decimals(self, obj):
        """
        Recursively convert float values to Decimal for DynamoDB compatibility
        """
        if isinstance(obj, dict):
            return {key: self._convert_floats_to_decimals(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_floats_to_decimals(item) for item in obj]
        elif isinstance(obj, float):
            return Decimal(str(obj))
        else:
            return obj
    
    def _fallback_convert_floats_to_decimals(self, obj):
        """
        Fallback method for float to Decimal conversion (backward compatibility)
        """
        if isinstance(obj, dict):
            return {key: self._fallback_convert_floats_to_decimals(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._fallback_convert_floats_to_decimals(item) for item in obj]
        elif isinstance(obj, float):
            return Decimal(str(obj))
        else:
            return obj

    def _sanitize_config_for_public(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Create a public version of the configuration with sensitive data replaced with placeholders"""
        if not config:
            return {}
        
        public_config = deepcopy(config)
        
        # Apply unified placeholder replacement system
        self._apply_placeholder_replacements(public_config)
        
        return public_config
    
    def _apply_placeholder_replacements(self, config: Dict[str, Any]) -> None:
        """Apply placeholder replacements based on placeholderConfig metadata"""
        if not isinstance(config, dict):
            return
        
        # Handle toolConfigurations with placeholderConfig
        tool_configs = config.get('toolConfigurations', {})
        if isinstance(tool_configs, dict):
            for tool_id, tool_config in tool_configs.items():
                if not isinstance(tool_config, dict):
                    continue
                
                # Check for placeholderConfig structure
                placeholder_config = tool_config.get('placeholderConfig', {})
                if isinstance(placeholder_config, dict):
                    # Handle envVarsPlaceholders within placeholderConfig
                    env_vars_placeholders = placeholder_config.get('envVarsPlaceholders', {})
                    env_vars = tool_config.get('envVars', {})
                    
                    if isinstance(env_vars_placeholders, dict) and isinstance(env_vars, dict):
                        for var_name, should_placeholder in env_vars_placeholders.items():
                            if should_placeholder and var_name in env_vars:
                                env_vars[var_name] = "$placeholder"
                    
                    # Handle other tool-specific placeholders
                    for field_name, should_placeholder in placeholder_config.items():
                        if field_name != 'envVarsPlaceholders' and should_placeholder and field_name in tool_config:
                            tool_config[field_name] = "$placeholder"
                
                # Handle legacy envVarsPlaceholders structure (directly in tool config)
                env_vars_placeholders = tool_config.get('envVarsPlaceholders', {})
                env_vars = tool_config.get('envVars', {})
                
                if isinstance(env_vars_placeholders, dict) and isinstance(env_vars, dict):
                    for var_name, should_placeholder in env_vars_placeholders.items():
                        if should_placeholder and var_name in env_vars:
                            env_vars[var_name] = "$placeholder"
        
        # Handle MCP configurations with placeholderConfig
        mcp_config = config.get('mcp', {})
        if isinstance(mcp_config, dict):
            placeholder_config = mcp_config.get('placeholderConfig', {})
            clients = mcp_config.get('clients', [])
            
            if isinstance(placeholder_config, dict) and isinstance(clients, list):
                for client in clients:
                    if not isinstance(client, dict):
                        continue
                    
                    client_id = client.get('id')
                    if not client_id or client_id not in placeholder_config:
                        continue
                    
                    client_placeholders = placeholder_config[client_id]
                    if isinstance(client_placeholders, dict):
                        for field_name, should_placeholder in client_placeholders.items():
                            if should_placeholder and field_name in client:
                                client[field_name] = "$placeholder"
        
        # Handle customTools with placeholderConfig
        custom_tools = config.get('customTools', [])
        if isinstance(custom_tools, list):
            for tool in custom_tools:
                if not isinstance(tool, dict):
                    continue
                
                placeholder_config = tool.get('placeholderConfig', {})
                if isinstance(placeholder_config, dict):
                    for field_name, should_placeholder in placeholder_config.items():
                        if should_placeholder and field_name in tool:
                            tool[field_name] = "$placeholder"
        
        # Handle memory configuration with placeholderConfig
        memory_config = config.get('memory', {})
        if isinstance(memory_config, dict):
            placeholder_config = memory_config.get('placeholderConfig', {})
            if isinstance(placeholder_config, dict):
                # Handle top-level memory fields (e.g., memoryId, region for AgentCore)
                for field_name, should_placeholder in placeholder_config.items():
                    if should_placeholder and field_name in memory_config:
                        memory_config[field_name] = "$placeholder"
                
                # Handle Mem0 environment variables with nested placeholder config
                mem0_placeholder_config = placeholder_config.get('mem0', {})
                if isinstance(mem0_placeholder_config, dict) and mem0_placeholder_config:
                    mem0_env_vars = memory_config.get('mem0EnvVars', {})
                    if isinstance(mem0_env_vars, dict):
                        for env_var_name, should_placeholder in mem0_placeholder_config.items():
                            if should_placeholder and env_var_name in mem0_env_vars:
                                mem0_env_vars[env_var_name] = "$placeholder"
        
        # Handle environment variables with placeholderConfig
        env_vars = config.get('environmentVariables', {})
        env_vars_placeholders = config.get('environmentVariablesPlaceholders', {})
        if isinstance(env_vars, dict) and isinstance(env_vars_placeholders, dict):
            for var_name, should_placeholder in env_vars_placeholders.items():
                if should_placeholder and var_name in env_vars:
                    if isinstance(env_vars[var_name], dict):
                        env_vars[var_name]['value'] = "$placeholder"
                    else:
                        env_vars[var_name] = "$placeholder"
        
        # Handle sessionManager configuration with placeholderConfig
        session_manager = config.get('sessionManager', {})
        if isinstance(session_manager, dict):
            placeholder_config = session_manager.get('placeholderConfig', {})
            if isinstance(placeholder_config, dict):
                for field_name, should_placeholder in placeholder_config.items():
                    if should_placeholder and field_name in session_manager:
                        session_manager[field_name] = "$placeholder"
        
        # Handle stateManager configuration with placeholderConfig
        state_manager = config.get('stateManager', {})
        if isinstance(state_manager, dict):
            placeholder_config = state_manager.get('placeholderConfig', {})
            if isinstance(placeholder_config, dict):
                for field_name, should_placeholder in placeholder_config.items():
                    if should_placeholder and field_name in state_manager:
                        state_manager[field_name] = "$placeholder"
        
        # Validate that no sensitive data has leaked through
        self._validate_sanitization(config)
    
    def _validate_sanitization(self, config: Dict[str, Any]) -> None:
        """Validate that no sensitive data has leaked through the sanitization process"""
        import re
        from decimal import Decimal
        
        # Patterns for sensitive data
        sensitive_patterns = [
            r'xoxb-[a-zA-Z0-9-]+',  # Slack bot tokens
            r'xoxp-[a-zA-Z0-9-]+',  # Slack user tokens
            r'sk-[a-zA-Z0-9]+',     # OpenAI API keys
            r'AKIA[a-zA-Z0-9]{16}', # AWS access keys
            r'[a-zA-Z0-9]{40}',     # Generic 40-char tokens
            r'ghp_[a-zA-Z0-9]{36}', # GitHub personal access tokens
            r'pk_[a-zA-Z0-9]{24}',  # Paddle API keys
            r'sk_[a-zA-Z0-9]{24}',  # Paddle secret keys
        ]
        
        # Convert Decimal objects to float for JSON serialization
        def convert_decimals(obj):
            if isinstance(obj, Decimal):
                return float(obj)
            elif isinstance(obj, dict):
                return {k: convert_decimals(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_decimals(item) for item in obj]
            else:
                return obj
        
        config_converted = convert_decimals(config)
        config_str = json.dumps(config_converted)
        
        for pattern in sensitive_patterns:
            if re.search(pattern, config_str):
                raise ValueError(f"Sensitive data detected in sanitized configuration: {pattern}")
    
    def _ensure_table_exists(self):
        """Create the marketplace tools table if missing"""
        try:
            self.table.load()
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                self._create_table()
            else:
                raise

    def _create_table(self):
        """Create the marketplace tools table"""
        try:
            self.dynamodb.create_table(
                TableName=self.table_name,
                KeySchema=[
                    {
                        'AttributeName': 'tool_id',
                        'KeyType': 'HASH'
                    }
                ],
                AttributeDefinitions=[
                    {
                        'AttributeName': 'tool_id',
                        'AttributeType': 'S'
                    }
                ],
                BillingMode='PAY_PER_REQUEST'
            )
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceInUseException':
                pass  # Table already exists
            else:
                raise
    
    # Minimal implementations for routes expecting generic marketplace items
    def list_marketplace_items(self, filters: Dict) -> Dict:
        """List marketplace items with optional filtering."""
        try:
            # Scan all items
            resp = self.table.scan()
            items = resp.get('Items', [])
            
            # Apply filters
            item_type = filters.get('type')
            if item_type:
                items = [item for item in items if item.get('type') == item_type]
            
            # Filter by status if specified
            status = filters.get('status')
            if status:
                items = [item for item in items if item.get('status') == status]
            
            # Filter by visibility if specified  
            visibility = filters.get('visibility')
            if visibility == 'public':
                items = [item for item in items if item.get('status') in ['public', 'published']]
            
            return {'success': True, 'items': items, 'count': len(items)}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_marketplace_item(self, item_id: str) -> Dict:
        try:
            # treat item_id as tool_id for now
            resp = self.table.get_item(Key={'tool_id': item_id})
            item = resp.get('Item')
            if not item:
                return {'success': False, 'error': 'Not found'}
            return {'success': True, 'item': item}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def extract_agents_from_workflow(self, item_id: str) -> Dict[str, Any]:
        """Extract individual agents from a workflow in the marketplace"""
        try:
            # Get the marketplace item
            result = self.get_marketplace_item(item_id)
            if not result['success']:
                return result
            
            marketplace_item = result['item']
            
            # Check if it's actually a workflow
            if marketplace_item.get('type') != 'workflow':
                return {'success': False, 'error': 'Item is not a workflow'}
            
            # Extract agents from the workflow configuration
            configuration = marketplace_item.get('configuration', {})
            agents = configuration.get('agents', [])
            
            if not agents:
                return {'success': False, 'error': 'No agents found in this workflow'}
            
            extracted_agents = []
            
            for i, agent in enumerate(agents):
                agent_name = agent.get('name', f'Agent {i+1}')
                agent_description = agent.get('description', f'Extracted from {marketplace_item.get("name", "workflow")}')
                
                # Create agent marketplace item (only public configuration)
                agent_item = {
                    'tool_id': f"agent_{item_id}_{i}_{uuid.uuid4().hex[:8]}",
                    'name': agent_name,
                    'description': agent_description,
                    'type': 'agent',
                    'category': marketplace_item.get('category', 'Uncategorized'),
                    'tags': marketplace_item.get('tags', []) + ['extracted'],
                    'author': marketplace_item.get('author'),
                    'user_id': marketplace_item.get('user_id'),
                    'configuration': agent.get('public_configuration', agent),
                    'placeholder_config': agent.get('placeholder_config', {}),
                    'source_workflow_id': item_id,
                    'source_workflow_name': marketplace_item.get('name'),
                    'extracted_at': datetime.utcnow().isoformat(),
                    'status': 'published',
                    'editable': False,
                    'rating': 0,
                    'downloads': 0,
                    'created_at': datetime.utcnow().isoformat(),
                    'updated_at': datetime.utcnow().isoformat()
                }
                
                # Store the agent in marketplace
                self.table.put_item(Item=agent_item)
                extracted_agents.append({
                    'tool_id': agent_item['tool_id'],
                    'name': agent_name,
                    'description': agent_description
                })
            
            return {
                'success': True, 
                'message': f'Successfully extracted {len(extracted_agents)} agents from workflow',
                'extracted_agents': extracted_agents,
                'source_workflow': {
                    'tool_id': item_id,
                    'name': marketplace_item.get('name')
                }
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def fork_marketplace_item(self, user_id: str, item_id: str, new_name: Optional[str]) -> Dict:
        try:
            resp = self.table.get_item(Key={'tool_id': item_id})
            item = resp.get('Item')
            if not item:
                return {'success': False, 'error': 'Not found'}
            forked = { **item, 'tool_id': f"fork_{item_id}_{user_id}", 'name': new_name or f"Copy of {item['name']}" }
            self.table.put_item(Item=forked)
            return {'success': True, 'message': 'Forked', 'item_id': forked['tool_id'], 'forked_item': forked}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def search_marketplace(self, query: str, filters: Dict) -> Dict:
        try:
            # Get all items first
            all_items_result = self.list_marketplace_items(filters)
            if not all_items_result['success']:
                return all_items_result
            
            items = all_items_result['items']
            
            # Apply search query
            if query:
                query_lower = query.lower()
                items = [item for item in items if 
                        query_lower in item.get('name', '').lower() or 
                        query_lower in item.get('description', '').lower() or
                        any(query_lower in tag.lower() for tag in item.get('tags', []))]
            
            return {'success': True, 'items': items, 'count': len(items), 'query': query}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_user_items(self, user_id: str, visibility: Optional[str]) -> Dict:
        # Not yet supported with tools table schema
        return {'success': True, 'items': [], 'count': 0}

    def update_marketplace_item(self, user_id: str, item_id: str, updates: Dict) -> Dict:
        return {'success': False, 'error': 'Not implemented'}

    def delete_marketplace_item(self, user_id: str, item_id: str) -> Dict:
        return {'success': False, 'error': 'Not implemented'}

    def like_item(self, user_id: str, item_id: str) -> Dict:
        return {'success': True, 'message': 'Liked (noop)'}
    
    def increment_downloads(self, item_id: str):
        """Increment download count for an item"""
        try:
            self.table.update_item(
                Key={'tool_id': item_id},  # Keep field name for backward compatibility
                UpdateExpression='SET downloads = downloads + :inc',
                ExpressionAttributeValues={':inc': 1}
            )
        except ClientError as e:
            print(f"Error incrementing downloads for {item_id}: {e}") 

    def publish_to_marketplace(self, user_id: str, item_data: Dict) -> Dict:
        """Publish an item (agents, workflows) to the marketplace."""
        try:
            item_type = item_data.get('type')
            if item_type not in ['agent', 'workflow']:
                return {'success': False, 'error': f'Unsupported type: {item_type}. Supported types: agent, workflow'}

            content = item_data.get('content', {})
            name = item_data.get('name', f'Untitled {item_type.title()}')
            description = item_data.get('description', '')
            category = item_data.get('category', 'Uncategorized')
            tags = item_data.get('tags', [])

            # Create item_id
            import re, uuid
            safe_id = re.sub(r"[^a-zA-Z0-9_]+", "_", name.strip().lower()).strip('_')
            if not safe_id:
                safe_id = str(uuid.uuid4())
            item_id = f"{safe_id}_{uuid.uuid4().hex[:8]}"

            # Handle agents and workflows only
            configuration = content.get('configuration', {})
            
            # Sanitize configuration for public marketplace
            sanitized_configuration = self._sanitize_config_for_public(configuration)
            
            # Extract placeholder metadata for future reference
            placeholder_config = {}
            try:
                if isinstance(configuration, dict):
                    if isinstance(configuration.get('tools'), dict) and 'placeholderConfig' in configuration.get('tools', {}):
                        placeholder_config.setdefault('tools', {})['placeholderConfig'] = configuration['tools']['placeholderConfig']
                    if isinstance(configuration.get('mcp'), dict) and 'placeholderConfig' in configuration.get('mcp', {}):
                        placeholder_config.setdefault('mcp', {})['placeholderConfig'] = configuration['mcp']['placeholderConfig']
                    if isinstance(configuration.get('memory'), dict) and 'placeholderConfig' in configuration.get('memory', {}):
                        placeholder_config.setdefault('memory', {})['placeholderConfig'] = configuration['memory']['placeholderConfig']
            except Exception:
                placeholder_config = {}

            item = {
                'tool_id': item_id,  # Keep field name for backward compatibility
                'name': name,
                'description': description,
                'category': category,
                'tags': tags,
                'author': item_data.get('author', ''),
                'user_id': user_id,
                'version': item_data.get('version', '1.0.0'),
                'type': item_type,  # Store the actual type (agent or workflow)
                'configuration': sanitized_configuration,  # Store sanitized configuration
                'placeholder_config': placeholder_config,
                'library_item_id': item_data.get('library_item_id'),  # Store reference to library item
                'status': 'published',  # Mark as published to marketplace
                'editable': False,  # Cannot be edited, only cloned
                'rating': 0,
                'downloads': 0,
                'created_at': item_data.get('created_at') or datetime.utcnow().isoformat(),
                'updated_at': datetime.utcnow().isoformat()
            }

            # Convert floats to decimals for DynamoDB compatibility
            try:
                item_with_decimals = self._convert_floats_to_decimals(item)
            except AttributeError:
                # Fallback if method doesn't exist (for backward compatibility)
                item_with_decimals = self._fallback_convert_floats_to_decimals(item)
            self.table.put_item(Item=item_with_decimals)
            return {'success': True, 'message': f'{item_type.title()} published to marketplace', 'item_id': item_id}
        except Exception as e:
            return {'success': False, 'error': str(e)}