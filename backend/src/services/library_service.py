import boto3
import json
import uuid
from typing import List, Dict, Optional, Any
from datetime import datetime
from botocore.exceptions import ClientError
from copy import deepcopy

class LibraryService:
    def __init__(self):
        self.dynamodb = boto3.resource('dynamodb')
        self.library_table_name = 'user_library'
        self.library_table = self.dynamodb.Table(self.library_table_name)
        # Ensure table exists
        self._ensure_table_exists()
    
    def _ensure_table_exists(self):
        """Create the library table if missing"""
        try:
            self.library_table.load()
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                self._create_table()
            else:
                raise

    def _create_table(self):
        """Create the library table"""
        try:
            self.dynamodb.create_table(
                TableName=self.library_table_name,
                KeySchema=[
                    {
                        'AttributeName': 'user_id',
                        'KeyType': 'HASH'
                    },
                    {
                        'AttributeName': 'item_id',
                        'KeyType': 'RANGE'
                    }
                ],
                AttributeDefinitions=[
                    {
                        'AttributeName': 'user_id',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'item_id',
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

    def publish_to_library(self, user_id: str, item_data: Dict[str, Any]) -> Dict[str, Any]:
        """Publish an item (agent or workflow) to the user's private library"""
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
            import re
            safe_id = re.sub(r"[^a-zA-Z0-9_]+", "_", name.strip().lower()).strip('_')
            if not safe_id:
                safe_id = str(uuid.uuid4())
            item_id = f"{safe_id}_{uuid.uuid4().hex[:8]}"

            # Store both private and public configurations
            private_config = content.get('configuration', {})
            
            # Handle agents separately if provided (for workflows)
            agents = content.get('agents', [])
            if agents and 'agents' not in private_config:
                private_config = {**private_config, 'agents': agents}
            
            public_config = self._sanitize_config_for_public(private_config)

            # Extract placeholder configs from sections for persistence
            placeholder_config = {}
            try:
                if isinstance(private_config, dict):
                    if isinstance(private_config.get('tools'), dict) and 'placeholderConfig' in private_config.get('tools', {}):
                        placeholder_config.setdefault('tools', {})['placeholderConfig'] = private_config['tools']['placeholderConfig']
                    if isinstance(private_config.get('mcp'), dict) and 'placeholderConfig' in private_config.get('mcp', {}):
                        placeholder_config.setdefault('mcp', {})['placeholderConfig'] = private_config['mcp']['placeholderConfig']
                    if isinstance(private_config.get('memory'), dict) and 'placeholderConfig' in private_config.get('memory', {}):
                        placeholder_config.setdefault('memory', {})['placeholderConfig'] = private_config['memory']['placeholderConfig']
            except Exception:
                placeholder_config = {}

            library_item = {
                'user_id': user_id,
                'item_id': item_id,
                'name': name,
                'description': description,
                'category': category,
                'tags': tags,
                'type': item_type,
                'status': 'private',  # Start as private in library
                'author': item_data.get('author', ''),
                'version': item_data.get('version', '1.0.0'),
                # Store both configurations
                'private_configuration': private_config,
                'public_configuration': public_config,
                'placeholder_config': placeholder_config,
                # Also preserve the original content structure for backward compatibility
                'content': content,
                'created_at': item_data.get('created_at') or datetime.utcnow().isoformat(),
                'updated_at': datetime.utcnow().isoformat(),
                'published_to_marketplace': False
            }

            self.library_table.put_item(Item=library_item)
            return {'success': True, 'message': f'{item_type.title()} published to library', 'item_id': item_id}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def _sanitize_config_for_public(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Create a public version of the configuration with sensitive data replaced with placeholders"""
        if not config:
            return {}
        
        public_config = deepcopy(config)
        
        # Unified placeholder replacement system
        self._apply_placeholder_replacements(public_config)
        
        # Validate that no sensitive data has leaked through
        self._validate_sanitization(public_config)
        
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

    def list_library_items(self, user_id: str, item_type: Optional[str] = None) -> Dict[str, Any]:
        """List items in user's library"""
        try:
            query_params = {
                'KeyConditionExpression': 'user_id = :user_id',
                'ExpressionAttributeValues': {':user_id': user_id}
            }
            
            if item_type:
                query_params['FilterExpression'] = '#type = :type'
                query_params['ExpressionAttributeNames'] = {'#type': 'type'}
                query_params['ExpressionAttributeValues'][':type'] = item_type

            response = self.library_table.query(**query_params)
            items = response.get('Items', [])
            
            return {'success': True, 'items': items, 'count': len(items)}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_library_item(self, user_id: str, item_id: str, include_private: bool = True) -> Dict[str, Any]:
        """Get a specific library item"""
        try:
            response = self.library_table.get_item(
                Key={'user_id': user_id, 'item_id': item_id}
            )
            item = response.get('Item')
            
            if not item:
                return {'success': False, 'error': 'Item not found'}
            
            # If not including private data, remove private configuration
            if not include_private:
                item = deepcopy(item)
                item.pop('private_configuration', None)
                # Rename public_configuration to configuration for compatibility
                if 'public_configuration' in item:
                    item['configuration'] = item.pop('public_configuration')
            
            return {'success': True, 'item': item}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def update_library_item(self, user_id: str, item_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update a library item"""
        try:
            # Get current item
            current_result = self.get_library_item(user_id, item_id)
            if not current_result['success']:
                return current_result
            
            current_item = current_result['item']
            
            # Update fields
            updated_item = {
                **current_item,
                **updates,
                'updated_at': datetime.utcnow().isoformat()
            }
            
            # If configuration is updated, regenerate public version
            if 'private_configuration' in updates:
                updated_item['public_configuration'] = self._sanitize_config_for_public(
                    updates['private_configuration']
                )
            
            self.library_table.put_item(Item=updated_item)
            return {'success': True, 'message': 'Item updated successfully', 'item': updated_item}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def delete_library_item(self, user_id: str, item_id: str) -> Dict[str, Any]:
        """Delete a library item"""
        try:
            self.library_table.delete_item(
                Key={'user_id': user_id, 'item_id': item_id}
            )
            return {'success': True, 'message': 'Item deleted successfully'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def extract_agents_from_workflow(self, user_id: str, workflow_item_id: str) -> Dict[str, Any]:
        """Extract individual agents from a workflow in the library"""
        try:
            # Get the workflow item
            result = self.get_library_item(user_id, workflow_item_id, include_private=True)
            if not result['success']:
                return result
            
            workflow_item = result['item']
            
            # Check if it's actually a workflow
            if workflow_item.get('type') != 'workflow':
                return {'success': False, 'error': 'Item is not a workflow'}
            
            # Extract agents from the workflow configuration
            configuration = workflow_item.get('private_configuration', {})
            agents = configuration.get('agents', [])
            
            if not agents:
                return {'success': False, 'error': 'No agents found in this workflow'}
            
            extracted_agents = []
            
            for i, agent in enumerate(agents):
                # Create a new library item for each agent
                agent_name = agent.get('name', f'Agent {i+1}')
                agent_description = agent.get('description', f'Extracted from {workflow_item.get("name", "workflow")}')
                
                # Generate safe item_id for the agent
                import re
                safe_id = re.sub(r"[^a-zA-Z0-9_]+", "_", agent_name.strip().lower()).strip('_')
                if not safe_id:
                    safe_id = f"agent_{uuid.uuid4().hex[:8]}"
                agent_item_id = f"{safe_id}_{uuid.uuid4().hex[:8]}"
                
                # Create agent library item
                agent_item = {
                    'user_id': user_id,
                    'item_id': agent_item_id,
                    'name': agent_name,
                    'description': agent_description,
                    'type': 'agent',
                    'category': workflow_item.get('category', 'Uncategorized'),
                    'tags': workflow_item.get('tags', []) + ['extracted'],
                    'author': workflow_item.get('author'),
                    'version': '1.0.0',
                    'private_configuration': agent.get('private_configuration', agent),
                    'public_configuration': agent.get('public_configuration', {}),
                    'placeholder_config': agent.get('placeholder_config', {}),
                    'source_workflow_id': workflow_item_id,
                    'source_workflow_name': workflow_item.get('name'),
                    'extracted_at': datetime.utcnow().isoformat(),
                    'published_to_marketplace': False,
                    'created_at': datetime.utcnow().isoformat(),
                    'updated_at': datetime.utcnow().isoformat()
                }
                
                # Store the agent in library
                self.library_table.put_item(Item=agent_item)
                extracted_agents.append({
                    'item_id': agent_item_id,
                    'name': agent_name,
                    'description': agent_description
                })
            
            return {
                'success': True, 
                'message': f'Successfully extracted {len(extracted_agents)} agents from workflow',
                'extracted_agents': extracted_agents,
                'source_workflow': {
                    'item_id': workflow_item_id,
                    'name': workflow_item.get('name')
                }
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def publish_to_marketplace_from_library(self, user_id: str, item_id: str, marketplace_service) -> Dict[str, Any]:
        """Publish a library item to the marketplace using sanitized public configuration"""
        try:
            # Get the library item
            result = self.get_library_item(user_id, item_id, include_private=False)
            if not result['success']:
                return result
            
            library_item = result['item']
            
            # Prepare marketplace data using public configuration
            # Backward compatibility: ensure agents are present in configuration if they exist in content
            public_config = deepcopy(library_item.get('public_configuration', {}))
            try:
                if (
                    isinstance(public_config, dict)
                    and 'agents' not in public_config
                    and isinstance(library_item.get('content', {}), dict)
                    and isinstance(library_item.get('content', {}).get('agents', []), list)
                    and library_item.get('content', {}).get('agents', [])
                ):
                    # Sanitize agents from content before publishing to marketplace
                    content_agents = library_item.get('content', {}).get('agents', [])
                    sanitized_agents = []
                    for agent in content_agents:
                        if isinstance(agent, dict):
                            sanitized_agents.append(self._sanitize_config_for_public(agent))
                        else:
                            sanitized_agents.append(agent)
                    public_config['agents'] = sanitized_agents
            except Exception:
                # If any sanitation or merging fails, fall back to original public_config
                pass

            marketplace_data = {
                'name': library_item.get('name'),
                'description': library_item.get('description'),
                'category': library_item.get('category'),
                'tags': library_item.get('tags', []),
                'type': library_item.get('type'),
                'author': library_item.get('author'),
                'version': library_item.get('version'),
                'library_item_id': item_id,  # Pass library item ID for reference
                'content': {
                    'configuration': public_config
                }
            }
            
            # Publish to marketplace
            marketplace_result = marketplace_service.publish_to_marketplace(user_id, marketplace_data)
            
            if marketplace_result['success']:
                # Mark library item as published to marketplace (keep private copy)
                update_result = self.update_library_item(user_id, item_id, {
                    'published_to_marketplace': True,
                    'marketplace_item_id': marketplace_result['item_id'],
                    'published_at': datetime.utcnow().isoformat()
                })
                
                if not update_result['success']:
                    print(f"Warning: Failed to update library item {item_id}: {update_result['error']}")
                
                return {
                    'success': True,
                    'message': f'{library_item.get("type", "Item").title()} published to marketplace',
                    'marketplace_item_id': marketplace_result['item_id'],
                    'published': True
                }
            else:
                return marketplace_result
                
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def unpublish_from_marketplace(self, user_id: str, item_id: str, marketplace_service) -> Dict[str, Any]:
        """Unpublish a library item from the marketplace while keeping the private copy"""
        try:
            # Get the library item
            result = self.get_library_item(user_id, item_id)
            if not result['success']:
                return result
            
            library_item = result['item']
            
            # Check if item is published to marketplace
            if not library_item.get('published_to_marketplace'):
                return {'success': False, 'error': 'Item is not published to marketplace'}
            
            marketplace_item_id = library_item.get('marketplace_item_id')
            if not marketplace_item_id:
                return {'success': False, 'error': 'Marketplace item ID not found'}
            
            # Delete from marketplace (this would need to be implemented in marketplace service)
            # For now, we'll just update the library item status
            update_result = self.update_library_item(user_id, item_id, {
                'published_to_marketplace': False,
                'marketplace_item_id': '',
                'unpublished_at': datetime.utcnow().isoformat()
            })
            
            if update_result['success']:
                return {
                    'success': True,
                    'message': f'{library_item.get("type", "Item").title()} unpublished from marketplace',
                    'unpublished': True
                }
            else:
                return update_result
                
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def search_library_items(self, user_id: str, query: str = "", item_type: Optional[str] = None) -> Dict[str, Any]:
        """Search items in user's library"""
        try:
            # Get all library items first
            result = self.list_library_items(user_id, item_type)
            if not result['success']:
                return result
            
            items = result['items']
            
            # Filter by query if provided
            if query:
                query_lower = query.lower()
                filtered_items = []
                for item in items:
                    if (query_lower in item.get('name', '').lower() or 
                        query_lower in item.get('description', '').lower() or
                        any(query_lower in tag.lower() for tag in item.get('tags', []))):
                        filtered_items.append(item)
                items = filtered_items
            
            return {'success': True, 'items': items, 'count': len(items)}
        except Exception as e:
            return {'success': False, 'error': str(e)}
