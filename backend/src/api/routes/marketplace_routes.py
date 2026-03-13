from flask import Blueprint, request, jsonify
import json
import os
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Use local JSON storage for demo when USE_LOCAL_STORAGE=1
if os.environ.get("USE_LOCAL_STORAGE", "").strip() in ("1", "true", "yes"):
    from ...services.local_marketplace_service import LocalMarketplaceService
    marketplace_service = LocalMarketplaceService()
    logger.info("Using local JSON storage for marketplace (demo mode)")
else:
    from ...services.marketplace_service import MarketplaceService
    marketplace_service = MarketplaceService()

marketplace_bp = Blueprint('marketplace', __name__)

@marketplace_bp.route('/marketplace/publish', methods=['POST'])
def publish_to_marketplace():
    """Publish an item (agent, tool, or flow) to the marketplace"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'success': True}), 200
    
    try:
        data = request.get_json(silent=True) or {}
        user_id = request.args.get('user_id', 'anonymous')
        
        # Validate required fields
        required_fields = ['name', 'description', 'type', 'content']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f"'{field}' is required"
                }), 400
        
        # Add user info to the item data
        item_data = {
            **data,
            'author': data.get('author', ''),
            'user_id': user_id
        }
        
        # Publish to marketplace
        result = marketplace_service.publish_to_marketplace(user_id, item_data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'item_id': result['item_id']
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/items/<item_id>/download-private', methods=['GET', 'OPTIONS'])
def download_marketplace_item_private( item_id):
    """Download a marketplace item with private configuration from the original library item"""
    try:
        if request.method == 'OPTIONS':
            return jsonify({'success': True}), 200
            
        user_id = request.args.get('user_id', 'anonymous')
        
        # Get the marketplace item
        result = marketplace_service.get_marketplace_item(item_id)
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 404
        
        marketplace_item = result['item']
        
        # Check if this marketplace item has a library reference
        library_item_id = marketplace_item.get('library_item_id')
        if not library_item_id:
            return jsonify({
                'success': False,
                'error': 'No private configuration available for this item'
            }), 404
        
        # Get the library item with private configuration
        from ...services.library_service import LibraryService
        library_service = LibraryService()
        
        library_result = library_service.get_library_item(user_id, library_item_id, include_private=True)
        if not library_result['success']:
            return jsonify({
                'success': False,
                'error': 'Private configuration not found'
            }), 404
        
        library_item = library_result['item']
        
        # Return the private configuration for download
        return jsonify({
            'success': True,
            'item': {
                'name': library_item.get('name'),
                'description': library_item.get('description'),
                'type': library_item.get('type'),
                'configuration': library_item.get('private_configuration', {}),
                'placeholder_config': library_item.get('placeholder_config', {}),
                'metadata': {
                    'author': library_item.get('author'),
                    'version': library_item.get('version'),
                    'category': library_item.get('category'),
                    'tags': library_item.get('tags', []),
                    'created_at': library_item.get('created_at'),
                    'source': 'marketplace',
                    'marketplace_item_id': item_id
                }
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error downloading marketplace item private config: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/items/<item_id>/generate-code', methods=['POST'])
def generate_marketplace_item_code( item_id):
    """Generate complete code files for a marketplace item using private configuration"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        # Get the marketplace item
        result = marketplace_service.get_marketplace_item(item_id)
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 404
        
        marketplace_item = result['item']
        
        # Check if this marketplace item has a library reference
        library_item_id = marketplace_item.get('library_item_id')
        if not library_item_id:
            return jsonify({
                'success': False,
                'error': 'No private configuration available for this item'
            }), 404
        
        # Get the library item with private configuration
        from ...services.library_service import LibraryService
        from ...services.agent_service import AgentService
        from ...services.dynamodb_service import DynamoDBService
        library_service = LibraryService()
        dynamodb_service = DynamoDBService()
        agent_service = AgentService(dynamodb_service)
        
        library_result = library_service.get_library_item(user_id, library_item_id, include_private=True)
        if not library_result['success']:
            return jsonify({
                'success': False,
                'error': library_result['error']
            }), 404
        
        library_item = library_result['item']
        
        # Extract the private configuration
        private_config = library_item.get('private_configuration', {})
        
        # Generate code based on item type
        # For marketplace items, always use public mode to sanitize environment variables
        if marketplace_item.get('type') == 'agent':
            # For agents, generate agent code with public mode (sanitized env vars)
            code_files = agent_service.generate_agent_code(private_config, is_public=True)
        else:
            # For workflows, generate workflow code with public mode (sanitized env vars)
            code_files = agent_service.generate_workflow_code(private_config, is_public=True)
        
        return jsonify({
            'success': True,
            'code_files': code_files,
            'item_name': marketplace_item.get('name'),
            'item_type': marketplace_item.get('type')
        }), 200
        
    except Exception as e:
        logger.error(f"Error generating marketplace item code: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/items', methods=['GET'])
def list_marketplace_items():
    """List marketplace items with optional filtering"""
    try:
        # Get query parameters
        item_type = request.args.get('type')
        category = request.args.get('category')
        visibility = request.args.get('visibility', 'public')
        status = request.args.get('status', 'published')
        
        # Build filters - only add non-empty filters
        filters = {}
        if item_type:
            filters['type'] = item_type
        if category:
            filters['category'] = category
        # For marketplace, we want published items that are public
        # Don't set both visibility and status as they conflict
        if visibility == 'public':
            filters['visibility'] = visibility
        elif status:
            filters['status'] = status
        
        # List marketplace items
        result = marketplace_service.list_marketplace_items(filters)
        
        if result['success']:
            return jsonify({
                'success': True,
                'items': result['items'],
                'count': result['count']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/items/<item_id>', methods=['GET'])
def get_marketplace_item( item_id):
    """Get a specific marketplace item by ID"""
    try:
        result = marketplace_service.get_marketplace_item(item_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'item': result['item']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 404
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/items/<item_id>/fork', methods=['POST'])
def fork_marketplace_item( item_id):
    """Fork a marketplace item to user's private collection"""
    try:
        data = request.get_json(silent=True) or {} or {}
        user_id = request.args.get('user_id', 'anonymous')
        new_name = data.get('new_name')
        
        # Fork the marketplace item
        result = marketplace_service.fork_marketplace_item(user_id, item_id, new_name)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'item_id': result['item_id'],
                'forked_item': result['forked_item']
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/search', methods=['GET'])
def search_marketplace():
    """Search marketplace items"""
    try:
        query = request.args.get('q', '')
        item_type = request.args.get('type')
        category = request.args.get('category')
        
        # Build filters
        filters = {}
        if item_type:
            filters['type'] = item_type
        if category:
            filters['category'] = category
        
        # Search marketplace
        result = marketplace_service.search_marketplace(query, filters)
        
        if result['success']:
            return jsonify({
                'success': True,
                'items': result['items'],
                'count': result['count'],
                'query': result['query']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/my-items', methods=['GET'])
def get_user_items():
    """Get all items created by the current user"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        visibility = request.args.get('visibility')
        
        # Get user's items
        result = marketplace_service.get_user_items(user_id, visibility)
        
        if result['success']:
            return jsonify({
                'success': True,
                'items': result['items'],
                'count': result['count']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/items/<item_id>', methods=['PUT'])
def update_marketplace_item( item_id):
    """Update a marketplace item"""
    try:
        data = request.get_json(silent=True) or {}
        user_id = request.args.get('user_id', 'anonymous')
        
        # Update the marketplace item
        result = marketplace_service.update_marketplace_item(user_id, item_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Item updated successfully',
                'item': result['item']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/items/<item_id>', methods=['DELETE'])
def delete_marketplace_item( item_id):
    """Delete a marketplace item"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        # Delete the marketplace item
        result = marketplace_service.delete_marketplace_item(user_id, item_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/items/<item_id>/like', methods=['POST'])
def like_marketplace_item( item_id):
    """Like a marketplace item"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        # Like the marketplace item
        result = marketplace_service.like_item(user_id, item_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/categories', methods=['GET'])
def get_marketplace_categories():
    """Get available marketplace categories"""
    try:
        categories = [
            'general',
            'finance',
            'health',
            'e-commerce',
            'education',
            'legal',
            'travel',
            'productivity',
            'entertainment',
            'hr',
            'marketing',
            'development',
            'data-science',
            'automation',
            'customer-service'
        ]
        
        return jsonify({
            'success': True,
            'categories': categories
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/stats', methods=['GET'])
def get_marketplace_stats():
    """Get marketplace statistics"""
    try:
        # Get all public items
        result = marketplace_service.list_marketplace_items({'visibility': 'public', 'status': 'published'})
        
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
        items = result['items']
        
        # Calculate stats
        total_items = len(items)
        agents_count = len([item for item in items if item.get('type') == 'agent'])
        workflows_count = len([item for item in items if item.get('type') == 'workflow'])
        
        total_downloads = sum(item.get('downloads', 0) for item in items)
        total_likes = sum(item.get('likes', 0) for item in items)
        
        # Get top categories
        categories = {}
        for item in items:
            category = item.get('category', 'general')
            categories[category] = categories.get(category, 0) + 1
        
        top_categories = sorted(categories.items(), key=lambda x: x[1], reverse=True)[:5]
        
        stats = {
            'total_items': total_items,
            'agents_count': agents_count,
            'workflows_count': workflows_count,
            'total_downloads': total_downloads,
            'total_likes': total_likes,
            'top_categories': top_categories
        }
        
        return jsonify({
            'success': True,
            'stats': stats
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500 



@marketplace_bp.route('/marketplace/items/<item_id>/clone-to-draft', methods=['POST'])
def clone_marketplace_item_to_draft( item_id):
    """Clone a marketplace item to user's draft workflows"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        # Get the marketplace item
        result = marketplace_service.get_marketplace_item(item_id)
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 404
        
        marketplace_item = result['item']
        
        # Import DynamoDB service
        from ...services.dynamodb_service import DynamoDBService
        dynamodb_service = DynamoDBService()
        
        # Prepare agents data and builder state based on item type with proper configuration handling
        if marketplace_item.get('type') == 'agent':
            # For agents, create a single-agent workflow with proper configuration structure
            agent_config = marketplace_item.get('configuration', {})
            
            # Reconstruct proper agent structure with all necessary fields
            reconstructed_agent = {
                'name': marketplace_item.get('name', 'Cloned Agent'),
                'description': marketplace_item.get('description', ''),
                'modelProvider': agent_config.get('modelProvider', 'bedrock'),
                'modelId': agent_config.get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0'),
                'region': agent_config.get('region', 'us-west-2'),
                'temperature': agent_config.get('temperature', 0.7),
                'maxTokens': agent_config.get('maxTokens', 4096),
                'topP': agent_config.get('topP', 0.8),
                'streaming': agent_config.get('streaming', True),
                'systemPrompt': agent_config.get('systemPrompt', 'You are a helpful AI assistant.'),
                'selectedTools': agent_config.get('selectedTools', []),
                'toolConfigurations': agent_config.get('toolConfigurations', {}),
                'customTools': agent_config.get('customTools', []),
                'mcp': agent_config.get('mcp', {'enabled': False, 'clients': []}),
                'memory': agent_config.get('memory', {'enabled': False}),
                'modelCapabilities': agent_config.get('modelCapabilities', {
                    'streaming': False,
                    'guardrails': {'enabled': False},
                    'promptCaching': {'enabled': False},
                    'toolCaching': {'enabled': False},
                    'reasoning': {'enabled': False},
                    'multimodal': {'enabled': False}
                }),
                'sessionManager': agent_config.get('sessionManager', {'enabled': False}),
                'stateManager': agent_config.get('stateManager', {'enabled': False}),
                'hooks': agent_config.get('hooks', {'enabled': False}),
                'configuration': agent_config,
                'public_configuration': agent_config,  # Marketplace items are already sanitized
                'source': 'marketplace',
                'sourceAgentId': marketplace_item.get('tool_id') or marketplace_item.get('item_id'),
                'sourceVersion': marketplace_item.get('version', '1.0.0'),
                'is_placeholder': True,  # Marketplace clones are placeholders until customized
                'snapshotAt': datetime.utcnow().isoformat()
            }
            
            agents = [reconstructed_agent]
            workflow_type = 'single_agent'
            flow_type = 'single-agent'
            
            # Create comprehensive agent builder state
            agent_builder_state = {
                'name': f"{marketplace_item.get('name')} (Clone)",
                'description': marketplace_item.get('description', ''),
                **reconstructed_agent,  # Include all reconstructed fields
                'lastSavedStep': 7  # Set to final step since it's a complete agent
            }
        else:
            # For workflows, properly reconstruct all agents
            marketplace_config = marketplace_item.get('configuration', {})
            workflow_agents = marketplace_config.get('agents', [])
            
            # Reconstruct each agent with proper configuration
            reconstructed_agents = []
            for i, agent_data in enumerate(workflow_agents):
                reconstructed_agent = {
                    'name': agent_data.get('name', f'Agent {i+1}'),
                    'description': agent_data.get('description', ''),
                    'modelProvider': agent_data.get('modelProvider', 'bedrock'),
                    'modelId': agent_data.get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0'),
                    'region': agent_data.get('region', 'us-west-2'),
                    'temperature': agent_data.get('temperature', 0.7),
                    'maxTokens': agent_data.get('maxTokens', 4096),
                    'topP': agent_data.get('topP', 0.8),
                    'streaming': agent_data.get('streaming', True),
                    'systemPrompt': agent_data.get('systemPrompt', 'You are a helpful AI assistant.'),
                    'selectedTools': agent_data.get('selectedTools', []),
                    'toolConfigurations': agent_data.get('toolConfigurations', {}),
                    'customTools': agent_data.get('customTools', []),
                    'mcp': agent_data.get('mcp', {'enabled': False, 'clients': []}),
                    'memory': agent_data.get('memory', {'enabled': False}),
                    'modelCapabilities': agent_data.get('modelCapabilities', {
                        'streaming': False,
                        'guardrails': {'enabled': False},
                        'promptCaching': {'enabled': False},
                        'toolCaching': {'enabled': False},
                        'reasoning': {'enabled': False},
                        'multimodal': {'enabled': False}
                    }),
                    'configuration': agent_data,
                    'public_configuration': agent_data,  # Marketplace items are already sanitized
                    'source': 'marketplace',
                    'sourceAgentId': marketplace_item.get('tool_id') or marketplace_item.get('item_id'),
                    'sourceVersion': marketplace_item.get('version', '1.0.0'),
                    'is_placeholder': True,
                    'snapshotAt': datetime.utcnow().isoformat()
                }
                reconstructed_agents.append(reconstructed_agent)
            
            agents = reconstructed_agents
            workflow_type = 'multi_agent'
            flow_type = 'multi-agent'
            
            # For workflows, use the first agent for builder state if available
            agent_builder_state = {}
            if agents:
                first_agent = agents[0]
                agent_builder_state = {
                    'name': f"{marketplace_item.get('name')} (Clone)",
                    'description': marketplace_item.get('description', ''),
                    **first_agent,  # Use first reconstructed agent
                    'lastSavedStep': 7  # Set to final step since it's a complete agent
                }
        
        # Create a new workflow in draft status
        workflow_data = {
            'name': f"{marketplace_item.get('name')} (Clone)",
            'description': marketplace_item.get('description', ''),
            'status': 'draft',
            'type': workflow_type,
            'configuration': {
                'flowType': flow_type,
                'topology': 'agent-as-tools' if workflow_type == 'multi_agent' else None,  # Add topology
                'agents': agents,
                'connections': [],
                'settings': {}
            },
            # Add the agent builder state so the AgentBuilder can load it properly
            'agent_builder_state': agent_builder_state
        }
        
        # Create the workflow
        workflow_result = dynamodb_service.create_workflow(user_id, workflow_data)
        
        if workflow_result['success']:
            # Increment download count for the marketplace item
            marketplace_service.increment_downloads(item_id)
            
            return jsonify({
                'success': True,
                'message': f'{marketplace_item.get("type", "Item").title()} cloned to draft successfully',
                'workflow_id': workflow_result['workflow_id']
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': workflow_result['error']
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@marketplace_bp.route('/marketplace/items/<item_id>/extract-agents', methods=['POST'])
def extract_agents_from_marketplace_workflow( item_id):
    """Extract individual agents from a workflow in the marketplace"""
    try:
        # Extract agents from the workflow
        result = marketplace_service.extract_agents_from_workflow(item_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'extracted_agents': result['extracted_agents'],
                'source_workflow': result['source_workflow']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
    except Exception as e:
        logger.error(f"Error extracting agents from marketplace workflow {item_id}: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500