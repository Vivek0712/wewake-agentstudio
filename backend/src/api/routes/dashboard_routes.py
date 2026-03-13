from flask import Blueprint, request, jsonify
from datetime import datetime
from ...services.dashboard_service import DashboardService
from ...services.dynamodb_service import DynamoDBService

# Initialize services
dynamodb_service = DynamoDBService()
dashboard_service = DashboardService(dynamodb_service)

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/api/dashboard/overview', methods=['GET'])
def get_dashboard_overview():
    """Get comprehensive dashboard overview for the current user"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'success': True}), 200
    
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        # Get dashboard overview
        result = dashboard_service.get_user_dashboard_overview(user_id)
        # Merge agent stats
        agent_stats = dynamodb_service.get_user_agent_stats(user_id)
        if agent_stats.get('success'):
            result.setdefault('stats', {})
            result['stats']['agents'] = agent_stats['agent_stats']
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result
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

@dashboard_bp.route('/api/dashboard/platform-stats', methods=['GET'])
def get_platform_stats():
    """Public: platform-wide stats for homepage cards"""
    try:
        stats = dynamodb_service.get_platform_stats()
        if stats['success']:
            return jsonify({'success': True, 'data': stats['platform_stats']}), 200
        return jsonify({'success': False, 'error': stats.get('error')}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@dashboard_bp.route('/api/dashboard/stats', methods=['GET'])
def get_user_stats():
    """Get user dashboard statistics"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'success': True}), 200
    
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        # Get user statistics
        result = dynamodb_service.get_user_dashboard_stats(user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'stats': result['stats']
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

@dashboard_bp.route('/api/workflows/<workflow_id>/versions', methods=['GET'])
def get_workflow_versions( workflow_id):
    """Get all versions of a workflow (private and published)"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'success': True}), 200
    
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        # Get workflow versions
        result = dashboard_service.get_workflow_versions(user_id, workflow_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'versions': result['versions']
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

@dashboard_bp.route('/api/workflows/<workflow_id>/create-private', methods=['POST'])
def create_private_version( workflow_id):
    """Create a private version from a published workflow"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'success': True}), 200
    
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        # Create private version
        result = dashboard_service.create_private_version_from_published(user_id, workflow_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Private version created successfully',
                'private_workflow_id': result['private_workflow_id']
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

@dashboard_bp.route('/api/workflows/<workflow_id>/publish', methods=['POST'])
def publish_workflow( workflow_id):
    """Publish a workflow to marketplace"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'success': True}), 200
    
    try:
        user_id = request.args.get('user_id', 'anonymous')
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'description']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f"'{field}' is required"
                }), 400
        
        # Publish workflow (will sanitize config; agents may be materialized by codegen downstream)
        result = dashboard_service.publish_workflow_to_marketplace(user_id, workflow_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Workflow published successfully',
                'published_workflow_id': result['published_workflow_id']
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

@dashboard_bp.route('/api/workflows/filter', methods=['GET'])
def filter_workflows():
    """Filter workflows by type, status, and other criteria"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'success': True}), 200
    
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        # Get filter parameters
        workflow_type = request.args.get('type')
        status = request.args.get('status')
        is_private = request.args.get('is_private')
        
        # Build filter
        filters = {}
        if workflow_type:
            filters['type'] = workflow_type
        if status:
            filters['status'] = status
        if is_private is not None:
            filters['is_private_version'] = is_private.lower() == 'true'
        
        # Get filtered workflows
        result = dynamodb_service.list_workflows(user_id, filters)
        
        if result['success']:
            return jsonify({
                'success': True,
                'workflows': result['workflows'],
                'count': len(result['workflows'])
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

@dashboard_bp.route('/admin/reset-workflows', methods=['POST'])
def admin_reset_workflows():
    """Dangerous: clears workflow and stats tables and recreates them for a fresh start.
    Intended for development resets to enforce schema consistency.
    """
    try:
        # Optional lightweight guard via header
        if request.headers.get('X-Reset-Confirm') != 'true':
            return jsonify({'success': False, 'error': 'Missing X-Reset-Confirm header'}), 400
        r1 = dynamodb_service.reset_workflow_tables()
        r2 = dynamodb_service.reset_stats_table()
        ok = r1.get('success') and r2.get('success')
        return jsonify({'success': bool(ok), 'workflows': r1, 'stats': r2}), (200 if ok else 500)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500