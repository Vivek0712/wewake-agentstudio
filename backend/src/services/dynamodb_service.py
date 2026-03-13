import os
import boto3
import json
import uuid
from datetime import datetime, timezone
from botocore.exceptions import ClientError
from typing import Dict, List, Optional, Any
from decimal import Decimal

from .storage_service import StorageService

class DynamoDBService:
    def __init__(self, region_name='us-east-1', table_name='dev-agentic-workflows'):
        """
        Initialize DynamoDB service for agentic workflows.
        When USE_LOCAL_STORAGE=1 or AWS is unavailable, _available is False and
        workflow/agent methods return empty or error so the app can run in demo mode.
        """
        self.region_name = region_name
        self.table_name = table_name
        self.stats_table_name = 'user-dashboard-stats'
        self.agents_table_name = os.getenv('AGENTS_TABLE', 'agents')
        self.tools_table_name = os.getenv('TOOLS_TABLE', 'tools')
        self.workflow_agents_table_name = os.getenv('WORKFLOW_AGENTS_TABLE', 'workflow-agents')
        self._available = False
        self.dynamodb = None
        self.dynamodb_client = None
        self.table = None
        self.stats_table = None
        self.agents_table = None
        self.tools_table = None
        self.workflow_agents_table = None
        self.storage = None
        self.storage_bucket = None

        if os.environ.get("USE_LOCAL_STORAGE", "").strip() in ("1", "true", "yes"):
            print("ℹ️  USE_LOCAL_STORAGE=1: DynamoDB disabled. Library/Marketplace use local JSON.")
            return

        try:
            self.dynamodb = boto3.resource('dynamodb', region_name=region_name)
            self.dynamodb_client = boto3.client('dynamodb', region_name=region_name)
            self.table = self.dynamodb.Table(table_name)
            self.stats_table = self.dynamodb.Table(self.stats_table_name)
            self.agents_table = self.dynamodb.Table(self.agents_table_name)
            self.tools_table = self.dynamodb.Table(self.tools_table_name)
            self.workflow_agents_table = self.dynamodb.Table(self.workflow_agents_table_name)
            storage_bucket = os.getenv('WORKFLOW_STORAGE_BUCKET')
            if storage_bucket:
                try:
                    self.storage = StorageService(storage_bucket, region_name=region_name)
                    self.storage_bucket = storage_bucket
                except Exception as exc:
                    print(f"⚠️  Failed to initialize StorageService ({storage_bucket}): {exc}")
                    self.storage = None
                    self.storage_bucket = None
            else:
                self.storage = None
                self.storage_bucket = None
            self._ensure_table_exists()
            self._ensure_stats_table_exists()
            self._ensure_agents_table_exists()
            self._ensure_tools_table_exists()
            self._ensure_workflow_agents_table_exists()
            self._available = True
        except Exception as e:
            print(f"⚠️  DynamoDB unavailable (use USE_LOCAL_STORAGE=1 for demo): {e}")
            self._available = False
            self.dynamodb = None
            self.table = None
            self.stats_table = None
            self.agents_table = None
            self.tools_table = None
            self.workflow_agents_table = None
            self.storage = None
            self.storage_bucket = None
    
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

    def _decimal_default(self, obj):
        """JSON serializer for Decimal objects"""
        if isinstance(obj, Decimal):
            return float(obj)
        raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")

    def _compute_effective_type(self, item: Dict) -> str:
        """Compute workflow type as 'single_agent' or 'multi_agent'.
        Falls back to 'single_agent' when unknown. Ignores legacy 'workflow'.
        """
        provided_type = item.get('type')
        if provided_type in ['single_agent', 'multi_agent']:
            return provided_type
        # Prefer explicit configuration.flowType if present
        cfg = item.get('configuration') or {}
        flow_type = cfg.get('flowType')
        if isinstance(flow_type, str):
            ft = flow_type.strip().lower()
            if ft == 'multi-agent':
                return 'multi_agent'
            if ft == 'single-agent':
                return 'single_agent'
        # Try to determine by agents list
        agents_list = item.get('agents')
        if agents_list is None:
            agents_list = item.get('configuration', {}).get('agents')
        if isinstance(agents_list, dict):
            agents_list = agents_list.get('items') or agents_list.get('list') or []
        agents_count = len(agents_list) if isinstance(agents_list, list) else 0
        return 'multi_agent' if agents_count > 1 else 'single_agent'
    
    def _store_blob(self, user_id: str, workflow_id: str, blob_type: str, data: Any) -> Optional[str]:
        """Persist large blobs in S3 and return the object key. ALWAYS uses S3 - no fallback."""
        if data is None:
            return None
        
        # S3 is required - fail if not configured
        if not self.storage:
            error_msg = f"S3 storage is required but not configured. Cannot store {blob_type} for workflow {workflow_id}. Set WORKFLOW_STORAGE_BUCKET environment variable."
            print(f"❌ {error_msg}")
            raise ValueError(error_msg)
        
        # Check data size before storing
        import json
        try:
            json_str = json.dumps(data, default=str)
            size_mb = len(json_str) / (1024 * 1024)
            
            # Warn if data is unusually large (> 10 MB)
            MAX_REASONABLE_SIZE = 10 * 1024 * 1024  # 10 MB
            if len(json_str) > MAX_REASONABLE_SIZE:
                print(f"⚠️ WARNING: Attempting to store {blob_type} of {size_mb:.2f} MB for workflow {workflow_id}")
                print(f"   This is unusually large. Possible issues:")
                print(f"   - Circular references")
                print(f"   - Storing generated code instead of configuration")
                print(f"   - Massive nested structures")
                
                # Try to identify problematic keys
                if isinstance(data, dict):
                    print(f"   Top-level keys: {list(data.keys())[:10]}")
                    # Check for suspicious patterns
                    for key, value in list(data.items())[:5]:
                        if isinstance(value, (dict, list)):
                            value_str = str(value)[:200]
                            print(f"   {key}: {type(value).__name__} (sample: {value_str}...)")
                
                # Still store it but log the warning
        except Exception as e:
            print(f"⚠️ Could not validate size of {blob_type} before storing: {e}")
            # Continue anyway - might be serializable differently
        
        key = f"{user_id}/{workflow_id}/{blob_type}.json"
        try:
            self.storage.save_json(key, data)
            return key
        except Exception as e:
            print(f"❌ Failed to store {blob_type} in S3: {e}")
            import traceback
            traceback.print_exc()
            return None

    def _load_blob(self, key: Optional[str]) -> Optional[Any]:
        if not key or not self.storage:
            if not key:
                print(f"[HYDRATION] No S3 key provided")
            if not self.storage:
                print(f"[HYDRATION] S3 storage not configured")
            return None
        try:
            data = self.storage.load_json(key)
            return data
        except Exception as e:
            print(f"[HYDRATION] ❌ Failed to load from S3 ({key}): {e}")
            return None

    def _delete_blob(self, key: Optional[str]):
        if key and self.storage:
            self.storage.delete_object(key)
    
    def _hydrate_external_fields(self, item: Dict):
        """If configuration or builder state live in S3, load them into the item."""
        config_key = item.get('configuration_s3_key')
        builder_key = item.get('agent_builder_state_s3_key')
        
        # ALWAYS fetch from S3 - no fallback, no inline storage, no size checks
        # Simple and fast - just load and set
        if config_key:
            config = self._load_blob(config_key)
            item['configuration'] = config if config is not None else {}
        else:
            item['configuration'] = {}
        
        if builder_key:
            builder_state = self._load_blob(builder_key)
            item['agent_builder_state'] = builder_state if builder_state is not None else {}
        else:
            item['agent_builder_state'] = {}
        
        # Extract agents from configuration for backward compatibility (UI expects this)
        # This is lightweight since we're just copying references
        if 'configuration' in item and isinstance(item['configuration'], dict):
            item['agents'] = item['configuration'].get('agents', [])
    
    def _ensure_table_exists(self):
        """
        Create the DynamoDB table if it doesn't exist
        """
        try:
            # Check if table exists
            self.table.load()
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                self._create_table()
            else:
                raise e
    
    def _create_table(self):
        """
        Create the workflows table with proper schema
        """
        try:
            table = self.dynamodb.create_table(
                TableName=self.table_name,
                KeySchema=[
                    {
                        'AttributeName': 'user_id',
                        'KeyType': 'HASH'  # Partition key
                    },
                    {
                        'AttributeName': 'workflow_id',
                        'KeyType': 'RANGE'  # Sort key
                    }
                ],
                AttributeDefinitions=[
                    {
                        'AttributeName': 'user_id',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'workflow_id',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'status',
                        'AttributeType': 'S'
                    }
                ],
                GlobalSecondaryIndexes=[
                    {
                        'IndexName': 'status-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'user_id',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'status',
                                'KeyType': 'RANGE'
                            }
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        }
                    }
                ],
                BillingMode='PAY_PER_REQUEST'
            )
            
            # Wait for table to be created
            table.meta.client.get_waiter('table_exists').wait(TableName=self.table_name)
            
        except ClientError as e:
            raise e

    def _ensure_agents_table_exists(self):
        """Create the agents table if it doesn't exist"""
        try:
            self.agents_table.load()
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                self._create_agents_table()
            else:
                raise e

    def _create_agents_table(self):
        """Create the agents table with PK (id, user_id) and GSI on user_id"""
        try:
            table = self.dynamodb.create_table(
                TableName=self.agents_table_name,
                KeySchema=[
                    { 'AttributeName': 'id', 'KeyType': 'HASH' },
                    { 'AttributeName': 'user_id', 'KeyType': 'RANGE' }
                ],
                AttributeDefinitions=[
                    { 'AttributeName': 'id', 'AttributeType': 'S' },
                    { 'AttributeName': 'user_id', 'AttributeType': 'S' }
                ],
                GlobalSecondaryIndexes=[
                    {
                        'IndexName': 'user_id-index',
                        'KeySchema': [
                            { 'AttributeName': 'user_id', 'KeyType': 'HASH' }
                        ],
                        'Projection': { 'ProjectionType': 'ALL' }
                    }
                ],
                BillingMode='PAY_PER_REQUEST'
            )
            table.meta.client.get_waiter('table_exists').wait(TableName=self.agents_table_name)
            self.agents_table = table
        except ClientError as e:
            raise e

    # --- Generic helpers used by AgentService ---
    def _ensure_workflow_agents_table_exists(self):
        """Create the workflow_agents relationship table if it doesn't exist"""
        try:
            self.workflow_agents_table.load()
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                self._create_workflow_agents_table()
            else:
                raise e

    def _create_workflow_agents_table(self):
        """Create the workflow_agents relationship table with PK (workflow_id, agent_id) and GSIs"""
        try:
            table = self.dynamodb.create_table(
                TableName=self.workflow_agents_table_name,
                KeySchema=[
                    { 'AttributeName': 'workflow_id', 'KeyType': 'HASH' },
                    { 'AttributeName': 'agent_id', 'KeyType': 'RANGE' }
                ],
                AttributeDefinitions=[
                    { 'AttributeName': 'workflow_id', 'AttributeType': 'S' },
                    { 'AttributeName': 'agent_id', 'AttributeType': 'S' },
                    { 'AttributeName': 'user_id', 'AttributeType': 'S' }
                ],
                GlobalSecondaryIndexes=[
                    {
                        'IndexName': 'agent_id-index',
                        'KeySchema': [
                            { 'AttributeName': 'agent_id', 'KeyType': 'HASH' }
                        ],
                        'Projection': { 'ProjectionType': 'ALL' }
                    },
                    {
                        'IndexName': 'user_id-index',
                        'KeySchema': [
                            { 'AttributeName': 'user_id', 'KeyType': 'HASH' }
                        ],
                        'Projection': { 'ProjectionType': 'ALL' }
                    }
                ],
                BillingMode='PAY_PER_REQUEST'
            )
            table.meta.client.get_waiter('table_exists').wait(TableName=self.workflow_agents_table_name)
            self.workflow_agents_table = table
            print(f"✅ Created workflow_agents relationship table: {self.workflow_agents_table_name}")
        except ClientError as e:
            print(f"⚠️ Could not create workflow_agents table: {e}")

    def _ensure_tools_table_exists(self):
        """Create the tools table if it doesn't exist"""
        try:
            self.tools_table.load()
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                self._create_tools_table()
            else:
                raise e

    def _create_tools_table(self):
        """Create the tools table with PK (id, user_id) and GSI on user_id"""
        try:
            table = self.dynamodb.create_table(
                TableName=self.tools_table_name,
                KeySchema=[
                    { 'AttributeName': 'id', 'KeyType': 'HASH' },
                    { 'AttributeName': 'user_id', 'KeyType': 'RANGE' }
                ],
                AttributeDefinitions=[
                    { 'AttributeName': 'id', 'AttributeType': 'S' },
                    { 'AttributeName': 'user_id', 'AttributeType': 'S' }
                ],
                GlobalSecondaryIndexes=[
                    {
                        'IndexName': 'user_id-index',
                        'KeySchema': [ { 'AttributeName': 'user_id', 'KeyType': 'HASH' } ],
                        'Projection': { 'ProjectionType': 'ALL' }
                    }
                ],
                BillingMode='PAY_PER_REQUEST'
            )
            table.meta.client.get_waiter('table_exists').wait(TableName=self.tools_table_name)
            self.tools_table = table
        except ClientError as e:
            raise e
    def put_item(self, table_name: str, item: Dict):
        if not self._available:
            raise ValueError('Storage not available')
        table = self.dynamodb.Table(table_name)
        return table.put_item(Item=item)

    def get_item(self, table_name: str, key: Dict):
        if not self._available:
            raise ValueError('Storage not available')
        table = self.dynamodb.Table(table_name)
        return table.get_item(Key=key)

    def query(self, table_name: str, query_params: Dict):
        if not self._available:
            return {'Items': []}
        table = self.dynamodb.Table(table_name)
        return table.query(**query_params)

    def delete_item(self, table_name: str, key: Dict):
        if not self._available:
            raise ValueError('Storage not available')
        table = self.dynamodb.Table(table_name)
        return table.delete_item(Key=key)

    def create_workflow(self, user_id: str, workflow_data: Dict) -> Dict:
        """
        Create a new workflow with enhanced features.
        Supports both new (agent references) and legacy (embedded agents) formats.
        """
        if not self._available:
            return {'success': False, 'error': 'Storage not available. Use USE_LOCAL_STORAGE=1 for demo.'}
        try:
            # Use provided workflow_id or generate a new one
            workflow_id = workflow_data.get('workflow_id', str(uuid.uuid4()))
            timestamp = datetime.now(timezone.utc).isoformat()
            
            # Normalize configuration structure consistently
            normalized_config = self._normalize_configuration(workflow_data)
            
            # Extract agent IDs and normalize agents to lightweight references only
            # Full agent configurations are stored separately in agents table
            agent_ids = workflow_data.get('agent_ids', [])
            agents = normalized_config.get('agents', [])
            
            if isinstance(agents, list):
                # Normalize agents to lightweight references (id, name, description only)
                # Full agent configurations are stored separately in agents table
                normalized_agents = []
                for agent in agents:
                    if isinstance(agent, dict):
                        agent_id = agent.get('id')
                        if agent_id:
                            # Store only lightweight reference in workflow configuration
                            # Full configuration is in agents table
                            normalized_agents.append({
                                'id': agent_id,
                                'name': agent.get('name', 'Untitled Agent'),
                                'description': agent.get('description', '')
                            })
                            # Collect agent IDs
                            if agent_id not in agent_ids:
                                agent_ids.append(agent_id)
                        else:
                            # Legacy agent without ID - keep as is but try to extract
                            normalized_agents.append(agent)
                            if agent.get('id') and agent.get('id') not in agent_ids:
                                agent_ids.append(agent.get('id'))
                    else:
                        normalized_agents.append(agent)
                
                # Replace agents array with lightweight references only
                normalized_config['agents'] = normalized_agents
            
            # Sanitize configuration for publishing (remove secrets)
            sanitized_config = self._sanitize_config_for_publishing(normalized_config)
            
            # Use explicit type field - no fallback to computed type since we always provide explicit type
            final_type = workflow_data.get('type', 'single_agent')  # Default to single_agent if not specified
            
            # Ensure multi-agent workflows have proper topology
            if final_type == 'multi_agent' and not normalized_config.get('topology'):
                normalized_config['topology'] = 'agent-as-tools'
                print(f"⚠️  Setting default topology 'agent-as-tools' for multi-agent workflow")
            
            # ALWAYS store in S3 - no fallback to inline storage
            configuration_s3_key = self._store_blob(user_id, workflow_id, 'configuration', normalized_config)
            if not configuration_s3_key:
                raise ValueError(f"Failed to store configuration in S3 for workflow {workflow_id}")
            
            builder_state = workflow_data.get('agent_builder_state', {})
            builder_state_s3_key = None
            if builder_state:
                builder_state_s3_key = self._store_blob(user_id, workflow_id, 'builder-state', builder_state)
                if not builder_state_s3_key:
                    raise ValueError(f"Failed to store agent_builder_state in S3 for workflow {workflow_id}")

            item = {
                'user_id': user_id,
                'workflow_id': workflow_id,
                'name': workflow_data.get('name', 'Untitled Workflow'),
                'description': workflow_data.get('description', ''),
                'status': workflow_data.get('status', 'draft'),  # draft, private, published
                'type': final_type,  # single_agent or multi_agent
                'version': workflow_data.get('version', '1.0.0'),
                'is_private_version': workflow_data.get('is_private_version', True),
                'published_workflow_id': workflow_data.get('published_workflow_id', ''),
                'private_workflow_id': workflow_data.get('private_workflow_id', ''),
                # Store only agent IDs (lightweight) - full agent data is in S3 configuration
                'agent_ids': agent_ids,
                # ONLY store S3 keys - all large data is in S3
                'agent_builder_state_s3_key': builder_state_s3_key,
                'configuration_s3_key': configuration_s3_key,
                'marketplace_config': self._convert_floats_to_decimals(workflow_data.get('marketplace_config', {})),
                'created_at': timestamp,
                'updated_at': timestamp,
                'published_at': workflow_data.get('published_at', ''),
                'last_modified_by': user_id
            }
            
            # Convert float values to Decimal for DynamoDB compatibility
            converted_item = self._convert_floats_to_decimals(item)
            
            print(f"[DYNAMODB_SERVICE] About to put_item to table: {self.table_name}")
            print(f"   workflow_id: {workflow_id}")
            print(f"   user_id: {user_id}")
            print(f"   name: {item['name']}")
            print(f"   type: {item['type']}")
            print(f"   status: {item['status']}")
            print(f"   agent_ids: {agent_ids}")
            
            self.table.put_item(Item=converted_item)
            
            print(f"✅ [DYNAMODB_SERVICE] put_item completed successfully")
            
            # Update agent workflow counts and create workflow_agents relationships if agent_ids provided
            if agent_ids:
                self._update_agent_workflow_counts(agent_ids, increment=True)
                # Create workflow_agents relationship records
                self._create_workflow_agent_relationships(user_id, workflow_id, agent_ids)
            
            # Update user statistics
            self._update_user_stats(user_id, workflow_data.get('type', 'workflow'), workflow_data.get('status', 'draft'))
            
            return {
                'success': True,
                'workflow_id': workflow_id,
                'data': item
            }
            
        except ClientError as e:
            print(f"Error creating workflow: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            print(f"Unexpected error creating workflow: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def _sanitize_config_for_publishing(self, config: Dict) -> Dict:
        """Create a published-safe configuration using unified placeholder system"""
        # Deep copy with Decimal handling
        sanitized = json.loads(json.dumps(config, default=self._decimal_default))
        
        # Apply unified placeholder replacements
        self._apply_placeholder_replacements(sanitized)
        
        return sanitized
    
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

    def _extract_placeholder_config(self, config: Dict) -> Dict:
        """Extract a unified placeholder configuration from various sections (tools, mcp, memory).
        This does not alter the original configuration.
        """
        try:
            placeholder: Dict = {}
            tools_cfg = (config.get('tools') or {})
            if isinstance(tools_cfg, dict) and 'placeholderConfig' in tools_cfg:
                placeholder.setdefault('tools', {})['placeholderConfig'] = tools_cfg.get('placeholderConfig')
            mcp_cfg = (config.get('mcp') or {})
            if isinstance(mcp_cfg, dict) and 'placeholderConfig' in mcp_cfg:
                placeholder.setdefault('mcp', {})['placeholderConfig'] = mcp_cfg.get('placeholderConfig')
            memory_cfg = (config.get('memory') or {})
            if isinstance(memory_cfg, dict) and 'placeholderConfig' in memory_cfg:
                placeholder.setdefault('memory', {})['placeholderConfig'] = memory_cfg.get('placeholderConfig')
            return placeholder
        except Exception:
            return {}

    def _normalize_agents_dual_configs(self, agents: List[Dict]) -> List[Dict]:
        """Ensure each agent object contains private/public configurations and metadata.
        - Keeps backward compatibility by preserving 'configuration' as the private configuration.
        - Adds 'public_configuration', 'placeholder_config', 'source', 'is_placeholder' fields.
        """
        normalized: List[Dict] = []
        for agent in agents:
            try:
                # Accept either inline agent fields or nested configuration
                private_config = agent.get('configuration', agent if isinstance(agent, dict) else {})
                if not isinstance(private_config, dict):
                    private_config = {}
                placeholder_cfg = self._extract_placeholder_config(private_config)
                public_config = self._sanitize_config_for_publishing(private_config)

                # Preserve original fields but ensure configuration points to private_config
                base = dict(agent) if isinstance(agent, dict) else {}
                base['configuration'] = private_config
                base['public_configuration'] = public_config
                base['placeholder_config'] = placeholder_cfg
                base.setdefault('source', base.get('source') or 'new')
                base.setdefault('is_placeholder', base.get('is_placeholder') if isinstance(base.get('is_placeholder'), bool) else False)
                normalized.append(base)
            except Exception:
                # Fallback to original agent shape
                normalized.append(agent)
        return normalized

    def _update_user_stats(self, user_id: str, workflow_type: str, status: str):
        """Update user dashboard statistics"""
        try:
            # Update total count
            self._increment_stat(user_id, 'total_workflows')
            
            # Update type-specific counts
            self._increment_stat(user_id, f'total_{workflow_type}')
            
            # Update status-specific counts
            self._increment_stat(user_id, f'{status}_workflows')
            
            # Update type+status combinations
            self._increment_stat(user_id, f'{workflow_type}_{status}')
            
        except Exception as e:
            print(f"Error updating user stats: {e}")

    def _increment_stat(self, user_id: str, stat_type: str):
        """Increment a specific statistic for a user"""
        try:
            # Try to get existing stat
            response = self.stats_table.get_item(
                Key={
                    'user_id': user_id,
                    'stat_type': stat_type
                }
            )
            
            current_count = 0
            if 'Item' in response:
                current_count = int(response['Item']['count'])
            
            # Update the stat
            self.stats_table.put_item(
                Item={
                    'user_id': user_id,
                    'stat_type': stat_type,
                    'count': current_count + 1,
                    'last_updated': datetime.now(timezone.utc).isoformat()
                }
            )
            
        except Exception as e:
            print(f"Error incrementing stat {stat_type}: {e}")

    def get_user_dashboard_stats(self, user_id: str) -> Dict:
        """Get comprehensive dashboard statistics for a user"""
        try:
            # Get all stats for the user
            response = self.stats_table.query(
                KeyConditionExpression='user_id = :user_id',
                ExpressionAttributeValues={
                    ':user_id': user_id
                }
            )
            
            stats = {}
            for item in response.get('Items', []):
                stat_type = item['stat_type']
                count = int(item['count'])
                stats[stat_type] = count
            
            # Calculate derived statistics
            dashboard_stats = {
                'total_workflows': stats.get('total_workflows', 0),
                'draft_workflows': stats.get('draft_workflows', 0),
                'private_workflows': stats.get('private_workflows', 0),
                'published_workflows': stats.get('published_workflows', 0),
                'single_agent': {
                    'total': stats.get('total_single_agent', 0),
                    'draft': stats.get('single_agent_draft', 0),
                    'private': stats.get('single_agent_private', 0),
                    'published': stats.get('single_agent_published', 0)
                },
                'multi_agent': {
                    'total': stats.get('total_multi_agent', 0),
                    'draft': stats.get('multi_agent_draft', 0),
                    'private': stats.get('multi_agent_private', 0),
                    'published': stats.get('multi_agent_published', 0)
                },
                'workflow': {
                    'total': stats.get('total_workflow', 0),
                    'draft': stats.get('workflow_draft', 0),
                    'private': stats.get('workflow_private', 0),
                    'published': stats.get('workflow_published', 0)
                }
            }
            
            return {
                'success': True,
                'stats': dashboard_stats
            }
            
        except Exception as e:
            print(f"Error getting user dashboard stats: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def get_user_agent_stats(self, user_id: str) -> Dict:
        """Get agent counts for a user from the agents table"""
        try:
            # Query by user_id via GSI
            response = self.agents_table.query(
                IndexName='user_id-index',
                KeyConditionExpression='user_id = :uid',
                ExpressionAttributeValues={':uid': user_id}
            )
            items = response.get('Items', [])
            total = len(items)
            draft = len([a for a in items if a.get('status') == 'draft'])
            private = len([a for a in items if a.get('status') == 'private'])
            published = len([a for a in items if a.get('status') == 'published'])
            return {
                'success': True,
                'agent_stats': {
                    'total_agents': total,
                    'draft_agents': draft,
                    'private_agents': private,
                    'published_agents': published
                }
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_platform_stats(self) -> Dict:
        """Return platform-wide stats for homepage."""
        if not self._available:
            return {'success': True, 'platform_stats': {
                'total_workflows': 0,
                'single_agent_workflows': 0,
                'multi_agent_workflows': 0,
                'total_agents': 0,
                'published_workflows': 0,
                'published_agents': 0,
                'reused_agents': 0,
                'total_users': 0
            }}
        try:
            # Workflows - count ALL workflows including drafts, but deduplicate
            workflows_scan = self.table.scan(
                ProjectionExpression='user_id, workflow_id, #s, #t, is_private_version, published_workflow_id, configuration_s3_key',
                ExpressionAttributeNames={'#s': 'status', '#t': 'type'}
            )
            workflows = workflows_scan.get('Items', [])
            
            # Count unique workflows (avoid counting both private and published versions)
            # Only count a workflow once - prefer published version if both exist
            unique_workflows = {}
            workflows_published_count = 0
            single_agent_count = 0
            multi_agent_count = 0
            all_workflow_agents = []  # Collect all agents from workflows
            
            for w in workflows:
                status = w.get('status', 'draft')
                workflow_id = w.get('workflow_id')
                published_id = w.get('published_workflow_id')
                workflow_type = w.get('type', 'single_agent')
                
                # Count published workflows
                if str(status).lower() == 'published':
                    workflows_published_count += 1
                    # Always count published versions
                    unique_workflows[workflow_id] = w
                elif str(status).lower() == 'private' and not published_id:
                    # Private workflow without a published version - count it
                    unique_workflows[workflow_id] = w
                elif str(status).lower() == 'draft':
                    # Draft workflow - count it (unless it has a published version)
                    if not published_id:
                        unique_workflows[workflow_id] = w
                # If it's private WITH a published version, don't count it separately
            
            # Count workflow types and collect agents from workflows
            for w in unique_workflows.values():
                workflow_type = w.get('type', 'single_agent')
                if workflow_type == 'multi_agent':
                    multi_agent_count += 1
                else:
                    single_agent_count += 1
                
                # Try to get agents from workflow configuration
                # Configuration might be in S3 (stored as empty {} in DynamoDB)
                configuration = w.get('configuration', {})
                config_s3_key = w.get('configuration_s3_key')
                
                # If configuration is empty but we have an S3 key, load from S3
                if (not configuration or not isinstance(configuration, dict) or len(configuration) == 0) and config_s3_key and self.storage:
                    try:
                        config_blob = self._load_blob(config_s3_key)
                        if config_blob and isinstance(config_blob, dict):
                            configuration = config_blob
                    except Exception as e:
                        # Skip S3 load on error to avoid slowing down metrics
                        # This workflow's agents won't be counted, but metrics will still work
                        pass
                
                # Extract agents from configuration
                if isinstance(configuration, dict):
                    agents = configuration.get('agents', [])
                    if isinstance(agents, list) and len(agents) > 0:
                        # Collect all agents from this workflow
                        all_workflow_agents.extend(agents)
                    
            total_workflows = len(unique_workflows)
            
            # Count unique agents from workflows (by ID if available, otherwise count each agent)
            workflow_agent_ids = set()
            for agent in all_workflow_agents:
                if isinstance(agent, dict):
                    agent_id = agent.get('id') or agent.get('agentRef')
                    if agent_id:
                        workflow_agent_ids.add(str(agent_id))
                    else:
                        # If no ID, use a hash of the agent data to count unique agents
                        # This ensures each unique agent configuration is counted once
                        import hashlib
                        agent_str = str(sorted(agent.items()))
                        agent_hash = hashlib.md5(agent_str.encode()).hexdigest()[:8]
                        workflow_agent_ids.add(f"workflow_agent_{agent_hash}")
            
            # Total unique agents from workflows
            workflow_agents_count = len(workflow_agent_ids)
            
            # Agents - count from independent agents table
            try:
                agents_scan = self.agents_table.scan(
                    ProjectionExpression='id, user_id, #s, workflow_count', 
                    ExpressionAttributeNames={'#s': 'status'}
                )
                independent_agents = agents_scan.get('Items', [])
            except Exception:
                independent_agents = []
            
            # Combine counts: agents from workflows + independent agents
            # Deduplicate if an agent exists in both (count it once)
            independent_agent_ids = {str(a.get('id')) for a in independent_agents if a.get('id')}
            
            # Total agents = unique workflow agents + independent agents not in workflows
            # If an agent exists in both workflows and independent table, count it once
            total_agents = workflow_agents_count + len([a for a in independent_agents if str(a.get('id')) not in workflow_agent_ids])
            
            # Published agents = independent agents with published status
            agents_published = len([a for a in independent_agents if str(a.get('status', '')).lower() == 'published'])
            
            # Count reused agents (used in more than 1 workflow) - only from independent agents table
            reused_agents = len([a for a in independent_agents if a.get('workflow_count', 0) > 1])
            
            # Get user IDs from all workflows and agents
            workflow_users = {w.get('user_id') for w in unique_workflows.values() if w.get('user_id')}
            agent_users = {a.get('user_id') for a in independent_agents if a.get('user_id')}
            total_users = len(workflow_users.union(agent_users))
            
            return {
                'success': True,
                'platform_stats': {
                    'total_users': total_users,
                    'total_agents': total_agents,
                    'total_workflows': total_workflows,
                    'single_agent_workflows': single_agent_count,
                    'multi_agent_workflows': multi_agent_count,
                    'published_agents': agents_published,
                    'published_workflows': workflows_published_count,
                    'reused_agents': reused_agents
                }
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def _normalize_configuration(self, workflow_data: Dict) -> Dict:
        """Ensure configuration has canonical keys: flowType, topology, agents, connections, settings.
        - flowType uses hyphenated form: 'single-agent' | 'multi-agent' to match frontend.
        - agents pulled from either top-level 'agents' or configuration.agents.
        """
        config = (workflow_data.get('configuration') or {}).copy()
        # Pick agents from config first, else top-level
        agents = config.get('agents')
        if agents is None:
            agents = workflow_data.get('agents', [])
        if not isinstance(agents, list):
            agents = []
        # Support agent references by id
        normalized_agents = []
        for agent in agents:
            if isinstance(agent, dict) and 'agentRef' in agent and agent.get('id'):
                normalized_agents.append({'agentRef': agent['id']})
            else:
                normalized_agents.append(agent)
        # Determine flowType for configuration (hyphenated)
        flow_type = 'multi-agent' if len(normalized_agents) > 1 else 'single-agent'
        normalized = {
            'flowType': config.get('flowType', flow_type),
            'topology': config.get('topology', None),
            'agents': normalized_agents,
            'connections': config.get('connections', []),
            'settings': config.get('settings', {})
        }
        return normalized

    def reset_workflow_tables(self) -> Dict:
        """Drop and recreate the workflows table. WARNING: destructive."""
        try:
            # Delete table if exists
            try:
                self.dynamodb_client.delete_table(TableName=self.table_name)
                self.dynamodb_client.get_waiter('table_not_exists').wait(TableName=self.table_name)
            except ClientError as e:
                if e.response['Error']['Code'] != 'ResourceNotFoundException':
                    raise e
            # Recreate
            self._create_table()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def reset_stats_table(self) -> Dict:
        """Drop and recreate the user stats table. WARNING: destructive."""
        try:
            try:
                self.dynamodb_client.delete_table(TableName=self.stats_table_name)
                self.dynamodb_client.get_waiter('table_not_exists').wait(TableName=self.stats_table_name)
            except ClientError as e:
                if e.response['Error']['Code'] != 'ResourceNotFoundException':
                    raise e
            self._create_stats_table()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_workflow(self, user_id: str, workflow_id: str, hydrate: bool = True) -> Dict:
        """
        Get a specific workflow by ID.
        
        Args:
            user_id: User ID who owns the workflow
            workflow_id: Workflow ID to retrieve
            hydrate: If True, load full configuration from S3 (default: True for single workflow view)
        
        Returns:
            Dict with success status and workflow data
        """
        if not self._available:
            return {'success': False, 'error': 'Storage not available'}
        try:
            response = self.table.get_item(
                Key={
                    'user_id': user_id,
                    'workflow_id': workflow_id
                }
            )
            
            if 'Item' in response:
                item = response['Item']
                
                # Convert Decimals to floats
                for key, value in item.items():
                    if isinstance(value, Decimal):
                        item[key] = float(value)
                
                # Hydrate configuration from S3 if requested (default: True for get operations)
                if hydrate:
                    self._hydrate_external_fields(item)
                    # Also resolve agent references if agents are embedded in configuration
                    if 'configuration' in item and isinstance(item['configuration'], dict):
                        agents = item['configuration'].get('agents', [])
                        # If agents don't have IDs, try to resolve them from agent_ids list
                        agent_ids = item.get('agent_ids', [])
                        if agent_ids and isinstance(agents, list):
                            for i, agent in enumerate(agents):
                                if isinstance(agent, dict) and not agent.get('id'):
                                    if i < len(agent_ids):
                                        agent['id'] = agent_ids[i]
                else:
                    # Calculate agent_count without hydrating configuration
                    agent_ids = item.get('agent_ids', [])
                    item['agent_count'] = len(agent_ids) if isinstance(agent_ids, list) else 0
                    # Remove configuration if it somehow exists
                    item.pop('configuration', None)
                    item.pop('agent_builder_state', None)
                
                return {
                    'success': True,
                    'data': item
                }
            else:
                return {
                    'success': False,
                    'error': 'Workflow not found'
                }
                
        except ClientError as e:
            print(f"Error getting workflow: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def list_workflows(self, user_id: str, status: Optional[str] = None, hydrate: bool = False) -> Dict:
        """
        List all workflows for a user, optionally filtered by status.
        
        Args:
            user_id: User ID to list workflows for
            status: Optional status filter (draft, private, published)
            hydrate: If True, load full configurations from S3 (default: False for list view)
        
        Returns:
            Dict with success status, workflows list (metadata only by default), and count
        """
        if not self._available:
            return {'success': True, 'workflows': [], 'count': 0}
        try:
            print(f"[DYNAMODB_SERVICE] list_workflows called")
            print(f"   user_id: {user_id}")
            print(f"   status filter: {status}")
            print(f"   hydrate: {hydrate}")
            print(f"   table: {self.table_name}")
            
            if status:
                # Query using GSI
                print(f"   Using status-index GSI")
                response = self.table.query(
                    IndexName='status-index',
                    KeyConditionExpression='user_id = :user_id AND #status = :status',
                    ExpressionAttributeNames={
                        '#status': 'status'
                    },
                    ExpressionAttributeValues={
                        ':user_id': user_id,
                        ':status': status
                    }
                )
            else:
                # Query all workflows for user
                print(f"   Using primary key query")
                response = self.table.query(
                    KeyConditionExpression='user_id = :user_id',
                    ExpressionAttributeValues={
                        ':user_id': user_id
                    }
                )
            
            workflows = response.get('Items', [])
            print(f"   Found {len(workflows)} workflow(s)")
            
            # Convert Decimal back to float for JSON serialization
            for workflow in workflows:
                # Convert Decimals to floats
                for key, value in workflow.items():
                    if isinstance(value, Decimal):
                        workflow[key] = float(value)
                
                # Only hydrate configuration from S3 if explicitly requested
                # For list view, we return metadata only to keep response size manageable
                if hydrate:
                    self._hydrate_external_fields(workflow)
                else:
                    # Calculate agent_count from agent_ids (lightweight metadata already in DynamoDB)
                    # Don't load full configuration from S3
                    agent_ids = workflow.get('agent_ids', [])
                    
                    # Load agents: try agents table first, fallback to embedded S3 configuration
                    lightweight_agents = []
                    agents_from_table = []
                    agents_not_found = []
                    
                    if agent_ids:
                        # Try to load from agents table first
                        agents_from_table = self._get_lightweight_agents(agent_ids)
                        
                        # Check which agents were found vs not found
                        found_agent_ids = {agent.get('id') for agent in agents_from_table if agent.get('id') and agent.get('name') != 'Unknown Agent'}
                        agents_not_found = [aid for aid in agent_ids if aid not in found_agent_ids]
                        
                        # Use found agents from table
                        lightweight_agents = [a for a in agents_from_table if a.get('id') in found_agent_ids]
                    
                    # If some agents not found in table, or no agent_ids, load from embedded S3 configuration
                    if agents_not_found or not agent_ids:
                        config_key = workflow.get('configuration_s3_key')
                        if config_key:
                            try:
                                config = self._load_blob(config_key)
                                if isinstance(config, dict):
                                    embedded_agents = config.get('agents', [])
                                    if isinstance(embedded_agents, list):
                                        # Build a map of agent_id -> embedded agent for quick lookup
                                        embedded_agents_map = {}
                                        for agent in embedded_agents:
                                            if isinstance(agent, dict):
                                                agent_id = agent.get('id', agent.get('agentRef'))
                                                if agent_id:
                                                    embedded_agents_map[agent_id] = agent
                                        
                                        # For agents not found in table, load from embedded configuration
                                        for agent_id in agents_not_found:
                                            if agent_id in embedded_agents_map:
                                                agent = embedded_agents_map[agent_id]
                                                # Get agent configuration (could be nested or flat)
                                                agent_config = agent.get('configuration', agent)
                                                if not isinstance(agent_config, dict):
                                                    agent_config = agent
                                                
                                                # Build agent object with all available data
                                                lightweight_agent = {
                                                    'id': agent_id,
                                                    'name': agent.get('name', agent_config.get('name', 'Untitled Agent')),
                                                    'description': agent.get('description', agent_config.get('description', '')),
                                                    'status': agent.get('status', 'draft'),
                                                    # Include full configuration for frontend
                                                    'configuration': agent_config,
                                                    # Include top-level fields for direct access
                                                    'modelProvider': agent_config.get('modelProvider', agent_config.get('model', {}).get('provider')),
                                                    'modelId': agent_config.get('modelId', agent_config.get('model', {}).get('modelId')),
                                                    'selectedTools': agent_config.get('selectedTools', []),
                                                    'customTools': agent_config.get('customTools', []),
                                                    'mcp': agent_config.get('mcp', {}),
                                                    'memory': agent_config.get('memory', {})
                                                }
                                                lightweight_agents.append(lightweight_agent)
                                        
                                        # If no agent_ids, load all embedded agents (legacy workflows)
                                        if not agent_ids:
                                            for agent in embedded_agents:
                                                if isinstance(agent, dict):
                                                    # Get agent configuration (could be nested or flat)
                                                    agent_config = agent.get('configuration', agent)
                                                    if not isinstance(agent_config, dict):
                                                        agent_config = agent
                                                    
                                                    agent_id = agent.get('id', agent.get('agentRef'))
                                                    if agent_id:
                                                        # Build agent object with all available data
                                                        lightweight_agent = {
                                                            'id': agent_id,
                                                            'name': agent.get('name', agent_config.get('name', 'Untitled Agent')),
                                                            'description': agent.get('description', agent_config.get('description', '')),
                                                            'status': agent.get('status', 'draft'),
                                                            # Include full configuration for frontend
                                                            'configuration': agent_config,
                                                            # Include top-level fields for direct access
                                                            'modelProvider': agent_config.get('modelProvider', agent_config.get('model', {}).get('provider')),
                                                            'modelId': agent_config.get('modelId', agent_config.get('model', {}).get('modelId')),
                                                            'selectedTools': agent_config.get('selectedTools', []),
                                                            'customTools': agent_config.get('customTools', []),
                                                            'mcp': agent_config.get('mcp', {}),
                                                            'memory': agent_config.get('memory', {})
                                                        }
                                                        lightweight_agents.append(lightweight_agent)
                                            
                                            # Extract agent_ids from embedded agents for future use
                                            extracted_ids = [agent.get('id') for agent in embedded_agents if agent.get('id')]
                                            if extracted_ids:
                                                workflow['agent_ids'] = extracted_ids
                            except Exception as e:
                                print(f"⚠️ Error loading agents from S3 config for workflow {workflow.get('workflow_id')}: {e}")
                                import traceback
                                traceback.print_exc()
                    
                    workflow['agent_count'] = len(lightweight_agents) if lightweight_agents else (len(agent_ids) if isinstance(agent_ids, list) else 0)
                    
                    # Create a minimal configuration object with agents array for frontend compatibility
                    workflow['configuration'] = {
                        'agents': lightweight_agents
                    }
                    
                    # Ensure agent_builder_state is not included in response
                    # (it's stored in S3, loaded on-demand when needed)
                    workflow.pop('agent_builder_state', None)
            
            return {
                'success': True,
                'workflows': workflows,
                'count': len(workflows)
            }
            
        except ClientError as e:
            print(f"Error listing workflows: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def update_workflow(self, user_id: str, workflow_id: str, updates: Dict) -> Dict:
        """
        Update a workflow
        """
        if not self._available:
            return {'success': False, 'error': 'Storage not available'}
        try:
            # Ensure updates is not empty
            if not updates:
                return {
                    'success': False,
                    'error': 'No updates provided'
                }
            
            # Get old agent_ids before updating to track changes
            old_workflow_response = self.table.get_item(
                Key={'user_id': user_id, 'workflow_id': workflow_id}
            )
            old_agent_ids = []
            if 'Item' in old_workflow_response:
                old_agent_ids = old_workflow_response['Item'].get('agent_ids', [])
                if not isinstance(old_agent_ids, list):
                    old_agent_ids = []
            
            # ALWAYS store large fields in S3 - no fallback, no inline storage
            if 'configuration' in updates:
                config_data = updates['configuration']
                
                # Extract agent IDs from configuration to maintain proper references
                agent_ids = []
                if isinstance(config_data, dict):
                    agents = config_data.get('agents', [])
                    if isinstance(agents, list):
                        # Extract agent IDs and normalize agents to lightweight references only
                        # Full agent configurations are stored separately in agents table
                        normalized_agents = []
                        for agent in agents:
                            if isinstance(agent, dict):
                                agent_id = agent.get('id')
                                if agent_id:
                                    agent_ids.append(agent_id)
                                    # Store only lightweight reference (id, name, description)
                                    # Full configuration is in agents table, not in workflow
                                    normalized_agents.append({
                                        'id': agent_id,
                                        'name': agent.get('name', 'Untitled Agent'),
                                        'description': agent.get('description', '')
                                    })
                                else:
                                    # Legacy agent without ID - keep as is but extract ID if possible
                                    normalized_agents.append(agent)
                                    if agent.get('id'):
                                        agent_ids.append(agent.get('id'))
                            else:
                                normalized_agents.append(agent)
                        
                        # Replace agents array with lightweight references only
                        config_data['agents'] = normalized_agents
                        updates['configuration'] = config_data
                
                # If agent_ids not in updates, extract from configuration
                if 'agent_ids' not in updates and agent_ids:
                    updates['agent_ids'] = agent_ids
                
                config_key = self._store_blob(user_id, workflow_id, 'configuration', config_data)
                if not config_key:
                    raise ValueError(f"Failed to store configuration in S3 for workflow {workflow_id}")
                updates['configuration_s3_key'] = config_key
                # Remove from updates - only store S3 key in DynamoDB
                del updates['configuration']
            
            # Extract agent_ids from agent_builder_state if present
            if 'agent_builder_state' in updates:
                builder_data = updates['agent_builder_state']
                if builder_data:
                    # Try to extract agent IDs from agent_builder_state as well
                    if isinstance(builder_data, dict) and 'agent_ids' not in updates:
                        # Check if there's an agent configuration in builder_state
                        if 'id' in builder_data:
                            agent_id = builder_data.get('id')
                            if agent_id and agent_id not in updates.get('agent_ids', []):
                                updates.setdefault('agent_ids', []).append(agent_id)
                    
                    builder_key = self._store_blob(user_id, workflow_id, 'builder-state', builder_data)
                    if not builder_key:
                        raise ValueError(f"Failed to store agent_builder_state in S3 for workflow {workflow_id}")
                    updates['agent_builder_state_s3_key'] = builder_key
                # Remove from updates - only store S3 key in DynamoDB
                del updates['agent_builder_state']
            
            # Remove agents array if present - it's in S3 configuration
            if 'agents' in updates:
                del updates['agents']
            
            # Update agent workflow counts if agent_ids changed
            new_agent_ids = updates.get('agent_ids', old_agent_ids)
            if isinstance(new_agent_ids, list):
                # Determine which agents were added/removed
                old_set = set(old_agent_ids) if isinstance(old_agent_ids, list) else set()
                new_set = set(new_agent_ids) if isinstance(new_agent_ids, list) else set()
                
                # Decrement counts for removed agents and delete relationship records
                removed_agents = old_set - new_set
                if removed_agents:
                    self._update_agent_workflow_counts(list(removed_agents), increment=False)
                    # Delete specific relationship records for removed agents
                    self._delete_workflow_agent_relationships_by_agents(workflow_id, list(removed_agents))
                
                # Increment counts for added agents and create relationship records
                added_agents = new_set - old_set
                if added_agents:
                    self._update_agent_workflow_counts(list(added_agents), increment=True)
                    self._create_workflow_agent_relationships(user_id, workflow_id, list(added_agents))

            # Convert floats to Decimals for DynamoDB compatibility
            updates = self._convert_floats_to_decimals(updates)
            
            # Build update expression
            update_expression = "SET "
            expression_attribute_values = {}
            expression_attribute_names = {}
            
            for key, value in updates.items():
                if key in ['user_id', 'workflow_id']:
                    continue  # Skip primary key fields
                
                # Handle reserved keywords and special characters
                attr_name = f"#{key.replace('.', '_').replace('-', '_')}"
                attr_value = f":{key.replace('.', '_').replace('-', '_')}"
                
                update_expression += f"{attr_name} = {attr_value}, "
                expression_attribute_names[attr_name] = key
                
                # Convert None values to empty strings to avoid DynamoDB issues
                if value is None:
                    expression_attribute_values[attr_value] = ""
                else:
                    expression_attribute_values[attr_value] = value
            
            # Add updated_at timestamp
            update_expression += "#updated_at = :updated_at"
            expression_attribute_names["#updated_at"] = "updated_at"
            expression_attribute_values[":updated_at"] = datetime.now(timezone.utc).isoformat()
            
            # Remove trailing comma and whitespace
            update_expression = update_expression.rstrip(", ")
            
            # Debugging: Log the update expression
            
            response = self.table.update_item(
                Key={
                    'user_id': user_id,
                    'workflow_id': workflow_id
                },
                UpdateExpression=update_expression,
                ExpressionAttributeNames=expression_attribute_names,
                ExpressionAttributeValues=expression_attribute_values,
                ReturnValues="ALL_NEW"
            )
            
            updated_item = response['Attributes']
            self._hydrate_external_fields(updated_item)
            return {
                'success': True,
                'data': updated_item
            }
            
        except ClientError as e:
            print(f"Updates attempted: {updates}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            print(f"General error updating workflow {workflow_id}: {e}")
            print(f"Updates attempted: {updates}")
            return {
                'success': False,
                'error': str(e)
            }

    def delete_workflow(self, user_id: str, workflow_id: str) -> Dict:
        """
        Delete a workflow
        """
        if not self._available:
            return {'success': False, 'error': 'Storage not available'}
        try:
            # Remove any external blobs first
            existing = self.get_workflow(user_id, workflow_id, hydrate=False)
            if existing.get('success'):
                item = existing.get('data', {})
                self._delete_blob(item.get('configuration_s3_key'))
                self._delete_blob(item.get('agent_builder_state_s3_key'))
                
                # Update agent workflow counts before deleting relationships
                agent_ids = item.get('agent_ids', [])
                if agent_ids:
                    self._update_agent_workflow_counts(agent_ids, increment=False)
                
                # Delete workflow_agent relationships
                self._delete_workflow_agent_relationships(workflow_id)

            self.table.delete_item(
                Key={
                    'user_id': user_id,
                    'workflow_id': workflow_id
                }
            )
            
            return {
                'success': True,
                'message': 'Workflow deleted successfully'
            }
            
        except ClientError as e:
            print(f"Error deleting workflow: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def duplicate_workflow(self, user_id: str, workflow_id: str, new_name: str = None) -> Dict:
        """
        Duplicate a workflow
        """
        if not self._available:
            return {'success': False, 'error': 'Storage not available'}
        try:
            # Get the original workflow
            original = self.get_workflow(user_id, workflow_id)
            if not original['success']:
                return original
            
            original_data = original['data']
            
            # Hydrate from S3 if needed (get_workflow should already do this, but ensure it)
            self._hydrate_external_fields(original_data)
            
            # Use explicit type from original - no need to compute since we always provide explicit type
            effective_type = original_data.get('type', 'single_agent')

            # Create new workflow data (configuration will be stored in S3 by create_workflow)
            new_workflow_data = {
                'name': new_name or f"copy-of {original_data['name']}",
                'description': original_data.get('description', ''),
                'status': 'draft',  # Always start as draft
                'type': effective_type,
                'version': original_data.get('version', '1.0.0'),
                'is_private_version': True,
                # Copy full configuration surface (will be stored in S3 by create_workflow)
                'agents': original_data.get('agents', []),
                'agent_builder_state': original_data.get('agent_builder_state', {}),
                'configuration': original_data.get('configuration', {}),
                'marketplace_config': original_data.get('marketplace_config', {})
            }
            
            # Create the new workflow
            result = self.create_workflow(user_id, new_workflow_data)
            
            if result['success']:
                return {
                    'success': True,
                    'workflow_id': result['workflow_id'],
                    'message': 'Workflow duplicated successfully'
                }
            else:
                return result
            
        except Exception as e:
            print(f"Error duplicating workflow: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def save_agent_builder_state(self, user_id: str, workflow_id: str, builder_state: Dict) -> Dict:
        """
        Save agent builder state for a workflow
        """
        if not self._available:
            return {'success': False, 'error': 'Storage not available'}
        try:
            timestamp = datetime.now(timezone.utc).isoformat()
            
            # ALWAYS store in S3 - no fallback
            builder_state_key = None
            if builder_state:
                builder_state_key = self._store_blob(user_id, workflow_id, 'builder-state', builder_state)
                if not builder_state_key:
                    raise ValueError(f"Failed to store agent_builder_state in S3 for workflow {workflow_id}")
            
            # Update the workflow with builder state S3 key only - no inline storage
            update_expression = "SET #updated_at = :updated_at"
            expression_attribute_names = {
                '#updated_at': 'updated_at'
            }
            expression_attribute_values = {
                ':updated_at': timestamp
            }
            
            if builder_state_key:
                update_expression += ", #builder_state_s3_key = :builder_state_s3_key"
                expression_attribute_names['#builder_state_s3_key'] = 'agent_builder_state_s3_key'
                expression_attribute_values[':builder_state_s3_key'] = builder_state_key
            
            response = self.table.update_item(
                Key={
                    'user_id': user_id,
                    'workflow_id': workflow_id
                },
                UpdateExpression=update_expression,
                ExpressionAttributeNames=expression_attribute_names,
                ExpressionAttributeValues=expression_attribute_values,
                ReturnValues='ALL_NEW'
            )
            
            updated_item = response['Attributes']
            self._hydrate_external_fields(updated_item)
            return {
                'success': True,
                'data': updated_item
            }
            
        except ClientError as e:
            print(f"Error saving agent builder state: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def get_agent_builder_state(self, user_id: str, workflow_id: str) -> Dict:
        """
        Get agent builder state for a workflow
        """
        if not self._available:
            return {'success': True, 'data': {}}
        try:
            response = self.table.get_item(
                Key={
                    'user_id': user_id,
                    'workflow_id': workflow_id
                }
            )
            
            
            if 'Item' in response:
                item = response['Item']
                builder_state = item.get('agent_builder_state', {})
                if (not builder_state or builder_state == {}) and item.get('agent_builder_state_s3_key'):
                    loaded_state = self._load_blob(item.get('agent_builder_state_s3_key'))
                    if loaded_state is not None:
                        builder_state = loaded_state
                return {
                    'success': True,
                    'data': builder_state
                }
            else:
                return {
                    'success': False,
                    'error': 'Workflow not found'
                }
                
        except ClientError as e:
            return {
                'success': False,
                'error': str(e)
            }

    def create_private_version(self, user_id: str, workflow_id: str) -> Dict:
        """Create a private version of a published workflow"""
        try:
            # Get the original workflow
            original = self.get_workflow(user_id, workflow_id)
            if not original['success']:
                return original
            
            original_data = original['data']
            effective_type = original_data.get('type', 'single_agent')
            
            # Create new private version
            private_workflow_id = str(uuid.uuid4())
            timestamp = datetime.now(timezone.utc).isoformat()
            
            private_item = {
                'user_id': user_id,
                'workflow_id': private_workflow_id,
                'name': f"{original_data['name']} (Private Copy)",
                'description': original_data['description'],
                'status': 'private',
                'type': effective_type,
                'version': original_data['version'],
                'is_private_version': True,
                'published_workflow_id': workflow_id,
                'private_workflow_id': private_workflow_id,
                'configuration': original_data['configuration'],
                'marketplace_config': original_data.get('marketplace_config', {}),
                'created_at': timestamp,
                'updated_at': timestamp,
                'published_at': '',
                'last_modified_by': user_id
            }
            
            # Convert and save
            converted_item = self._convert_floats_to_decimals(private_item)
            self.table.put_item(Item=converted_item)
            
            # Update stats
            self._update_user_stats(user_id, original_data['type'], 'private')
            
            return {
                'success': True,
                'private_workflow_id': private_workflow_id,
                'data': private_item
            }
            
        except Exception as e:
            print(f"Error creating private version: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def publish_workflow(self, user_id: str, workflow_id: str, publish_data: Dict) -> Dict:
        """Publish a workflow to marketplace"""
        try:
            # Get the original workflow
            original = self.get_workflow(user_id, workflow_id)
            if not original['success']:
                return original
            
            original_data = original['data']
            effective_type = original_data.get('type', 'single_agent')
            
            # Create published version
            published_workflow_id = str(uuid.uuid4())
            timestamp = datetime.now(timezone.utc).isoformat()
            
            # Sanitize configuration for publishing
            sanitized_config = self._sanitize_config_for_publishing(original_data['configuration'])
            
            published_item = {
                'user_id': user_id,
                'workflow_id': published_workflow_id,
                'name': publish_data.get('name', original_data['name']),
                'description': publish_data.get('description', original_data['description']),
                'status': 'published',
                'type': effective_type,
                'version': original_data['version'],
                'is_private_version': False,
                'published_workflow_id': published_workflow_id,
                'private_workflow_id': workflow_id,
                'configuration': sanitized_config,
                'marketplace_config': self._convert_floats_to_decimals(publish_data.get('marketplace_config', {})),
                'created_at': timestamp,
                'updated_at': timestamp,
                'published_at': timestamp,
                'last_modified_by': user_id
            }
            
            # Convert and save
            converted_item = self._convert_floats_to_decimals(published_item)
            self.table.put_item(Item=converted_item)
            
            # Update original workflow to link to published version
            self.update_workflow(user_id, workflow_id, {
                'published_workflow_id': published_workflow_id,
                'status': 'private'
            })
            
            # Update stats
            self._update_user_stats(user_id, original_data['type'], 'published')
            
            return {
                'success': True,
                'published_workflow_id': published_workflow_id,
                'data': published_item
            }
            
        except Exception as e:
            print(f"Error publishing workflow: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def backfill_workflow_types(self) -> Dict:
        """Scan the table and update legacy items to have canonical 'type'."""
        try:
            scan_kwargs = {}
            updated = 0
            last_evaluated_key = None
            while True:
                if last_evaluated_key:
                    scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
                response = self.table.scan(**scan_kwargs)
                items = response.get('Items', [])
                for item in items:
                    current_type = item.get('type')
                    # Only update if type is missing or invalid (not 'single_agent' or 'multi_agent')
                    if not current_type or current_type not in ['single_agent', 'multi_agent']:
                        # Use computed type only for legacy data that doesn't have explicit type
                        effective_type = self._compute_effective_type(item)
                        # Update item with correct type
                        self.table.update_item(
                            Key={
                                'user_id': item['user_id'],
                                'workflow_id': item['workflow_id']
                            },
                            UpdateExpression='SET #t = :t, #updated_at = :u',
                            ExpressionAttributeNames={'#t': 'type', '#updated_at': 'updated_at'},
                            ExpressionAttributeValues={
                                ':t': effective_type,
                                ':u': datetime.now(timezone.utc).isoformat()
                            }
                        )
                        updated += 1
                last_evaluated_key = response.get('LastEvaluatedKey')
                if not last_evaluated_key:
                    break
            return {'success': True, 'updated': updated}
        except Exception as e:
            print(f"Error backfilling workflow types: {e}")
            return {'success': False, 'error': str(e)}

    def backfill_workflows(self) -> Dict:
        """
        Scan and backfill workflows to:
        - Normalize 'type' to 'single_agent' or 'multi_agent'
        - Populate 'agent_builder_state' from 'configuration' when missing
        """
        try:
            scan_kwargs = {}
            updated = 0
            last_evaluated_key = None
            while True:
                if last_evaluated_key:
                    scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
                response = self.table.scan(**scan_kwargs)
                items = response.get('Items', [])
                for item in items:
                    # Determine updates for this item
                    update_expressions = []
                    expr_attr_names = {}
                    expr_attr_values = {}

                    # Normalize type - only for legacy data without explicit type
                    current_type = item.get('type')
                    if not current_type or current_type not in ['single_agent', 'multi_agent']:
                        effective_type = self._compute_effective_type(item)
                        expr_attr_names['#t'] = 'type'
                        expr_attr_values[':t'] = effective_type
                        update_expressions.append('#t = :t')

                    # Backfill agent_builder_state from configuration if missing/empty
                    agent_builder_state = item.get('agent_builder_state')
                    configuration = item.get('configuration') or {}
                    if (not agent_builder_state or (isinstance(agent_builder_state, dict) and len(agent_builder_state) == 0)) and isinstance(configuration, dict) and len(configuration) > 0:
                        expr_attr_names['#abs'] = 'agent_builder_state'
                        expr_attr_values[':abs'] = self._convert_floats_to_decimals(configuration)
                        update_expressions.append('#abs = :abs')

                    if update_expressions:
                        # Always bump updated_at
                        expr_attr_names['#u'] = 'updated_at'
                        expr_attr_values[':u'] = datetime.now(timezone.utc).isoformat()
                        update_expressions.append('#u = :u')

                        self.table.update_item(
                            Key={'user_id': item['user_id'], 'workflow_id': item['workflow_id']},
                            UpdateExpression='SET ' + ', '.join(update_expressions),
                            ExpressionAttributeNames=expr_attr_names,
                            ExpressionAttributeValues=expr_attr_values
                        )
                        updated += 1

                last_evaluated_key = response.get('LastEvaluatedKey')
                if not last_evaluated_key:
                    break

            return {'success': True, 'updated': updated}
        except Exception as e:
            print(f"Error backfilling workflows: {e}")
            return {'success': False, 'error': str(e)}

    # ============================================================================
    # Agent-Workflow Relationship Management Methods
    # ============================================================================
    
    def _get_lightweight_agents(self, agent_ids: List[str]) -> List[Dict]:
        """
        Get agent metadata with configuration from agents table.
        Loads configuration from S3 if available to provide complete agent data for frontend.
        """
        if not agent_ids:
            return []
        
        lightweight_agents = []
        for agent_id in agent_ids:
            try:
                # Query agents table to get basic metadata
                response = self.agents_table.query(
                    KeyConditionExpression='id = :id',
                    ExpressionAttributeValues={':id': agent_id}
                )
                
                items = response.get('Items', [])
                if items:
                    agent = items[0]
                    
                    # Load configuration from S3 if available
                    agent_config = {}
                    config_key = agent.get('configuration_s3_key')
                    if config_key:
                        agent_config = self._load_blob(config_key) or {}
                    elif agent.get('configuration'):
                        # Fallback to inline configuration if S3 key not present
                        agent_config = agent.get('configuration', {})
                    
                    # Build agent object with metadata and configuration
                    # Frontend expects agents to have both top-level fields and nested configuration
                    lightweight_agent = {
                        'id': agent.get('id'),
                        'name': agent.get('name', agent_config.get('name', 'Untitled Agent')),
                        'description': agent.get('description', agent_config.get('description', '')),
                        'status': agent.get('status', 'draft'),
                        # Include configuration for frontend compatibility
                        'configuration': agent_config,
                        # Also include top-level fields that frontend might access directly
                        'modelProvider': agent_config.get('modelProvider', agent_config.get('model', {}).get('provider')),
                        'modelId': agent_config.get('modelId', agent_config.get('model', {}).get('modelId')),
                        'selectedTools': agent_config.get('selectedTools', []),
                        'customTools': agent_config.get('customTools', []),
                        'mcp': agent_config.get('mcp', {}),
                        'memory': agent_config.get('memory', {})
                    }
                    lightweight_agents.append(lightweight_agent)
                else:
                    # Agent not found in agents table, create placeholder
                    lightweight_agents.append({
                        'id': agent_id,
                        'name': 'Unknown Agent',
                        'description': 'Agent not found',
                        'status': 'unknown',
                        'configuration': {}
                    })
            except Exception as e:
                print(f"⚠️ Error getting lightweight agent {agent_id}: {e}")
                import traceback
                traceback.print_exc()
                # Add placeholder for failed lookup
                lightweight_agents.append({
                    'id': agent_id,
                    'name': 'Unknown Agent',
                    'description': 'Error loading agent',
                    'status': 'error',
                    'configuration': {}
                })
        
        return lightweight_agents
    
    def _create_workflow_agent_relationships(self, user_id: str, workflow_id: str, agent_ids: List[str]) -> None:
        """
        Create relationship records in workflow_agents table to track which agents belong to which workflows.
        
        Args:
            user_id: The user ID who owns the workflow
            workflow_id: The workflow ID
            agent_ids: List of agent IDs to create relationships for
        """
        if not agent_ids:
            return
        
        try:
            for agent_id in agent_ids:
                try:
                    # Create relationship record with composite key (workflow_id, agent_id)
                    # Also include user_id for filtering and GSIs
                    self.workflow_agents_table.put_item(
                        Item={
                            'workflow_id': workflow_id,
                            'agent_id': agent_id,
                            'user_id': user_id,
                            'created_at': datetime.now(timezone.utc).isoformat()
                        }
                    )
                except Exception as e:
                    print(f"⚠️ Error creating workflow_agent relationship for workflow {workflow_id}, agent {agent_id}: {e}")
        except Exception as e:
            print(f"⚠️ Error creating workflow_agent relationships: {e}")
            import traceback
            traceback.print_exc()
    
    def _delete_workflow_agent_relationships(self, workflow_id: str) -> None:
        """
        Delete all relationship records for a workflow from workflow_agents table.
        
        Args:
            workflow_id: The workflow ID to delete relationships for
        """
        try:
            # Query all relationships for this workflow
            response = self.workflow_agents_table.query(
                KeyConditionExpression='workflow_id = :workflow_id',
                ExpressionAttributeValues={':workflow_id': workflow_id}
            )
            
            relationships = response.get('Items', [])
            
            # Delete each relationship record
            for rel in relationships:
                try:
                    self.workflow_agents_table.delete_item(
                        Key={
                            'workflow_id': workflow_id,
                            'agent_id': rel.get('agent_id')
                        }
                    )
                except Exception as e:
                    print(f"⚠️ Error deleting workflow_agent relationship for workflow {workflow_id}, agent {rel.get('agent_id')}: {e}")
            
            # Handle pagination if there are more relationships
            while 'LastEvaluatedKey' in response:
                response = self.workflow_agents_table.query(
                    KeyConditionExpression='workflow_id = :workflow_id',
                    ExpressionAttributeValues={':workflow_id': workflow_id},
                    ExclusiveStartKey=response['LastEvaluatedKey']
                )
                
                relationships = response.get('Items', [])
                for rel in relationships:
                    try:
                        self.workflow_agents_table.delete_item(
                            Key={
                                'workflow_id': workflow_id,
                                'agent_id': rel.get('agent_id')
                            }
                        )
                    except Exception as e:
                        print(f"⚠️ Error deleting workflow_agent relationship for workflow {workflow_id}, agent {rel.get('agent_id')}: {e}")
        except Exception as e:
            print(f"⚠️ Error deleting workflow_agent relationships for workflow {workflow_id}: {e}")
            import traceback
            traceback.print_exc()
    
    def _delete_workflow_agent_relationships_by_agents(self, workflow_id: str, agent_ids: List[str]) -> None:
        """
        Delete specific relationship records for a workflow and list of agents.
        
        Args:
            workflow_id: The workflow ID
            agent_ids: List of agent IDs to delete relationships for
        """
        if not agent_ids:
            return
        
        try:
            for agent_id in agent_ids:
                try:
                    self.workflow_agents_table.delete_item(
                        Key={
                            'workflow_id': workflow_id,
                            'agent_id': agent_id
                        }
                    )
                except Exception as e:
                    print(f"⚠️ Error deleting workflow_agent relationship for workflow {workflow_id}, agent {agent_id}: {e}")
        except Exception as e:
            print(f"⚠️ Error deleting workflow_agent relationships for workflow {workflow_id}, agents {agent_ids}: {e}")
            import traceback
            traceback.print_exc()
    
    def _update_agent_workflow_counts(self, agent_ids: List[str], increment: bool = True):
        """
        Update workflow_count for agents when they are added/removed from workflows
        """
        if not agent_ids:
            return
        
        for agent_id in agent_ids:
            try:
                # Query agents table to find the agent
                response = self.agents_table.query(
                    KeyConditionExpression='id = :id',
                    ExpressionAttributeValues={':id': agent_id}
                )
                
                items = response.get('Items', [])
                if not items:
                    print(f"⚠️ Agent {agent_id} not found, skipping workflow count update")
                    continue
                
                agent = items[0]
                user_id = agent.get('user_id')
                
                # Update workflow_count
                if increment:
                    self.agents_table.update_item(
                        Key={'id': agent_id, 'user_id': user_id},
                        UpdateExpression='SET workflow_count = if_not_exists(workflow_count, :zero) + :inc',
                        ExpressionAttributeValues={':inc': 1, ':zero': 0}
                    )
                else:
                    self.agents_table.update_item(
                        Key={'id': agent_id, 'user_id': user_id},
                        UpdateExpression='SET workflow_count = if_not_exists(workflow_count, :one) - :dec',
                        ExpressionAttributeValues={':dec': 1, ':one': 1}
                    )
            except Exception as e:
                print(f"⚠️ Error updating workflow count for agent {agent_id}: {e}")
    
    def get_agent_workflows(self, agent_id: str, hydrate: bool = True) -> List[Dict]:
        """
        Get all workflows that use a specific agent using the workflow_agents relationship table.
        
        Args:
            agent_id: The agent ID to find workflows for
            hydrate: If True, load full configurations from S3 (default: True for complete workflow data)
        
        Returns:
            List of workflow dicts that use this agent
        """
        try:
            workflows = []
            
            # Use workflow_agents relationship table to find workflows efficiently
            try:
                response = self.workflow_agents_table.query(
                    IndexName='agent_id-index',
                    KeyConditionExpression='agent_id = :agent_id',
                    ExpressionAttributeValues={':agent_id': agent_id}
                )
                
                relationships = response.get('Items', [])
                workflow_ids = [rel.get('workflow_id') for rel in relationships if rel.get('workflow_id')]
                
                # Fetch workflows by workflow_id
                for workflow_id in workflow_ids:
                    # Get user_id from relationship if available
                    rel = next((r for r in relationships if r.get('workflow_id') == workflow_id), {})
                    user_id = rel.get('user_id')
                    
                    if user_id:
                        # Direct get with both keys
                        response = self.table.get_item(
                            Key={'user_id': user_id, 'workflow_id': workflow_id}
                        )
                        if 'Item' in response:
                            workflow = response['Item']
                            
                            # Convert Decimals to floats
                            for key, value in workflow.items():
                                if isinstance(value, Decimal):
                                    workflow[key] = float(value)
                            
                            # Hydrate configuration if requested
                            if hydrate:
                                self._hydrate_external_fields(workflow)
                            
                            workflows.append(workflow)
            except Exception as rel_error:
                # Fallback to scanning workflows table if relationship table query fails
                print(f"⚠️ Error querying workflow_agents table, falling back to scan: {rel_error}")
                response = self.table.scan(
                    FilterExpression='contains(agent_ids, :agent_id)',
                    ExpressionAttributeValues={':agent_id': agent_id}
                )
                
                workflows = response.get('Items', [])
                
                # Convert Decimals and hydrate
                for workflow in workflows:
                    for key, value in workflow.items():
                        if isinstance(value, Decimal):
                            workflow[key] = float(value)
                    if hydrate:
                        self._hydrate_external_fields(workflow)
            
            return workflows
        except Exception as e:
            print(f"Error getting workflows for agent {agent_id}: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def _hydrate_agent_configuration(self, agent: Dict) -> None:
        """
        Hydrate agent configuration from S3 if stored externally.
        Modifies the agent dict in place.
        """
        if not agent:
            return
        
        config_key = agent.get('configuration_s3_key')
        if config_key:
            configuration = self._load_blob(config_key)
            if configuration is not None:
                agent['configuration'] = configuration
                print(f"✅ Hydrated agent configuration from S3: {config_key}")
            else:
                print(f"⚠️ Failed to load agent configuration from S3: {config_key}")
    
    def get_agent_by_id(self, agent_id: str, user_id: Optional[str] = None, hydrate: bool = True) -> Optional[Dict]:
        """
        Get an agent by ID. If user_id is provided, verify ownership.
        
        Args:
            agent_id: The agent ID to retrieve
            user_id: Optional user ID for ownership verification
            hydrate: If True, load configuration from S3 if needed
        
        Returns:
            Agent dict with configuration hydrated from S3 if applicable
        """
        try:
            if user_id:
                # Direct get with both keys
                response = self.agents_table.get_item(
                    Key={'id': agent_id, 'user_id': user_id}
                )
                agent = response.get('Item')
            else:
                # Query by agent_id only
                response = self.agents_table.query(
                    KeyConditionExpression='id = :id',
                    ExpressionAttributeValues={':id': agent_id}
                )
                items = response.get('Items', [])
                agent = items[0] if items else None
            
            # Hydrate configuration from S3 if needed
            if agent and hydrate:
                self._hydrate_agent_configuration(agent)
            
            return agent
        except Exception as e:
            print(f"Error getting agent {agent_id}: {e}")
            return None
    
    def list_agents(self, user_id: str, hydrate: bool = False) -> List[Dict]:
        """
        List all agents for a user.
        
        Args:
            user_id: The user ID to list agents for
            hydrate: If True, load configurations from S3 (can be slow for many agents)
        
        Returns:
            List of agent dicts
        """
        try:
            response = self.agents_table.query(
                IndexName='user_id-index',
                KeyConditionExpression='user_id = :uid',
                ExpressionAttributeValues={':uid': user_id}
            )
            
            agents = response.get('Items', [])
            
            # Hydrate configurations if requested
            if hydrate:
                for agent in agents:
                    self._hydrate_agent_configuration(agent)
            
            return agents
        except Exception as e:
            print(f"Error listing agents for user {user_id}: {e}")
            return []
    
    def create_agent(self, user_id: str, agent_data: Dict) -> Dict:
        """
        Create a new independent agent entity.
        Agent configurations are always stored in S3 to maintain consistency
        and avoid DynamoDB item size limits.
        """
        try:
            agent_id = agent_data.get('id', str(uuid.uuid4()))
            timestamp = datetime.now(timezone.utc).isoformat()
            
            # Store configuration in S3 (ALWAYS required for agent configurations)
            # Agent configurations can be very large (custom tools, MCP configs, etc.)
            # and will easily exceed DynamoDB's 400KB item size limit
            configuration = agent_data.get('configuration', {})
            configuration_s3_key = None
            
            if configuration:
                config_size = len(json.dumps(configuration, default=str))
                
                if self.storage:
                    # Always store in S3 when configured
                    configuration_s3_key = self._store_blob(user_id, agent_id, 'agent-configuration', configuration)
                    if configuration_s3_key:
                        print(f"✅ Stored agent configuration in S3 ({config_size} bytes): {configuration_s3_key}")
                        configuration = {}  # Store empty dict in DynamoDB, reference in S3
                    else:
                        # S3 configured but storage failed
                        error_msg = f"Failed to store agent configuration in S3 for agent {agent_id}"
                        print(f"❌ {error_msg}")
                        return {
                            'success': False,
                            'error': error_msg
                        }
                else:
                    # S3 not configured - fail if configuration is too large
                    if config_size > 50000:  # 50KB threshold (safe limit for DynamoDB)
                        error_msg = (
                            f"Agent configuration is too large ({config_size} bytes) to store in DynamoDB. "
                            f"S3 storage is REQUIRED for agent configurations. "
                            f"Set WORKFLOW_STORAGE_BUCKET environment variable."
                        )
                        print(f"❌ {error_msg}")
                        return {
                            'success': False,
                            'error': error_msg
                        }
                    # Only allow inline storage for very small configurations
                    print(f"⚠️ S3 not configured, storing small agent configuration inline ({config_size} bytes)")
                    configuration = self._convert_floats_to_decimals(configuration)
            
            item = {
                'id': agent_id,
                'user_id': user_id,
                'name': agent_data.get('name', 'Untitled Agent'),
                'description': agent_data.get('description', ''),
                'status': agent_data.get('status', 'draft'),
                'configuration': configuration,
                'configuration_s3_key': configuration_s3_key,
                'workflow_count': 0,
                'last_used_in_workflow': '',
                'created_at': timestamp,
                'updated_at': timestamp,
                'version': agent_data.get('version', '1.0.0')
            }
            
            converted_item = self._convert_floats_to_decimals(item)
            self.agents_table.put_item(Item=converted_item)
            
            print(f"✅ Created agent {agent_id} for user {user_id}")
            if configuration_s3_key:
                print(f"   Configuration stored in S3: {configuration_s3_key}")
            
            return {
                'success': True,
                'agent_id': agent_id,
                'data': item
            }
        except Exception as e:
            print(f"Error creating agent: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_agent(self, agent_id: str, user_id: str, agent_data: Dict) -> Dict:
        """
        Update an existing agent.
        Configurations are always stored in S3 to maintain consistency.
        """
        try:
            timestamp = datetime.now(timezone.utc).isoformat()
            
            # Build update expression
            update_parts = []
            attr_values = {}
            attr_names = {}
            
            if 'name' in agent_data:
                update_parts.append('#name = :name')
                attr_names['#name'] = 'name'
                attr_values[':name'] = agent_data['name']
            
            if 'description' in agent_data:
                update_parts.append('description = :desc')
                attr_values[':desc'] = agent_data['description']
            
            if 'status' in agent_data:
                update_parts.append('#status = :status')
                attr_names['#status'] = 'status'
                attr_values[':status'] = agent_data['status']
            
            if 'configuration' in agent_data:
                configuration = agent_data['configuration']
                configuration_s3_key = None
                
                if configuration:
                    config_size = len(json.dumps(configuration, default=str))
                    
                    if self.storage:
                        # Always store in S3 when configured
                        configuration_s3_key = self._store_blob(user_id, agent_id, 'agent-configuration', configuration)
                        if configuration_s3_key:
                            print(f"✅ Updated agent configuration in S3 ({config_size} bytes): {configuration_s3_key}")
                            configuration = {}  # Store empty dict in DynamoDB, reference in S3
                        else:
                            # S3 configured but storage failed
                            error_msg = f"Failed to store agent configuration in S3 for agent {agent_id}"
                            print(f"❌ {error_msg}")
                            return {
                                'success': False,
                                'error': error_msg
                            }
                    else:
                        # S3 not configured - fail if configuration is too large
                        if config_size > 50000:  # 50KB threshold (safe limit for DynamoDB)
                            error_msg = (
                                f"Agent configuration is too large ({config_size} bytes) to store in DynamoDB. "
                                f"S3 storage is REQUIRED for agent configurations. "
                                f"Set WORKFLOW_STORAGE_BUCKET environment variable."
                            )
                            print(f"❌ {error_msg}")
                            return {
                                'success': False,
                                'error': error_msg
                            }
                        # Only allow inline storage for very small configurations
                        print(f"⚠️ S3 not configured, storing small agent configuration inline ({config_size} bytes)")
                        configuration = self._convert_floats_to_decimals(configuration)
                
                update_parts.append('configuration = :config')
                attr_values[':config'] = self._convert_floats_to_decimals(configuration)
                
                if configuration_s3_key:
                    update_parts.append('configuration_s3_key = :config_key')
                    attr_values[':config_key'] = configuration_s3_key
            
            update_parts.append('updated_at = :updated')
            attr_values[':updated'] = timestamp
            
            update_expression = 'SET ' + ', '.join(update_parts)
            
            update_kwargs = {
                'Key': {'id': agent_id, 'user_id': user_id},
                'UpdateExpression': update_expression,
                'ExpressionAttributeValues': attr_values
            }
            
            if attr_names:
                update_kwargs['ExpressionAttributeNames'] = attr_names
            
            self.agents_table.update_item(**update_kwargs)
            
            print(f"✅ Updated agent {agent_id}")
            if configuration_s3_key:
                print(f"   Configuration stored in S3: {configuration_s3_key}")
            
            return {
                'success': True,
                'agent_id': agent_id
            }
        except Exception as e:
            print(f"Error updating agent: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def delete_agent(self, agent_id: str, user_id: str, force: bool = False) -> Dict:
        """
        Delete an agent. Checks for workflow dependencies unless force=True.
        """
        try:
            # Check if agent is used in any workflows
            if not force:
                workflows = self.get_agent_workflows(agent_id)
                if workflows:
                    return {
                        'success': False,
                        'error': f'Agent is used in {len(workflows)} workflow(s). Use force=True to delete anyway.',
                        'workflow_count': len(workflows)
                    }
            
            # Get agent to check for S3 configuration
            agent = self.get_agent_by_id(agent_id, user_id)
            if agent and agent.get('configuration_s3_key'):
                self._delete_blob(agent['configuration_s3_key'])
            
            # Delete agent
            self.agents_table.delete_item(
                Key={'id': agent_id, 'user_id': user_id}
            )
            
            print(f"✅ Deleted agent {agent_id}")
            
            return {
                'success': True,
                'agent_id': agent_id
            }
        except Exception as e:
            print(f"Error deleting agent: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def _ensure_stats_table_exists(self):
        """Create the user stats table if it doesn't exist"""
        try:
            # Check if table exists
            self.stats_table.load()
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                self._create_stats_table()
            else:
                raise e

    def _create_stats_table(self):
        """Create the user stats table"""
        try:
            table = self.dynamodb.create_table(
                TableName=self.stats_table_name,
                KeySchema=[
                    {
                        'AttributeName': 'user_id',
                        'KeyType': 'HASH'  # Partition key
                    },
                    {
                        'AttributeName': 'stat_type',
                        'KeyType': 'RANGE'  # Sort key
                    }
                ],
                AttributeDefinitions=[
                    {
                        'AttributeName': 'user_id',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'stat_type',
                        'AttributeType': 'S'
                    }
                ],
                BillingMode='PAY_PER_REQUEST'
            )
            
            # Wait for table to be created
            table.meta.client.get_waiter('table_exists').wait(TableName=self.stats_table_name)
            
        except ClientError as e:
            raise e
    
    def get_total_workflows(self) -> int:
        """Get total count of all workflows in the system"""
        try:
            response = self.table.scan(Select='COUNT')
            return response.get('Count', 0)
        except ClientError as e:
            print(f"❌ Error getting total workflows: {e}")
            return 0
    
    def get_total_agents(self) -> int:
        """Get total count of all agents in the system"""
        try:
            response = self.agents_table.scan(Select='COUNT')
            return response.get('Count', 0)
        except ClientError as e:
            print(f"❌ Error getting total agents: {e}")
            return 0
    
    def get_published_workflows_count(self) -> int:
        """Get count of published workflows"""
        try:
            response = self.table.scan(
                FilterExpression='#status = :status',
                ExpressionAttributeNames={'#status': 'status'},
                ExpressionAttributeValues={':status': 'published'},
                Select='COUNT'
            )
            return response.get('Count', 0)
        except ClientError as e:
            print(f"❌ Error getting published workflows: {e}")
            return 0
    
    def get_published_agents_count(self) -> int:
        """Get count of published agents"""
        try:
            response = self.agents_table.scan(
                FilterExpression='#status = :status',
                ExpressionAttributeNames={'#status': 'status'},
                ExpressionAttributeValues={':status': 'published'},
                Select='COUNT'
            )
            return response.get('Count', 0)
        except ClientError as e:
            print(f"❌ Error getting published agents: {e}")
            return 0 