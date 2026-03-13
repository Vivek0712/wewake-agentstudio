from flask import Blueprint, request, jsonify, send_file
from flask_cors import cross_origin
import json
import os
from datetime import datetime
from ...services.agent_service import AgentService
from ...services.dynamodb_service import DynamoDBService
import uuid
import io
import zipfile

# Initialize services
dynamodb_service = DynamoDBService()
agent_service = AgentService(dynamodb_service)

agent_bp = Blueprint('agent', __name__)
# Tools Library endpoints
@agent_bp.route('/library/tools', methods=['POST'])
@cross_origin()
def create_tool():
    """Create a tool in user's Library (private)"""
    try:
        data = request.get_json(silent=True) or {}
        user_id = request.args.get('user_id', 'anonymous')
        ddb = dynamodb_service
        item = {
            'id': data.get('id') or str(uuid.uuid4()),
            'user_id': user_id,
            'name': data.get('name', ''),
            'description': data.get('description', ''),
            'status': data.get('status', 'private'),
            'configuration': data.get('configuration', {}),
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat(),
            'version': 1
        }
        ddb.put_item(ddb.tools_table_name, item)
        return jsonify({'success': True, 'tool': item}), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@agent_bp.route('/library/tools', methods=['GET'])
@cross_origin()
def list_tools():
    """List user's Library tools"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        ddb = dynamodb_service
        resp = ddb.query(ddb.tools_table_name, {
            'IndexName': 'user_id-index',
            'KeyConditionExpression': 'user_id = :uid',
            'ExpressionAttributeValues': {':uid': user_id}
        })
        return jsonify({'success': True, 'tools': resp.get('Items', [])}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@agent_bp.route('/agents', methods=['POST'])
@cross_origin()
def create_agent():
    """Create a new agent with draft status"""
    try:
        data = request.get_json()
        
        # Extract user ID from token
        user_id = request.args.get('user_id', 'anonymous')
        
        # Create agent with draft status
        agent_data = {
            'id': data.get('id'),  # Allow client to provide agent ID
            'name': data.get('name', ''),
            'description': data.get('description', ''),
            'lastSavedStep': data.get('lastSavedStep', 0),
            'configuration': data.get('configuration', {}),
            'status': data.get('status', 'draft')
        }
        
        try:
            result = agent_service.create_agent(user_id, agent_data)
            
            # AgentService.create_agent returns the result dict from DynamoDBService
            # which has 'success', 'agent_id', and 'data' keys
            if not result.get('success'):
                return jsonify({
                    'success': False,
                    'message': result.get('error', 'Failed to create agent')
                }), 400
            
            # Extract agent data from result
            agent_data_result = result.get('data', {})
            agent_id = result.get('agent_id') or agent_data_result.get('id')
            
            return jsonify({
                'success': True,
                'message': 'Agent created successfully',
                'agent': {
                    'id': agent_id,
                    **agent_data_result
                }
            }), 201
        except Exception as e:
            import traceback
            traceback.print_exc()
            return jsonify({
                'success': False,
                'message': str(e)
            }), 400
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents/<agent_id>', methods=['PUT'])
@cross_origin()
def update_agent( agent_id):
    """Update an existing agent"""
    try:
        data = request.get_json()
        user_id = request.args.get('user_id', 'anonymous')
        
        # Update agent configuration
        agent_data = {
            'name': data.get('name', ''),
            'description': data.get('description', ''),
            'lastSavedStep': data.get('lastSavedStep', 0),
            'configuration': data.get('configuration', {}),
            'status': data.get('status', 'draft')
        }
        
        try:
            result = agent_service.update_agent(agent_id, user_id, agent_data)
            
            # AgentService.update_agent returns the result dict from DynamoDBService
            # which has 'success' and optionally 'agent_id' keys
            if not result.get('success'):
                return jsonify({
                    'success': False,
                    'message': result.get('error', 'Failed to update agent')
                }), 404
            
            # Get the updated agent to return full data
            updated_agent = agent_service.get_agent(agent_id, user_id)
            if not updated_agent:
                return jsonify({
                    'success': False,
                    'message': 'Agent not found after update'
                }), 404
            
            return jsonify({
                'success': True,
                'message': 'Agent updated successfully',
                'agent': updated_agent
            }), 200
        except Exception as e:
            import traceback
            traceback.print_exc()
            return jsonify({
                'success': False,
                'message': str(e)
            }), 400
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents/<agent_id>', methods=['GET'])
@cross_origin()
def get_agent( agent_id):
    """Get agent by ID"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        agent = agent_service.get_agent(agent_id, user_id)
        
        if not agent:
            return jsonify({
                'success': False,
                'message': 'Agent not found'
            }), 404
        
        return jsonify({
            'success': True,
            'agent': agent
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents', methods=['GET'])
@cross_origin()
def list_agents():
    """List all agents for the current user"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        status = request.args.get('status')
        
        agents = agent_service.list_agents(user_id, status)
        
        return jsonify({
            'success': True,
            'agents': agents
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents/<agent_id>', methods=['DELETE'])
@cross_origin()
def delete_agent( agent_id):
    """Delete an agent"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        success = agent_service.delete_agent(agent_id, user_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Agent deleted successfully'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to delete agent'
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents/<agent_id>/validate', methods=['POST'])
@cross_origin()
def validate_agent( agent_id):
    """Validate agent configuration"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        agent = agent_service.get_agent(agent_id, user_id)
        
        if not agent:
            return jsonify({
                'success': False,
                'message': 'Agent not found'
            }), 404
        
        # Validate configuration
        validation_result = agent_service.validate_agent_configuration(agent['configuration'])
        
        return jsonify({
            'success': True,
            'validation': validation_result
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents/<agent_id>/generate-code', methods=['POST'])
@cross_origin()
def generate_agent_code( agent_id):
    """Generate code files for the agent"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        agent = agent_service.get_agent(agent_id, user_id)
        
        if not agent:
            return jsonify({
                'success': False,
                'message': 'Agent not found'
            }), 404
        
        # Generate code files
        code_files = agent_service.generate_agent_code(agent)
        
        return jsonify({
            'success': True,
            'code_files': code_files
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents/<agent_id>/deploy', methods=['POST'])
@cross_origin()
def deploy_agent( agent_id):
    """Deploy agent to specified target"""
    try:
        data = request.get_json()
        deployment_target = data.get('deployment_target', 'local')
        user_id = request.args.get('user_id', 'anonymous')
        
        # Deploy agent
        deployment_result = agent_service.deploy_agent(agent_id, user_id, deployment_target)
        
        return jsonify({
            'success': True,
            'deployment': deployment_result
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents/save-draft', methods=['POST'])
@cross_origin()
def save_draft():
    """Save agent as draft during builder process"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'success': True}), 200
    
    try:
        data = request.get_json()
        user_id = request.args.get('user_id', 'anonymous')
        
        workflow_id = data.get('workflowId')
        builder_state = data.get('builderState', {})
        
        if not workflow_id:
            return jsonify({
                'success': False,
                'message': 'workflowId is required'
            }), 400
        
        # Save builder state to workflow
        result = dynamodb_service.save_agent_builder_state(user_id, workflow_id, builder_state)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Draft saved successfully',
                'workflow_id': workflow_id
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': result['error']
            }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents/<workflow_id>/builder-state', methods=['GET'])
@cross_origin()
def get_builder_state( workflow_id):
    """Get agent builder state for resuming workflow"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        
        # First try to get builder state from workflow
        result = dynamodb_service.get_agent_builder_state(user_id, workflow_id)
        
        print(f"📥 DynamoDB result: {result}")
        
        if result['success']:
            return jsonify({
                'success': True,
                'builder_state': result.get('data', {})
            }), 200
        else:
            # If workflow not found, try to check if this is an agent ID being passed as workflow ID
            # In this case, return empty builder state to allow new agent creation
            print(f"❌ Workflow not found, checking if this might be for a new agent...")
            
            # Check if there's an agent with this ID (this might be a legacy case)
            try:
                agent = agent_service.get_agent(workflow_id, user_id)
                if agent:
                    print(f"📋 Found agent with ID {workflow_id}, converting to builder state")
                    # Convert agent configuration to builder state format
                    builder_state = agent.get('configuration', {})
                    return jsonify({
                        'success': True,
                        'builder_state': builder_state
                    }), 200
            except Exception as agent_error:
                print(f"⚠️ Agent lookup failed: {agent_error}")
            
            # If no agent found either, return empty builder state for new creation
            print(f"🆕 No existing data found, returning empty builder state")
            return jsonify({
                'success': True,
                'builder_state': {}
            }), 200
            
    except Exception as e:
        print(f"💥 Exception in get_builder_state: {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents/<workflow_id>/builder-state', methods=['PUT'])
@cross_origin()
def update_builder_state( workflow_id):
    """Update agent builder state"""
    try:
        data = request.get_json()
        user_id = request.args.get('user_id', 'anonymous')
        builder_state = data.get('builderState', {})
        
        # Update builder state
        result = dynamodb_service.save_agent_builder_state(user_id, workflow_id, builder_state)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Builder state updated successfully'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': result['error']
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents/<agent_id>/complete', methods=['POST'])
@cross_origin()
def complete_agent( agent_id):
    """Complete agent configuration and mark as ready"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        agent = agent_service.get_agent(agent_id, user_id)
        
        if not agent:
            return jsonify({
                'success': False,
                'message': 'Agent not found'
            }), 404
        
        # Validate configuration before completing
        validation_result = agent_service.validate_agent_configuration(agent['configuration'])
        
        if not validation_result['valid']:
            return jsonify({
                'success': False,
                'message': 'Agent configuration is invalid',
                'validation': validation_result
            }), 400
        
        # Update agent status to completed
        updated_agent = agent_service.update_agent(agent_id, user_id, {
            **agent['configuration'],
            'status': 'completed',
            'lastSavedStep': 8  # All steps completed
        })
        
        return jsonify({
            'success': True,
            'message': 'Agent completed successfully',
            'agent': updated_agent
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents/<agent_id>/download', methods=['GET'])
@cross_origin()
def download_agent_code( agent_id):
    """Download agent code files"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        agent = agent_service.get_agent(agent_id, user_id)
        
        if not agent:
            return jsonify({
                'success': False,
                'message': 'Agent not found'
            }), 404
        
        # Generate code files
        code_files = agent_service.generate_agent_code(agent)
        
        return jsonify({
            'success': True,
            'agent_name': agent.get('name', 'My Agent'),
            'code_files': code_files,
            'download_time': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

# New workflow management endpoints
@agent_bp.route('/workflows', methods=['POST'])
@cross_origin()
def create_workflow():
    """Create a new workflow with multiple agents"""
    try:
        print("=" * 80)
        print("[AGENT_ROUTES] POST /api/workflows called")
        data = request.get_json()
        
        # Get user_id from body (MVP mode) or query params (fallback)
        user_id = data.get('user_id') or request.args.get('user_id', 'anonymous')
        
        print(f"   user_id: {user_id}")
        print(f"   workflow name: {data.get('name')}")
        print(f"   workflow type: {data.get('type')}")
        print("=" * 80)
        
        # Determine workflow type from the request data
        workflow_type = data.get('type')
        topology = data.get('topology')
        agents = data.get('agents', [])
        
        # If no explicit type provided, determine based on agents count
        if not workflow_type:
            workflow_type = 'multi_agent' if len(agents) > 1 else 'single_agent'
        
        workflow_data = {
            'name': data.get('name', 'My Workflow'),
            'description': data.get('description', 'Generated workflow'),
            'type': workflow_type,  # Explicitly set the type
            'topology': topology,  # Set topology if provided
            'agents': agents,
            'connections': data.get('connections', []),
            'settings': data.get('settings', {}),
            'status': 'draft'
        }
        
        workflow_id = data.get('workflowId', str(uuid.uuid4()))
        
        # Save workflow state
        result = agent_service.save_workflow_state(user_id, workflow_id, workflow_data)
        
        return jsonify({
            'success': True,
            'message': 'Workflow created successfully',
            'workflow_id': workflow_id
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/workflows/<workflow_id>', methods=['GET', 'PUT'])
@cross_origin()
def workflow_handler( workflow_id):
    """Handle GET and PUT operations for workflows"""
    
    if request.method == 'GET':
        """Get workflow by ID"""
        try:
            user_id = request.args.get('user_id', 'anonymous')
            workflow = agent_service.get_workflow_state(user_id, workflow_id)
            
            if not workflow:
                return jsonify({
                    'success': False,
                    'message': 'Workflow not found'
                }), 404
            
            return jsonify({
                'success': True,
                'workflow': workflow
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 400
    
    elif request.method == 'PUT':
        """Update workflow"""
        try:
            data = request.get_json()
            
            # Get user_id from body (MVP mode) or query params (fallback)
            user_id = data.get('user_id') or request.args.get('user_id', 'anonymous')
            
            print(f"[WORKFLOW_UPDATE] Updating workflow {workflow_id}")
            print(f"   user_id: {user_id}")
            if 'configuration' in data and 'agents' in data.get('configuration', {}):
                print(f"   agents count: {len(data['configuration']['agents'])}")
            
            # If agents are present in configuration, ensure dual configs
            try:
                cfg = data.get('configuration') or {}
                if isinstance(cfg, dict) and isinstance(cfg.get('agents'), list):
                    # Reuse service normalizer to enforce dual configs
                    cfg['agents'] = dynamodb_service._normalize_agents_dual_configs(cfg.get('agents'))
                    data['configuration'] = cfg
            except Exception:
                pass
            
            # Update workflow using DynamoDB service
            result = dynamodb_service.update_workflow(user_id, workflow_id, data)
            
            if not result['success']:
                print(f"❌ Failed to update workflow: {result['error']}")
                return jsonify({
                    'success': False,
                    'message': result['error']
                }), 400
            
            print(f"✅ Workflow updated successfully")
            print(f"   Agents in updated workflow: {len(result['data'].get('configuration', {}).get('agents', []))}")
            
            return jsonify({
                'success': True,
                'workflow': result['data'],
                'message': 'Workflow updated successfully'
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500

@agent_bp.route('/workflows/<workflow_id>/generate-code', methods=['POST'])
@cross_origin()
def generate_workflow_code( workflow_id):
    """Generate complete workflow code with all agents"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        workflow = agent_service.get_workflow_state(user_id, workflow_id)
        
        if not workflow:
            return jsonify({
                'success': False,
                'message': 'Workflow not found'
            }), 404
        
        # Generate complete workflow code (resolves agent references if present)
        code_files = agent_service.generate_workflow_code(workflow)
        
        return jsonify({
            'success': True,
            'workflow_name': workflow.get('name', 'My Workflow'),
            'code_files': code_files
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/workflows/<workflow_id>/download', methods=['GET', 'OPTIONS'])
@cross_origin()
def download_workflow_code( workflow_id):
    """Download complete workflow code files"""
    try:
        # Allow CORS preflight handling
        if request.method == 'OPTIONS':
            return jsonify({'success': True}), 200
        user_id = request.args.get('user_id', 'anonymous')
        
        print(f"🔍 [DOWNLOAD] Workflow ID: {workflow_id}")
        print(f"🔍 [DOWNLOAD] User ID: {user_id}")
        
        # Generate workflow download (resolves agent references if present)
        result = agent_service.generate_workflow_download(workflow_id, user_id)
        
        print(f"🔍 [DOWNLOAD] Workflow name: {result.get('workflow_name', 'N/A')}")
        print(f"🔍 [DOWNLOAD] Files generated: {len(result.get('code_files', {}))}")
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@agent_bp.route('/agents/workflows/<workflow_id>/state', methods=['GET', 'OPTIONS'])
@cross_origin()
def get_workflow_state(workflow_id):
    """Get complete workflow state including agent_builder_state.
    This endpoint returns the full workflow data with all configurations
    hydrated from S3, ready for frontend code generation.
    """
    try:
        # Handle CORS preflight
        if request.method == 'OPTIONS':
            return jsonify({'success': True}), 200
        
        user_id = request.args.get('user_id', 'anonymous')
        
        print(f"🔍 [GET_STATE] Fetching workflow state")
        print(f"   Workflow ID: {workflow_id}")
        print(f"   User ID: {user_id}")
        
        # Get workflow from DynamoDB (automatically hydrates from S3)
        workflow_result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if not workflow_result['success']:
            error_msg = workflow_result.get('error', 'Workflow not found')
            print(f"❌ [GET_STATE] Workflow not found: {error_msg}")
            return jsonify({
                'success': False,
                'error': error_msg
            }), 404
        
        workflow = workflow_result['data']
        
        # Log what we're returning
        print(f"✅ [GET_STATE] Retrieved workflow '{workflow.get('name', 'Unknown')}'")
        print(f"   Has agent_builder_state: {'agent_builder_state' in workflow}")
        if 'agent_builder_state' in workflow:
            builder_state = workflow.get('agent_builder_state', {})
            print(f"   Builder state has MCP: {'mcp' in builder_state}")
            if 'mcp' in builder_state:
                mcp = builder_state['mcp']
                print(f"   MCP enabled: {mcp.get('enabled')}")
                print(f"   MCP clients: {len(mcp.get('clients', []))}")
        
        return jsonify({
            'success': True,
            'workflow': workflow
        }), 200
        
    except Exception as e:
        print(f"❌ [GET_STATE] Error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@agent_bp.route('/agents/workflows/<workflow_id>/export', methods=['GET', 'OPTIONS'])
@cross_origin()
def export_workflow_zip( workflow_id):
    """Export complete workflow code as a ZIP (server-side zipping).
    Uses the same Strands code generator. Multi-agent workflows will include
    multiple files under the 'agents/' directory.
    """
    try:
        # Handle CORS preflight
        if request.method == 'OPTIONS':
            return jsonify({'success': True}), 200

        user_id = request.args.get('user_id', 'anonymous')
        
        print(f"🔍 Export: Looking up workflow")
        print(f"   Workflow ID: {workflow_id}")
        print(f"   User ID: {user_id}")
        
        # Get workflow from DynamoDB service
        workflow_result = dynamodb_service.get_workflow(user_id, workflow_id)
        print(f"🔍 Export: DynamoDB result: success={workflow_result.get('success')}")
        
        if not workflow_result['success']:
            error_msg = workflow_result.get('error', 'Workflow not found')
            print(f"❌ Export: Workflow not found: {error_msg}")
            return jsonify({'success': False, 'error': error_msg, 'message': f'Workflow not found: {workflow_id}'}), 404
            
        workflow = workflow_result['data']
        print(f"🔍 Export: Retrieved workflow '{workflow.get('name', 'Unknown')}' from DynamoDB")
        print(f"🔍 Export: Workflow agents count: {len(workflow.get('agents', []))}")
        print(f"🔍 Export: Configuration agents count: {len(workflow.get('configuration', {}).get('agents', []))}")

        # Check if workflow has agents before generating code
        # The agent service will normalize the workflow structure
        # Just check if the workflow exists and has some content
        if not workflow:
            return jsonify({
                'success': False, 
                'message': 'Cannot export workflow: Workflow not found.'
            }), 404
        
        # Generate all code files using the same generator
        print(f"🔍 Export: Calling generate_workflow_code...")
        code_files = agent_service.generate_workflow_code(workflow)
        print(f"🔍 Export: Generated {len(code_files)} code files")

        # Build ZIP in memory
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
            for path, content in code_files.items():
                zf.writestr(path, content if isinstance(content, str) else str(content))
        zip_buffer.seek(0)

        # Filename from workflow name
        base_name = (workflow.get('name') or 'workflow')
        safe = base_name.strip().lower().replace(' ', '_')
        filename = f"{safe}.zip"

        return send_file(
            zip_buffer,
            mimetype='application/zip',
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"❌ Export error: {str(e)}")
        print(f"❌ Traceback: {error_trace}")
        return jsonify({
            'success': False,
            'error': str(e),
            'message': f'Failed to export workflow: {str(e)}'
        }), 500

@agent_bp.route('/workflows/<workflow_id>/publish-library', methods=['POST', 'OPTIONS'])
@cross_origin()
def publish_workflow_to_library( workflow_id):
    """Publish workflow to Library using the proper library service"""
    try:
        if request.method == 'OPTIONS':
            return jsonify({'success': True}), 200

        # Get user_id from request body (POST) or query params (fallback)
        data = request.get_json(silent=True) or {}
        user_id = data.get('user_id') or request.args.get('user_id', 'anonymous')
        
        # Get workflow from DynamoDB service
        workflow_result = dynamodb_service.get_workflow(user_id, workflow_id)
        if not workflow_result['success']:
            return jsonify({'success': False, 'message': 'Workflow not found'}), 404
            
        workflow = workflow_result['data']
        
        # Determine the item type based on the workflow
        agents = workflow.get('configuration', {}).get('agents', [])
        is_single_agent = len(agents) == 1 and workflow.get('type') == 'single_agent'
        
        # Preserve complete agent structure to ensure all configurations are maintained
        normalized_agents = []
        for agent in agents:
            if isinstance(agent, dict):
                agent_config = agent.get('configuration', agent)
                public_config = agent.get('public_configuration') or {}
                placeholder_config = agent.get('placeholder_config') or {}

                normalized_agent = dict(agent_config)
                # Back-compat field overrides
                for f in ['name','description','modelProvider','modelId','systemPrompt','selectedTools','toolConfigurations','customTools','mcp','memory']:
                    if agent.get(f) is not None:
                        normalized_agent[f] = agent.get(f)
                # Defaults
                normalized_agent.setdefault('name', 'Untitled Agent')
                normalized_agent.setdefault('description', '')
                normalized_agent.setdefault('modelProvider', 'bedrock')
                normalized_agent.setdefault('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')
                normalized_agent.setdefault('systemPrompt', 'You are a helpful AI assistant.')
                normalized_agent.setdefault('selectedTools', [])
                normalized_agent.setdefault('toolConfigurations', {})
                normalized_agent.setdefault('customTools', [])
                normalized_agent.setdefault('mcp', {'enabled': False, 'clients': []})
                normalized_agent.setdefault('memory', {'enabled': False})
                # Dual configs
                normalized_agent['configuration'] = agent_config
                normalized_agent['public_configuration'] = public_config
                normalized_agent['placeholder_config'] = placeholder_config

                normalized_agents.append(normalized_agent)
        
        # Prepare data for library service
        item_type = 'agent' if is_single_agent else 'workflow'
        item_name = workflow.get('name', 'Untitled Workflow')
        
        library_data = {
            'name': item_name,  # Keep exact same name
            'description': workflow.get('description', ''),
            'category': 'General',
            'tags': [],
            'type': item_type,
            'version': workflow.get('version', '1.0.0'),
            'content': {
                'configuration': workflow.get('configuration', {}),
                'agents': normalized_agents  # Use normalized agents with consistent structure
            }
        }
        
        # Use the library service to publish
        from ...services.library_service import LibraryService
        library_service = LibraryService()
        
        result = library_service.publish_to_library(user_id, library_data)
        
        if result['success']:
            # MOVE the workflow: Delete from workflows table after successful library publish
            delete_result = dynamodb_service.delete_workflow(user_id, workflow_id)
            if not delete_result['success']:
                # Log warning but don't fail the operation
                print(f"Warning: Failed to delete original workflow {workflow_id}: {delete_result['error']}")
            
            return jsonify({
                'success': True,
                'message': f'{item_type.title()} moved to library successfully',
                'item_id': result['item_id'],
                'item_type': item_type,
                'moved': True
            }), 201
        else:
            return jsonify({'success': False, 'message': result['error']}), 400

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@agent_bp.route('/agents/workflows/<workflow_id>/publish-marketplace', methods=['POST', 'OPTIONS'])
@cross_origin()
def publish_workflow_to_marketplace( workflow_id):
    """Publish workflow and individual agents to Marketplace (public with sanitized configs)"""
    try:
        if request.method == 'OPTIONS':
            return jsonify({'success': True}), 200

        user_id = request.args.get('user_id', 'anonymous')
        data = request.get_json(silent=True) or {}
        
        # Get workflow from DynamoDB service instead of agent_service
        workflow_result = dynamodb_service.get_workflow(user_id, workflow_id)
        if not workflow_result['success']:
            return jsonify({'success': False, 'message': 'Workflow not found'}), 404
            
        workflow = workflow_result['data']

        # Use marketplace service to publish workflow
        from ...services.marketplace_service import MarketplaceService
        marketplace_service = MarketplaceService()
        
        # Sanitize workflow config for marketplace
        sanitized_config = dynamodb_service._sanitize_config_for_publishing(workflow.get('configuration', {}))
        
        # Publish workflow using marketplace service
        workflow_item_data = {
            'name': data.get('name', workflow.get('name', 'Untitled Workflow')),
            'description': data.get('description', workflow.get('description', '')),
            'type': 'workflow',
            'content': {
                'configuration': sanitized_config  # Sanitized config without env vars
            },
            'author': data.get('author', ''),  # Get author from request data or use empty string
            'category': 'Workflows',
            'tags': data.get('tags', [])
        }
        
        workflow_publish_result = marketplace_service.publish_to_marketplace(user_id, workflow_item_data)
        if not workflow_publish_result['success']:
            raise Exception(f"Failed to publish workflow: {workflow_publish_result['error']}")
            
        marketplace_workflow_id = workflow_publish_result['item_id']
        
        # Publish individual agents to marketplace with proper comprehensive structure
        agents = workflow.get('configuration', {}).get('agents', [])
        marketplace_agent_ids = []
        
        for i, agent in enumerate(agents):
            # Use the same normalization logic as library publishing for consistency
            if isinstance(agent, dict):
                agent_config = agent.get('configuration', agent)
                public_config = agent.get('public_configuration') or {}
                placeholder_config = agent.get('placeholder_config') or {}

                normalized_agent = dict(agent_config)
                # Back-compat field overrides
                for f in ['name','description','modelProvider','modelId','systemPrompt','selectedTools','toolConfigurations','customTools','mcp','memory','modelCapabilities']:
                    if agent.get(f) is not None:
                        normalized_agent[f] = agent.get(f)
                
                # Defaults for essential fields
                normalized_agent.setdefault('name', f'Agent {i+1}')
                normalized_agent.setdefault('description', '')
                normalized_agent.setdefault('modelProvider', 'bedrock')
                normalized_agent.setdefault('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')
                normalized_agent.setdefault('systemPrompt', 'You are a helpful AI assistant.')
                normalized_agent.setdefault('selectedTools', [])
                normalized_agent.setdefault('toolConfigurations', {})
                normalized_agent.setdefault('customTools', [])
                normalized_agent.setdefault('mcp', {'enabled': False, 'clients': []})
                normalized_agent.setdefault('memory', {'enabled': False})
                normalized_agent.setdefault('modelCapabilities', {
                    'streaming': False,
                    'guardrails': {'enabled': False},
                    'promptCaching': {'enabled': False},
                    'toolCaching': {'enabled': False},
                    'reasoning': {'enabled': False},
                    'multimodal': {'enabled': False}
                })
                
                # Dual configs for comprehensive structure
                normalized_agent['configuration'] = agent_config
                normalized_agent['public_configuration'] = public_config
                normalized_agent['placeholder_config'] = placeholder_config
            else:
                # Fallback for simple agent structures
                normalized_agent = agent
            
            # Sanitize agent config for marketplace (replaces user values with placeholders)
            sanitized_agent_config = dynamodb_service._sanitize_config_for_publishing(normalized_agent)
            
            agent_item_data = {
                'name': normalized_agent.get('name', f'Agent {i+1}'),
                'description': normalized_agent.get('description', ''),
                'type': 'agent',
                'content': {
                    'configuration': sanitized_agent_config  # Sanitized agent config with placeholders
                },
                'author': data.get('author', ''),  # Get author from request data or use empty string
                'category': 'Agents',
                'tags': data.get('tags', []),
                'version': data.get('version', '1.0.0')
            }
            
            agent_publish_result = marketplace_service.publish_to_marketplace(user_id, agent_item_data)
            if agent_publish_result['success']:
                marketplace_agent_ids.append(agent_publish_result['item_id'])

        return jsonify({
            'success': True,
            'message': 'Workflow and agents published to marketplace successfully',
            'marketplace_workflow_id': marketplace_workflow_id,
            'marketplace_agent_ids': marketplace_agent_ids
        }), 201

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@agent_bp.route('/health', methods=['GET'])
@cross_origin()
def health_check():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'message': 'Agent service is healthy',
        'timestamp': datetime.utcnow().isoformat()
    }), 200 

@agent_bp.route('/agents/<agent_id>/debug-code', methods=['POST'])
def generate_debug_code( agent_id):
    """Generate debug/preview code files for the agent (same logic as production)"""
    try:
        # Get user_id from request body or query params
        data = request.get_json(silent=True) or {}
        user_id = data.get('user_id') or request.args.get('user_id', 'anonymous')
        
        # Get agent data
        agent = agent_service.get_agent(user_id, agent_id)
        if not agent:
            return jsonify({"error": "Agent not found"}), 404
        
        # Generate debug code files using the same backend logic
        code_files = agent_service.generate_agent_code(agent)
        
        return jsonify({
            "success": True,
            "code_files": code_files,
            "message": "Debug code generated successfully"
        })
        
    except Exception as e:
        print(f"Error generating debug code: {e}")
        return jsonify({"error": str(e)}), 500 