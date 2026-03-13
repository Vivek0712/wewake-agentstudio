from flask import Blueprint, request, jsonify
from flask_cors import cross_origin
import json
import os
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Use local JSON storage for demo when USE_LOCAL_STORAGE=1
if os.environ.get("USE_LOCAL_STORAGE", "").strip() in ("1", "true", "yes"):
    from ...services.local_library_service import LocalLibraryService
    from ...services.local_marketplace_service import LocalMarketplaceService
    library_service = LocalLibraryService()
    marketplace_service = LocalMarketplaceService()
    logger.info("Using local JSON storage for library and marketplace (demo mode)")
else:
    from ...services.library_service import LibraryService
    from ...services.marketplace_service import MarketplaceService
    library_service = LibraryService()
    marketplace_service = MarketplaceService()

library_bp = Blueprint('library', __name__)

@library_bp.route('/library/publish', methods=['POST', 'OPTIONS'])
@cross_origin()
def publish_to_library():
    """Publish an item (agent or workflow) to the user's library"""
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
            'author': data.get('author', ''),  # Get author from request data or use empty string
            'user_id': user_id
        }
        
        # Publish to library
        result = library_service.publish_to_library(user_id, item_data)
        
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
        logger.error(f"Error publishing to library: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@library_bp.route('/library/items', methods=['GET', 'OPTIONS'])
@cross_origin()
def list_library_items():
    """List items in user's library"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        item_type = request.args.get('type')
        
        result = library_service.list_library_items(user_id, item_type)
        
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
        logger.error(f"Error listing library items: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@library_bp.route('/library/items/<item_id>', methods=['GET', 'OPTIONS'])
@cross_origin()
def get_library_item( item_id):
    """Get a specific library item"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        include_private = request.args.get('include_private', 'true').lower() == 'true'
        
        result = library_service.get_library_item(user_id, item_id, include_private)
        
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
        logger.error(f"Error getting library item {item_id}: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@library_bp.route('/library/items/<item_id>', methods=['PUT'])
def update_library_item( item_id):
    """Update a library item"""
    try:
        data = request.get_json(silent=True) or {}
        user_id = request.args.get('user_id', 'anonymous')
        
        result = library_service.update_library_item(user_id, item_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'item': result['item']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
    except Exception as e:
        logger.error(f"Error updating library item {item_id}: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@library_bp.route('/library/items/<item_id>', methods=['DELETE'])
def delete_library_item( item_id):
    """Delete a library item"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        result = library_service.delete_library_item(user_id, item_id)
        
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
        logger.error(f"Error deleting library item {item_id}: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@library_bp.route('/library/items/<item_id>/publish-to-marketplace', methods=['POST', 'OPTIONS'])
@cross_origin()
def publish_library_item_to_marketplace( item_id):
    """Publish a library item to the marketplace"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        result = library_service.publish_to_marketplace_from_library(
            user_id, item_id, marketplace_service
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'marketplace_item_id': result['marketplace_item_id']
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
    except Exception as e:
        logger.error(f"Error publishing library item {item_id} to marketplace: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@library_bp.route('/library/items/<item_id>/unpublish-marketplace', methods=['POST', 'OPTIONS'])
@cross_origin()
def unpublish_from_marketplace( item_id):
    """Unpublish a library item from the marketplace"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'success': True}), 200
    
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        # Unpublish from marketplace
        result = library_service.unpublish_from_marketplace(user_id, item_id, marketplace_service)
        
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
        logger.error(f"Error unpublishing library item {item_id} from marketplace: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@library_bp.route('/library/search', methods=['GET'])
def search_library_items():
    """Search items in user's library"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        query = request.args.get('q', '')
        item_type = request.args.get('type')
        
        result = library_service.search_library_items(user_id, query, item_type)
        
        if result['success']:
            return jsonify({
                'success': True,
                'items': result['items'],
                'count': result['count'],
                'query': query
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
    except Exception as e:
        logger.error(f"Error searching library items: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@library_bp.route('/library/stats', methods=['GET', 'OPTIONS'])
@cross_origin()
def get_library_stats():
    """Get library statistics for the user"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        # Get all library items
        result = library_service.list_library_items(user_id)
        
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
        published_to_marketplace = len([item for item in items if item.get('published_to_marketplace', False)])
        
        # Get categories
        categories = {}
        for item in items:
            category = item.get('category', 'Uncategorized')
            categories[category] = categories.get(category, 0) + 1
        
        top_categories = sorted(categories.items(), key=lambda x: x[1], reverse=True)[:5]
        
        stats = {
            'total_items': total_items,
            'agents_count': agents_count,
            'workflows_count': workflows_count,
            'published_to_marketplace': published_to_marketplace,
            'top_categories': top_categories
        }
        
        return jsonify({
            'success': True,
            'stats': stats
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting library stats: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@library_bp.route('/library/items/<item_id>/download-private', methods=['GET', 'OPTIONS'])
@cross_origin()
def download_library_item_private( item_id):
    """Download a library item with private configuration (for marketplace downloads)"""
    try:
        if request.method == 'OPTIONS':
            return jsonify({'success': True}), 200
            
        user_id = request.args.get('user_id', 'anonymous')
        
        # Get the library item with private configuration
        result = library_service.get_library_item(user_id, item_id, include_private=True)
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 404
        
        library_item = result['item']
        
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
                    'created_at': library_item.get('created_at')
                }
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error downloading library item private config: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@library_bp.route('/library/items/<item_id>/move-to-draft', methods=['POST', 'OPTIONS'])
@cross_origin()
def move_library_item_to_draft( item_id):
    """Move a library item to draft workflow"""
    try:
        if request.method == 'OPTIONS':
            return jsonify({'success': True}), 200
            
        user_id = request.args.get('user_id', 'anonymous')
        
        # Get the library item
        result = library_service.get_library_item(user_id, item_id, include_private=True)
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 404
        
        library_item = result['item']
        
        # Import workflow service here to avoid circular imports
        from ...services.dynamodb_service import DynamoDBService
        dynamodb_service = DynamoDBService()
        
        # Prepare agents data and builder state with complete configuration preservation
        if library_item.get('type') == 'agent':
            # For agents, create a single-agent workflow
            private_config = library_item.get('private_configuration', {})
            agents = private_config.get('agents', [])
            
            if agents and len(agents) > 0:
                # Extract the agent configuration from the nested structure
                agent_config = agents[0].get('configuration', agents[0])
            else:
                # Fallback to direct configuration if no agents array
                agent_config = private_config
            
            # Start with the complete agent_config to preserve all fields
            normalized_agent = dict(agent_config)
            
            # Override with library item values if they exist
            if library_item.get('name'):
                normalized_agent['name'] = library_item.get('name')
            if library_item.get('description'):
                normalized_agent['description'] = library_item.get('description')
                
            # Ensure we have default values for essential fields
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
            
            # Add metadata fields
            normalized_agent['configuration'] = agent_config
            # Preserve source references to maintain library connection
            normalized_agent['sourceAgentId'] = agent_config.get('sourceAgentId')
            normalized_agent['sourceVersion'] = agent_config.get('sourceVersion')
            normalized_agent['sourceLibraryItemId'] = item_id  # Track that this came from library
            normalized_agent['restoredFromLibrary'] = True
            normalized_agent['snapshotAt'] = datetime.utcnow().isoformat()
            agents = [normalized_agent]
            
            # Create agent builder state from the normalized agent configuration
            # Extract the complete agent configuration from the nested structure
            agent_config = normalized_agent.get('configuration', normalized_agent)
            
            agent_builder_state = {
                **agent_config,  # Spread the complete agent configuration first
                **normalized_agent,  # Then override with any top-level fields
                'lastSavedStep': 7  # Set to final step since it's a complete agent
            }
        else:
            # For workflows, get the agents array and normalize them
            raw_agents = library_item.get('private_configuration', {}).get('agents', [])
            agents = []
            
            # Preserve complete agent structure to ensure all configurations are maintained
            for agent in raw_agents:
                if isinstance(agent, dict):
                    agent_config = agent.get('configuration', agent)
                    
                    # Start with the complete agent_config to preserve all fields
                    normalized_agent = dict(agent_config)
                    
                    # Override with top-level values if they exist (for backward compatibility)
                    if agent.get('name'):
                        normalized_agent['name'] = agent.get('name')
                    if agent.get('description'):
                        normalized_agent['description'] = agent.get('description')
                    if agent.get('modelProvider'):
                        normalized_agent['modelProvider'] = agent.get('modelProvider')
                    if agent.get('modelId'):
                        normalized_agent['modelId'] = agent.get('modelId')
                    if agent.get('systemPrompt'):
                        normalized_agent['systemPrompt'] = agent.get('systemPrompt')
                    if agent.get('selectedTools'):
                        normalized_agent['selectedTools'] = agent.get('selectedTools')
                    if agent.get('toolConfigurations'):
                        normalized_agent['toolConfigurations'] = agent.get('toolConfigurations')
                    if agent.get('customTools'):
                        normalized_agent['customTools'] = agent.get('customTools')
                    if agent.get('mcp'):
                        normalized_agent['mcp'] = agent.get('mcp')
                    if agent.get('memory'):
                        normalized_agent['memory'] = agent.get('memory')
                    
                    # Ensure we have default values for essential fields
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
                    
                    # Add metadata fields
                    normalized_agent['configuration'] = agent_config
                    # Preserve source references to maintain library connection
                    normalized_agent['sourceAgentId'] = agent.get('sourceAgentId') or agent_config.get('sourceAgentId')
                    normalized_agent['sourceVersion'] = agent.get('sourceVersion') or agent_config.get('sourceVersion')
                    normalized_agent['sourceLibraryItemId'] = item_id  # Track that this came from library
                    normalized_agent['restoredFromLibrary'] = True
                    normalized_agent['snapshotAt'] = datetime.utcnow().isoformat()
                    
                    agents.append(normalized_agent)
            
            # For workflows, we'll use the first agent for builder state if available
            agent_builder_state = {}
            if agents:
                # Extract the complete agent configuration from the nested structure
                first_agent = agents[0]
                agent_config = first_agent.get('configuration', first_agent)
                
                # Create builder state with complete configuration
                agent_builder_state = {
                    **agent_config,  # Spread the complete agent configuration first
                    **first_agent,   # Then override with any top-level fields
                    'lastSavedStep': 7  # Set to final step since it's a complete agent
                }
        
        # Create a new workflow in draft status with the library item's configuration
        # Use explicit type determination based on library item type
        library_item_type = library_item.get('type')
        workflow_type = 'single_agent' if library_item_type == 'agent' else 'multi_agent'
        
        workflow_data = {
            'name': library_item.get('name'),  # Keep exact same name
            'description': library_item.get('description', ''),
            'status': 'draft',
            'type': workflow_type,  # Use explicit type determination
            'version': library_item.get('version', '1.0.0'),
            'configuration': {
                'flowType': 'single-agent' if workflow_type == 'single_agent' else 'multi-agent',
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
            # MOVE the item: Delete from library after successful workflow creation
            delete_result = library_service.delete_library_item(user_id, item_id)
            if not delete_result['success']:
                # Log warning but don't fail the operation
                logger.warning(f"Failed to delete library item {item_id}: {delete_result['error']}")
            
            return jsonify({
                'success': True,
                'message': f'{library_item.get("type", "Item").title()} moved to draft successfully',
                'workflow_id': workflow_result['workflow_id'],
                'moved': True
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': workflow_result['error']
            }), 400
            
    except Exception as e:
        logger.error(f"Error moving library item {item_id} to draft: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@library_bp.route('/library/<item_id>/extract-agents', methods=['POST', 'OPTIONS'])
@cross_origin()
def extract_agents_from_library_workflow( item_id):
    """Extract individual agents from a workflow in the library"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'success': True}), 200
    
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        # Extract agents from the workflow
        result = library_service.extract_agents_from_workflow(user_id, item_id)
        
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
        logger.error(f"Error extracting agents from library workflow {item_id}: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
