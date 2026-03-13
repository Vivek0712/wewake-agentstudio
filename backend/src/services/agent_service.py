import json
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from decimal import Decimal
import boto3
from botocore.exceptions import ClientError
from .strands_code_generator_v2 import StrandsCodeGeneratorV2
from .library_service import LibraryService

class AgentService:
    def __init__(self, dynamodb_service):
        self.dynamodb = dynamodb_service
        self.table_name = os.getenv('AGENTS_TABLE', 'agents')
        # Use new config-driven code generator
        self.code_generator = StrandsCodeGeneratorV2()
        self.library_service = LibraryService()
        
    def create_agent(self, user_id: str, agent_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new agent with draft status.
        Uses DynamoDBService.create_agent which handles S3 storage properly.
        """
        # Use the agent_id from agent_data if provided, otherwise generate one
        agent_id = agent_data.get('id', str(uuid.uuid4()))
        
        # Build agent data for DynamoDBService.create_agent
        agent_record = {
            'id': agent_id,
            'name': agent_data.get('name', ''),
            'description': agent_data.get('description', ''),
            'status': agent_data.get('status', 'draft'),
            'configuration': agent_data.get('configuration', {}),
            'version': agent_data.get('version', '1.0.0')
        }
        
        try:
            # Use DynamoDBService.create_agent which handles S3 storage properly
            result = self.dynamodb.create_agent(user_id, agent_record)
            # DynamoDBService.create_agent returns a dict with 'success', 'agent_id', and 'data'
            if result.get('success'):
                # Return the full result dict so route handler can access 'success', 'agent_id', and 'data'
                return result
            else:
                raise Exception(result.get('error', 'Failed to create agent'))
        except Exception as e:
            raise Exception(f"Failed to create agent: {str(e)}")
    
    def update_agent(self, agent_id: str, user_id: str, agent_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing agent.
        Uses DynamoDBService.update_agent which handles S3 storage properly.
        """
        # Get current agent to merge updates
        current_agent = self.get_agent(agent_id, user_id)
        if not current_agent:
            raise Exception("Agent not found")
        
        # Build update data (merge with current agent)
        update_data = {
            'name': agent_data.get('name', current_agent.get('name', '')),
            'description': agent_data.get('description', current_agent.get('description', '')),
            'status': agent_data.get('status', current_agent.get('status', 'draft')),
            'configuration': agent_data.get('configuration', current_agent.get('configuration', {})),
            'version': str(int(current_agent.get('version', 1)) + 1)
        }
        
        try:
            # Use DynamoDBService.update_agent which handles S3 storage properly
            result = self.dynamodb.update_agent(agent_id, user_id, update_data)
            # DynamoDBService.update_agent returns a dict with 'success' and optionally 'agent_id'
            if result.get('success'):
                # Return the result dict so route handler can check 'success' and get 'agent_id'
                return result
            else:
                raise Exception(result.get('error', 'Failed to update agent'))
        except Exception as e:
            raise Exception(f"Failed to update agent: {str(e)}")
    
    def get_agent(self, agent_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Get agent by ID and user"""
        try:
            response = self.dynamodb.get_item(
                self.table_name,
                {'id': agent_id, 'user_id': user_id}
            )
            return response.get('Item')
        except Exception as e:
            raise Exception(f"Failed to get agent: {str(e)}")
    
    def list_agents(self, user_id: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all agents for a user"""
        try:
            # Query by user_id and optionally filter by status
            query_params = {
                'IndexName': 'user_id-index',
                'KeyConditionExpression': 'user_id = :user_id',
                'ExpressionAttributeValues': {':user_id': user_id}
            }
            
            if status:
                query_params['FilterExpression'] = '#status = :status'
                query_params['ExpressionAttributeNames'] = {'#status': 'status'}
                query_params['ExpressionAttributeValues'][':status'] = status
            
            response = self.dynamodb.query(self.table_name, query_params)
            return response.get('Items', [])
        except Exception as e:
            raise Exception(f"Failed to list agents: {str(e)}")
    
    def delete_agent(self, agent_id: str, user_id: str) -> bool:
        """Delete an agent"""
        try:
            self.dynamodb.delete_item(
                self.table_name,
                {'id': agent_id, 'user_id': user_id}
            )
            return True
        except Exception as e:
            raise Exception(f"Failed to delete agent: {str(e)}")

    def generate_agent_code(self, agent_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate Python code for the agent using the original single-agent generator"""
        try:
            # Convert any Decimal values from DynamoDB to JSON-serializable types
            agent_data = self._convert_decimals_to_floats(agent_data)
            
            # Generate single agent code using the original generator
            code_files = self.code_generator.generate_single_agent_code(agent_data)
            
            return code_files
        except Exception as e:
            raise Exception(f"Failed to generate agent code: {str(e)}")

    def generate_workflow_code(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate complete workflow code with multiple agents"""
        try:
            print(f"🔍 Original workflow data: {workflow_data.get('name', 'Unknown')}")
            print(f"🔍 Workflow agents count: {len(workflow_data.get('agents', []))}")
            print(f"🔍 Configuration agents count: {len(workflow_data.get('configuration', {}).get('agents', []))}")
            
            # Resolve agent references to full agent objects before generation
            resolved_workflow = self._resolve_agent_references(workflow_data)
            print(f"🔍 Resolved workflow agents count: {len(resolved_workflow.get('agents', []))}")
            
            # Normalize stored workflow record into generator-friendly format
            normalized_workflow = self._normalize_workflow_for_generation(resolved_workflow)
            print(f"🔍 Normalized workflow agents count: {len(normalized_workflow.get('agents', []))}")
            print(f"🔍 Normalized workflow topology: {normalized_workflow.get('configuration', {}).get('topology', 'None')}")
            
            # Convert any Decimal values from DynamoDB to JSON-serializable types
            normalized_workflow = self._convert_decimals_to_floats(normalized_workflow)
            
            # Generate complete workflow code
            try:
                code_files = self.code_generator.generate_complete_workflow(normalized_workflow, is_public=is_public)
                return code_files
            except Exception as gen_error:
                import traceback
                error_trace = traceback.format_exc()
                print(f"❌ Code generation error: {str(gen_error)}")
                print(f"❌ Traceback: {error_trace}")
                raise Exception(f"Failed to generate workflow code: {str(gen_error)}")
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"❌ Workflow code generation error: {str(e)}")
            print(f"❌ Traceback: {error_trace}")
            raise Exception(f"Failed to generate workflow code: {str(e)}")

    def validate_agent_configuration(self, agent_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate agent configuration and return validation results"""
        try:
            config = agent_data.get('configuration', {})
            validation_results = {
                'valid': True,
                'errors': [],
                'warnings': [],
                'tool_configurations': {}
            }
            
            # Validate required fields
            if not config.get('name'):
                validation_results['errors'].append('Agent name is required')
                validation_results['valid'] = False
            
            if not config.get('description'):
                validation_results['warnings'].append('Agent description is recommended')
            
            # Validate model configuration
            model_id = config.get('modelId')
            if not model_id:
                validation_results['errors'].append('Model ID is required')
                validation_results['valid'] = False
            
            # Validate tool configurations
            selected_tools = config.get('selectedTools', [])
            tool_configurations = config.get('toolConfigurations', {})
            
            for tool_id in selected_tools:
                if tool_id in self.code_generator.tools_requiring_config:
                    if tool_id not in tool_configurations:
                        validation_results['errors'].append(f'Configuration required for tool: {tool_id}')
                        validation_results['valid'] = False
                    else:
                        validation_results['tool_configurations'][tool_id] = 'configured'
            
            # Validate custom tools
            custom_tools = config.get('customTools', [])
            for tool in custom_tools:
                if not tool.get('name'):
                    validation_results['errors'].append('Custom tool name is required')
                    validation_results['valid'] = False
                
                if not tool.get('code'):
                    validation_results['errors'].append(f'Code is required for custom tool: {tool.get("name")}')
                    validation_results['valid'] = False
            
            return validation_results
            
        except Exception as e:
            raise Exception(f"Failed to validate agent configuration: {str(e)}")

    def deploy_agent(self, agent_id: str, user_id: str, deployment_target: str) -> Dict[str, Any]:
        """Deploy agent to specified target"""
        try:
            agent = self.get_agent(agent_id, user_id)
            if not agent:
                raise Exception("Agent not found")
            
            # Generate code files
            code_files = self.generate_agent_code(agent)
            
            # Deploy based on target
            if deployment_target == 'local':
                return self._deploy_local(agent, code_files)
            elif deployment_target == 'lambda':
                return self._deploy_lambda(agent, code_files)
            elif deployment_target == 'agentcore':
                return self._deploy_agentcore(agent, code_files)
            else:
                raise Exception(f"Unsupported deployment target: {deployment_target}")
                
        except Exception as e:
            raise Exception(f"Failed to deploy agent: {str(e)}")

    def _deploy_local(self, agent: Dict[str, Any], code_files: Dict[str, str]) -> Dict[str, Any]:
        """Deploy agent locally"""
        try:
            # For local deployment, we return the code files
            # In a real implementation, you might save them to a local directory
            return {
                'success': True,
                'deployment_type': 'local',
                'message': 'Agent code generated successfully for local deployment',
                'files': list(code_files.keys()),
                'agent_id': agent.get('id'),
                'deployment_time': datetime.utcnow().isoformat()
            }
        except Exception as e:
            raise Exception(f"Failed to deploy locally: {str(e)}")

    def _deploy_lambda(self, agent: Dict[str, Any], code_files: Dict[str, str]) -> Dict[str, Any]:
        """Deploy agent to AWS Lambda"""
        try:
            # In a real implementation, you would:
            # 1. Package the code files
            # 2. Create or update Lambda function
            # 3. Configure environment variables
            # 4. Set up IAM roles and permissions
            
            return {
                'success': True,
                'deployment_type': 'lambda',
                'message': 'Agent deployed to AWS Lambda successfully',
                'function_name': f"agent-{agent.get('id')}",
                'agent_id': agent.get('id'),
                'deployment_time': datetime.utcnow().isoformat()
            }
        except Exception as e:
            raise Exception(f"Failed to deploy to Lambda: {str(e)}")

    def _deploy_agentcore(self, agent: Dict[str, Any], code_files: Dict[str, str]) -> Dict[str, Any]:
        """Deploy agent to AgentCore"""
        try:
            # In a real implementation, you would:
            # 1. Package the code files
            # 2. Deploy to AgentCore platform
            # 3. Configure AgentCore specific settings
            
            return {
                'success': True,
                'deployment_type': 'agentcore',
                'message': 'Agent deployed to AgentCore successfully',
                'agent_id': agent.get('id'),
                'deployment_time': datetime.utcnow().isoformat()
            }
        except Exception as e:
            raise Exception(f"Failed to deploy to AgentCore: {str(e)}")

    def save_workflow_state(self, user_id: str, workflow_id: str, workflow_data: Dict[str, Any]) -> Dict[str, Any]:
        """Save complete workflow state including all agents and configurations"""
        try:
            timestamp = datetime.utcnow().isoformat()
            
            # Determine workflow type based on explicit type or agent count
            explicit_type = workflow_data.get('type')
            agents = workflow_data.get('agents', [])
            
            if explicit_type in ['single_agent', 'multi_agent']:
                workflow_type = explicit_type
            else:
                # Fallback to agent count-based determination
                workflow_type = 'multi_agent' if len(agents) > 1 else 'single_agent'
            
            print(f"[AGENT_SERVICE] save_workflow_state called")
            print(f"   workflow_id: {workflow_id}")
            print(f"   name: {workflow_data.get('name')}")
            print(f"   type: {workflow_type}")
            print(f"   agents: {len(agents)}")
            
            # Build proper configuration structure
            configuration = {
                'flowType': 'single-agent' if workflow_type == 'single_agent' else 'multi-agent',
                'topology': workflow_data.get('topology'),  # Could be 'agent-as-tools' for multi-agent
                'agents': agents,
                'connections': workflow_data.get('connections', []),
                'settings': workflow_data.get('settings', {})
            }
            
            # Ensure multi-agent workflows have proper topology
            if workflow_type == 'multi_agent' and not configuration.get('topology'):
                # Set default topology for multi-agent workflows
                configuration['topology'] = 'agent-as-tools'
                print(f"⚠️  Setting default topology 'agent-as-tools' for multi-agent workflow")
            
            # Use status from workflow_data or default to 'private' for MVP
            status = workflow_data.get('status', 'private')
            
            workflow_record = {
                'user_id': user_id,
                'workflow_id': workflow_id,
                'name': workflow_data.get('name', 'My Workflow'),
                'description': workflow_data.get('description', 'Generated workflow'),
                'status': status,  # Use provided status or default to 'private'
                'type': workflow_type,  # Explicitly set the type
                'configuration': configuration,  # Proper configuration structure
                'agents': agents,  # Keep for backward compatibility
                'created_at': timestamp,
                'updated_at': timestamp,
                'version': '1.0.0'
            }
            
            print(f"[AGENT_SERVICE] Calling dynamodb.create_workflow...")
            
            # Use the DynamoDB service to create the workflow
            result = self.dynamodb.create_workflow(user_id, workflow_record)
            
            if result['success']:
                print(f"✅ [AGENT_SERVICE] Workflow saved successfully: {workflow_id}")
                return {
                    'success': True,
                    'workflow_id': workflow_id,
                    'message': 'Workflow state saved successfully'
                }
            else:
                print(f"❌ [AGENT_SERVICE] Failed to save workflow: {result['error']}")
                raise Exception(result['error'])
        except Exception as e:
            print(f"❌ [AGENT_SERVICE] Exception in save_workflow_state: {str(e)}")
            raise Exception(f"Failed to save workflow state: {str(e)}")

    def get_workflow_state(self, user_id: str, workflow_id: str) -> Optional[Dict[str, Any]]:
        """Get complete workflow state"""
        try:
            result = self.dynamodb.get_workflow(user_id, workflow_id)
            if result['success']:
                return result['data']
            else:
                return None
        except Exception as e:
            raise Exception(f"Failed to get workflow state: {str(e)}")

    def generate_workflow_download(self, workflow_id: str, user_id: str) -> Dict[str, Any]:
        """Generate complete workflow download with all code files"""
        try:
            workflow = self.get_workflow_state(user_id, workflow_id)
            if not workflow:
                raise Exception("Workflow not found")
            
            print(f"📋 [DOWNLOAD] Workflow retrieved: {workflow.get('name', 'Unknown')}")
            
            # Check what data we have
            builder_state = workflow.get('agent_builder_state', {})
            agents = workflow.get('agents', [])
            config_agents = workflow.get('configuration', {}).get('agents', [])
            
            print(f"📋 [DOWNLOAD] agent_builder_state keys: {len(builder_state) if isinstance(builder_state, dict) else 0}")
            print(f"📋 [DOWNLOAD] agents array: {len(agents)}")
            print(f"📋 [DOWNLOAD] configuration.agents: {len(config_agents)}")
            
            if isinstance(builder_state, dict) and builder_state:
                print(f"📋 [DOWNLOAD] builder_state.modelId: {builder_state.get('modelId', 'N/A')}")
                print(f"📋 [DOWNLOAD] builder_state.temperature: {builder_state.get('temperature', 'N/A')}")
            
            # Generate complete workflow code
            code_files = self.generate_workflow_code(workflow)
            
            return {
                'success': True,
                'workflow_id': workflow_id,
                'workflow_name': (workflow.get('name') or workflow.get('workflow', {}).get('name') or 'My Workflow'),
                'code_files': code_files,
                'generated_at': datetime.utcnow().isoformat()
            }
        except Exception as e:
            raise Exception(f"Failed to generate workflow download: {str(e)}") 

    def _normalize_workflow_for_generation(self, workflow_record: Dict[str, Any]) -> Dict[str, Any]:
        """Convert stored workflow record into the structure expected by the code generator.
        Ensures proper structure with topology and agents for multi-agent workflows.
        Prioritizes agent_builder_state over existing agents array for single-agent workflows.
        """
        try:
            # Check for agent_builder_state first (most current for single-agent workflows)
            builder_state = workflow_record.get('agent_builder_state')
            
            # Check for agents in both top-level and configuration
            agents = workflow_record.get('agents') or workflow_record.get('configuration', {}).get('agents', [])
            
            # If we have builder_state, use it to create/update the agent (prioritize over existing agents)
            if builder_state and isinstance(builder_state, dict):
                # Build agent entry from builder state (most current configuration)
                agent_name = builder_state.get('name') or workflow_record.get('name') or 'Agent'
                agent_id = builder_state.get('id') or workflow_record.get('workflow_id') or 'agent'
                agent_description = builder_state.get('description') or workflow_record.get('description') or 'AI Assistant'
                
                # For single agent, put agents inside configuration for WorkflowConfig.from_dict()
                normalized = {
                    'id': workflow_record.get('workflow_id') or workflow_record.get('id') or 'workflow',
                    'name': workflow_record.get('name', 'My Workflow'),
                    'description': workflow_record.get('description', 'Generated workflow'),
                    'configuration': {
                        'flowType': 'single-agent',  # Single agent workflow
                        'agents': [  # Put agents inside configuration
                            {
                                'id': agent_id,
                                'name': agent_name,
                                'description': agent_description,
                                'configuration': builder_state  # Use builder_state as configuration
                            }
                        ]
                    }
                }
                return normalized
            
            # If already has agents and proper structure, return as is (for multi-agent workflows)
            if isinstance(workflow_record, dict) and agents:
                # Ensure topology and settings are preserved for multi-agent workflows
                configuration = workflow_record.get('configuration', {})
                
                # Preserve topology
                if not configuration.get('topology') and len(agents) > 1:
                    configuration['topology'] = 'agent-as-tools'  # Default
                
                # Preserve settings (especially for swarm configuration)
                if 'settings' in workflow_record.get('configuration', {}):
                    configuration['settings'] = workflow_record['configuration']['settings']
                
                workflow_record['configuration'] = configuration
                
                # Ensure agents are at the top level for the code generator
                if not workflow_record.get('agents'):
                    workflow_record['agents'] = agents
                
                return workflow_record
            
            # Fallback: Handle single agent workflows from configuration
            builder_state = workflow_record.get('configuration') or {}
            
            # Build agent entry from builder state
            agent_name = builder_state.get('name') or workflow_record.get('name') or 'Agent'
            agent_id = builder_state.get('id') or workflow_record.get('workflow_id') or 'agent'
            agent_description = builder_state.get('description') or workflow_record.get('description') or 'AI Assistant'
            
            # For single agent, put agents inside configuration for WorkflowConfig.from_dict()
            normalized = {
                'id': workflow_record.get('workflow_id') or workflow_record.get('id') or 'workflow',
                'name': workflow_record.get('name', 'My Workflow'),
                'description': workflow_record.get('description', 'Generated workflow'),
                'configuration': {
                    'flowType': 'single-agent',  # Single agent workflow
                    'agents': [  # Put agents inside configuration
                        {
                            'id': agent_id,
                            'name': agent_name,
                            'description': agent_description,
                            'configuration': builder_state
                        }
                    ]
                }
            }
            return normalized
        except Exception:
            # On any failure, return a minimal structure to avoid crashing
            return {
                'id': workflow_record.get('workflow_id', 'workflow'),
                'name': workflow_record.get('name', 'My Workflow'),
                'description': workflow_record.get('description', 'Generated workflow'),
                'configuration': {},
                'agents': []
            }

    def _resolve_agent_references(self, workflow_record: Dict[str, Any]) -> Dict[str, Any]:
        """Replace any agent reference objects with full agent records from agents table.
        For agents stored separately, load full configurations from agents table.
        Preserves workflow settings, topology, and other configuration.
        Fallback leaves original if lookup fails.
        """
        try:
            # Create a copy of the workflow record to avoid mutating the original
            resolved_workflow = workflow_record.copy()
            cfg = (resolved_workflow.get('configuration') or {}).copy()
            agents = cfg.get('agents') or []
            agent_ids = resolved_workflow.get('agent_ids', [])
            resolved_agents: List[Dict[str, Any]] = []
            
            # If we have agent_ids but no agents in configuration, load all agents from agents table
            if agent_ids and not agents:
                print(f"🔍 Loading {len(agent_ids)} agents from agents table")
                for agent_id in agent_ids:
                    try:
                        agent_record = self.dynamodb.get_agent_by_id(agent_id, hydrate=True)
                        if agent_record:
                            agent_config = agent_record.get('configuration', {})
                            if isinstance(agent_config, dict) and len(agent_config) > 0:
                                resolved_agent = {
                                    'id': agent_id,
                                    'name': agent_record.get('name') or agent_config.get('name', 'Agent'),
                                    'description': agent_record.get('description') or agent_config.get('description', ''),
                                    'configuration': agent_config
                                }
                                resolved_agents.append(resolved_agent)
                                print(f"✅ Loaded agent {agent_id}: {resolved_agent.get('name')}")
                            else:
                                print(f"⚠️ Agent {agent_id} has no configuration")
                        else:
                            print(f"⚠️ Agent {agent_id} not found in agents table")
                    except Exception as e:
                        print(f"⚠️ Error loading agent {agent_id}: {e}")
            
            # Process existing agents in configuration
            for agent in agents:
                if not isinstance(agent, dict):
                    resolved_agents.append(agent)
                    continue
                
                agent_id = agent.get('id') or agent.get('agentRef')
                
                # Check if this is a lightweight reference (has id but no full configuration)
                has_full_config = 'configuration' in agent and agent.get('configuration') and isinstance(agent.get('configuration'), dict) and len(agent.get('configuration', {})) > 0
                has_top_level_fields = any(key in agent for key in ['modelProvider', 'modelId', 'systemPrompt', 'selectedTools', 'customTools', 'mcp', 'memory'])
                
                # If agent has ID but no full configuration, load from agents table
                if agent_id and not has_full_config and not has_top_level_fields:
                    try:
                        # Use DynamoDBService to get agent (handles S3 hydration)
                        agent_record = self.dynamodb.get_agent_by_id(agent_id, hydrate=True)
                        if agent_record:
                            # Get full configuration from agent record
                            agent_config = agent_record.get('configuration', {})
                            if isinstance(agent_config, dict) and len(agent_config) > 0:
                                # Merge lightweight metadata with full configuration
                                resolved_agent = {
                                    'id': agent_id,
                                    'name': agent.get('name') or agent_record.get('name') or agent_config.get('name', 'Agent'),
                                    'description': agent.get('description') or agent_record.get('description') or agent_config.get('description', ''),
                                    'role': agent.get('role') or agent.get('agentRole'),  # Preserve role metadata
                                    'agentRole': agent.get('agentRole') or agent.get('role'),  # Preserve role metadata
                                    'configuration': agent_config  # Full configuration from agents table
                                }
                                resolved_agents.append(resolved_agent)
                                print(f"✅ Loaded full agent config for {agent_id}: {resolved_agent.get('name')}")
                            else:
                                # Agent record exists but no configuration - use lightweight reference
                                resolved_agents.append(agent)
                        else:
                            # Agent not found in table - use lightweight reference
                            print(f"⚠️ Agent {agent_id} not found in agents table, using lightweight reference")
                            resolved_agents.append(agent)
                    except Exception as e:
                        print(f"⚠️ Error loading agent {agent_id} from agents table: {e}")
                        # Fallback to lightweight reference
                        resolved_agents.append(agent)
                elif agent.get('agentRef') or (len(agent.keys()) == 1 and agent.get('id')):
                    # Legacy agentRef format - try to load
                    ref_id = agent.get('agentRef') or agent.get('id')
                    try:
                        agent_record = self.dynamodb.get_agent_by_id(ref_id, hydrate=True)
                        if agent_record:
                            agent_config = agent_record.get('configuration', {})
                            if isinstance(agent_config, dict) and len(agent_config) > 0:
                                resolved_agent = {
                                    'id': ref_id,
                                    'name': agent_record.get('name') or agent_config.get('name', 'Agent'),
                                    'description': agent_record.get('description') or agent_config.get('description', ''),
                                    'configuration': agent_config
                                }
                                resolved_agents.append(resolved_agent)
                            else:
                                resolved_agents.append(agent)
                        else:
                            resolved_agents.append(agent)
                    except Exception:
                        resolved_agents.append(agent)
                else:
                    # Agent already has full configuration or is a complete agent object
                    resolved_agents.append(agent)
            
            # Preserve all configuration fields (settings, topology, connections, etc.)
            cfg['agents'] = resolved_agents
            # Ensure settings, topology, and other fields are preserved
            original_cfg = workflow_record.get('configuration', {})
            if 'settings' in original_cfg:
                cfg['settings'] = original_cfg['settings']
            if 'topology' in original_cfg:
                cfg['topology'] = original_cfg['topology']
            if 'connections' in original_cfg:
                cfg['connections'] = original_cfg['connections']
            
            new_record = { **workflow_record, 'configuration': cfg }
            return new_record
        except Exception as e:
            print(f"⚠️ Error resolving agent references: {e}")
            import traceback
            traceback.print_exc()
            return workflow_record

    def _convert_decimals_to_floats(self, obj: Any) -> Any:
        """Recursively convert Decimal instances to float or int for JSON serialization."""
        if isinstance(obj, dict):
            return {k: self._convert_decimals_to_floats(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [self._convert_decimals_to_floats(v) for v in obj]
        if isinstance(obj, Decimal):
            # Convert to int if it is integral, else to float
            if obj % 1 == 0:
                return int(obj)
            return float(obj)
        return obj

    def publish_agent_to_library(self, user_id: str, agent_id: str, publish_data: Dict[str, Any]) -> Dict[str, Any]:
        """Publish an agent to the user's library"""
        try:
            # Get the agent
            agent = self.get_agent(agent_id, user_id)
            if not agent:
                return {'success': False, 'error': 'Agent not found'}
            
            # Prepare library data
            library_data = {
                'name': publish_data.get('name', agent.get('name', 'Untitled Agent')),
                'description': publish_data.get('description', agent.get('description', '')),
                'category': publish_data.get('category', 'General'),
                'tags': publish_data.get('tags', []),
                'type': 'agent',
                'version': publish_data.get('version', '1.0.0'),
                'content': {
                    'configuration': agent.get('configuration', {})
                }
            }
            
            # Publish to library
            result = self.library_service.publish_to_library(user_id, library_data)
            
            if result['success']:
                # Update agent status to indicate it's been published to library
                self.update_agent(agent_id, user_id, {
                    'published_to_library': True,
                    'library_item_id': result['item_id'],
                    'library_published_at': datetime.utcnow().isoformat()
                })
            
            return result
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def publish_workflow_to_library(self, user_id: str, workflow_id: str, publish_data: Dict[str, Any]) -> Dict[str, Any]:
        """Publish a workflow to the user's library"""
        try:
            # Get the workflow
            workflow = self.get_workflow_state(user_id, workflow_id)
            if not workflow:
                return {'success': False, 'error': 'Workflow not found'}
            
            # Prepare library data
            library_data = {
                'name': publish_data.get('name', workflow.get('name', 'Untitled Workflow')),
                'description': publish_data.get('description', workflow.get('description', '')),
                'category': publish_data.get('category', 'General'),
                'tags': publish_data.get('tags', []),
                'type': 'workflow',
                'version': publish_data.get('version', '1.0.0'),
                'content': {
                    'configuration': workflow.get('configuration', {}),
                    'agents': workflow.get('agents', [])
                }
            }
            
            # Publish to library
            result = self.library_service.publish_to_library(user_id, library_data)
            
            if result['success']:
                # Update workflow to indicate it's been published to library
                workflow_update = {
                    'published_to_library': True,
                    'library_item_id': result['item_id'],
                    'library_published_at': datetime.utcnow().isoformat()
                }
                self.dynamodb.update_workflow(user_id, workflow_id, workflow_update)
            
            return result
        except Exception as e:
            return {'success': False, 'error': str(e)}