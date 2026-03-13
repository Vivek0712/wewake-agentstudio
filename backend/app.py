from flask import Flask, jsonify, request, g, abort
from flask_cors import CORS
from src.services.dynamodb_service import DynamoDBService
from src.services.user_leads_service import UserLeadsService
from src.api.routes.agent_routes import agent_bp
from src.api.routes.marketplace_routes import marketplace_bp
from src.api.routes.dashboard_routes import dashboard_bp
from src.api.routes.library_routes import library_bp
from src.config.settings import get_config
import datetime
import os

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# ============================================================================
# Flask application setup
# ============================================================================

app = Flask(__name__)

# Get configuration
config = get_config()
app.config.from_object(config)

# Configure CORS with proper settings
# Allow common methods and headers for preflight to pass
CORS(
    app,
    origins=config.CORS_ORIGINS,
    supports_credentials=True,
    methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "X-Requested-With",
    ],
)

# Global OPTIONS handler for all routes
@app.before_request
def handle_preflight():
    if request.method == "OPTIONS":
        response = jsonify({'success': True})
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type,Authorization,X-Requested-With")
        response.headers.add("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE,OPTIONS")
        return response, 200

# Register blueprints
app.register_blueprint(agent_bp, url_prefix='/api')
app.register_blueprint(marketplace_bp, url_prefix='/api')
app.register_blueprint(dashboard_bp, url_prefix='/api')
app.register_blueprint(library_bp, url_prefix='/api')

# Initialize services
dynamodb_service = DynamoDBService()
user_leads_service = UserLeadsService()

# ============================================================================
# Public routes (no authentication required)
# ============================================================================

@app.route('/')
def health_check():
    """Health check endpoint."""
    config = get_config()
    return jsonify({
        "status": "healthy",
        "service": "WeWake Agent Studio Backend API - MVP",
        "mode": "guest_user",
        "guest_user_mode": config.GUEST_USER_MODE,
        "timestamp": datetime.datetime.utcnow().isoformat()
    })

@app.route('/api/public/info')
def public_info():
    """Public information about the API."""
    config = get_config()
    return jsonify({
        "service": "WeWake Agent Studio Backend API",
        "version": "2.0.0-MVP",
        "features": ["agent_management", "workflow_orchestration", "user_leads_collection"],
        "status": "operational",
        "mode": "guest_user",
        "guest_user_mode": config.GUEST_USER_MODE,
        "timestamp": datetime.datetime.utcnow().isoformat()
    })

@app.route('/api/public/metrics', methods=['GET'])
def get_public_metrics():
    """Get platform-wide metrics for homepage"""
    try:
        # Demo override: return fixed stats when DEMO_PLATFORM_STATS=1 (e.g. for screenshots/demo)
        if os.environ.get('DEMO_PLATFORM_STATS', '').strip() in ('1', 'true', 'yes'):
            return jsonify({
                'success': True,
                'metrics': {
                    'total_users': 197,
                    'total_agents': 503,
                    'total_workflows': 117,
                    'published_agents': 12,
                    'published_workflows': 11,
                }
            })

        # Use the unified platform stats method for accurate metrics
        stats_result = dynamodb_service.get_platform_stats()
        
        if stats_result['success']:
            platform_stats = stats_result['platform_stats']
            # Override total_users with count from user leads service 
            # (includes all registered users, not just those with workflows/agents)
            try:
                platform_stats['total_users'] = user_leads_service.get_total_users()
            except Exception as e:
                print(f"⚠️  Warning: Could not fetch user leads count: {e}")
                # Keep the total_users from platform_stats if user leads service fails
            
            return jsonify({
                'success': True,
                'metrics': platform_stats
            })
        else:
            print(f"❌ Error fetching platform stats: {stats_result.get('error')}")
            return jsonify({'success': False, 'error': stats_result.get('error')}), 500
    except Exception as e:
        print(f"❌ Error fetching metrics: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# User Leads endpoints (collecting name/email without authentication)
# ============================================================================

@app.route('/api/users/collect', methods=['POST'])
def collect_user_info():
    """Collect user information (name and email) without authentication"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        # Validate required fields
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        
        if not name:
            return jsonify({'success': False, 'error': 'Name is required'}), 400
        
        if not email:
            return jsonify({'success': False, 'error': 'Email is required'}), 400
        
        # Basic email validation
        if '@' not in email or '.' not in email:
            return jsonify({'success': False, 'error': 'Invalid email format'}), 400
        
        # Create or update user lead
        result = user_leads_service.create_or_update_user(name, email)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'user_id': result['user_id']
            }), 201 if 'created' in result['message'] else 200
        else:
            return jsonify({'success': False, 'error': result.get('error', 'Failed to save user information')}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/users/<user_id>', methods=['GET'])
def get_user_info(user_id):
    """Get user information by user_id"""
    try:
        result = user_leads_service.get_user_by_id(user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'user': result['data']
            })
        else:
            return jsonify({'success': False, 'error': result['error']}), 404
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# Workflow endpoints (no authentication required for MVP)
# ============================================================================

@app.route('/api/workflows', methods=['GET', 'POST', 'OPTIONS'])
def workflows():
    """Handle workflows - list (GET) or create (POST)"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'success': True}), 200
    
    if request.method == 'GET':
        return list_workflows()
    elif request.method == 'POST':
        return create_workflow()

def list_workflows():
    """List all workflows for a user (requires user_id)"""
    try:
        user_id = request.args.get('user_id')
        
        # Require user_id for MVP
        if not user_id:
            return jsonify({
                'success': False,
                'error': 'user_id is required'
            }), 400
        
        status_filter = request.args.get('status')
        
        # Don't hydrate configurations for list view - only return metadata
        result = dynamodb_service.list_workflows(user_id, status_filter, hydrate=False)
        
        if result['success']:
            workflows = result['workflows']
            
            # Workflows from DynamoDB already contain only metadata (configurations stored in S3)
            # agent_count is already calculated from agent_ids
            # Return workflows as-is (already lightweight)
            return jsonify({
                'success': True,
                'workflows': workflows,
                'count': result['count']
            })
        else:
            print(f"❌ DynamoDB error: {result['error']}")
            return jsonify({'success': False, 'error': result['error']}), 500
            
    except Exception as e:
        print(f"❌ Exception in list_workflows: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

def create_workflow():
    """Create a new workflow (MVP - supports both single and multi-agent)"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        # Require user_id for MVP
        if not data.get('user_id'):
            return jsonify({'success': False, 'error': 'user_id is required'}), 400
        
        if not data.get('name'):
            return jsonify({'success': False, 'error': 'Workflow name is required'}), 400
        
        user_id = data.get('user_id')
        
        # Support both single_agent and multi_agent workflows
        workflow_type = data.get('type', 'single_agent')
        if workflow_type not in ['single_agent', 'multi_agent']:
            return jsonify({
                'success': False,
                'error': 'Invalid workflow type. Must be single_agent or multi_agent'
            }), 400
        
        data['type'] = workflow_type
        
        # Ensure status is set (default to 'private' for MVP)
        if 'status' not in data:
            data['status'] = 'private'
        
        print(f"[CREATE_WORKFLOW] Creating workflow: {data.get('name')} (type: {workflow_type}, status: {data.get('status')})")
        
        result = dynamodb_service.create_workflow(user_id, data)
        
        if result['success']:
            print(f"✅ Workflow created successfully: {result['data'].get('workflow_id')}")
            print(f"   Type: {result['data'].get('type')}, Status: {result['data'].get('status')}")
            print(f"   Agents: {len(result['data'].get('configuration', {}).get('agents', []))}")
            
            # Increment workflow count for the user
            user_leads_service.increment_workflow_count(user_id)
            
            return jsonify({
                'success': True,
                'message': 'Workflow created successfully',
                'workflow': result['data']
            }), 201
        else:
            print(f"❌ Failed to create workflow: {result['error']}")
            return jsonify({'success': False, 'error': result['error']}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/workflows/<workflow_id>', methods=['GET', 'PUT', 'DELETE', 'OPTIONS'])
def workflow_detail(workflow_id):
    """Handle single workflow operations"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'success': True}), 200
    
    if request.method == 'GET':
        return get_workflow(workflow_id)
    elif request.method == 'PUT':
        return update_workflow(workflow_id)
    elif request.method == 'DELETE':
        return delete_workflow(workflow_id)

def get_workflow(workflow_id):
    """Get a specific workflow"""
    try:
        user_id = request.args.get('user_id')
        
        result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'workflow': result['data']
            })
        else:
            return jsonify({'success': False, 'error': result['error']}), 404
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def update_workflow(workflow_id):
    """Update a workflow"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        user_id = data.get('user_id', 'anonymous')
        
        # Validate workflow type if provided
        if 'type' in data and data['type'] not in ['single_agent', 'multi_agent']:
            return jsonify({
                'success': False,
                'error': 'Invalid workflow type. Must be single_agent or multi_agent'
            }), 400
        
        print(f"[UPDATE_WORKFLOW] Updating workflow {workflow_id}")
        if 'configuration' in data:
            agents = data.get('configuration', {}).get('agents', [])
            print(f"   Agents in update: {len(agents)}")
        
        result = dynamodb_service.update_workflow(user_id, workflow_id, data)
        
        if result['success']:
            print(f"✅ Workflow updated successfully: {workflow_id}")
            if result['data'].get('configuration', {}).get('agents'):
                print(f"   Agents: {len(result['data']['configuration']['agents'])}")
            return jsonify({
                'success': True,
                'message': 'Workflow updated successfully',
                'workflow': result['data']
            })
        else:
            print(f"❌ Failed to update workflow: {result['error']}")
            return jsonify({'success': False, 'error': result['error']}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def delete_workflow(workflow_id):
    """Delete a workflow"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        result = dynamodb_service.delete_workflow(user_id, workflow_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message']
            })
        else:
            return jsonify({'success': False, 'error': result['error']}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Duplicate a workflow
@app.route('/api/workflows/<workflow_id>/duplicate', methods=['POST'])
def duplicate_workflow(workflow_id):
    """Duplicate an existing workflow. Optionally accept a new name."""
    try:
        data = request.get_json(silent=True) or {}
        user_id = data.get('user_id', 'anonymous')
        new_name = data.get('name')
        
        result = dynamodb_service.duplicate_workflow(user_id, workflow_id, new_name)

        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Workflow duplicated successfully',
                'workflow_id': result.get('workflow_id')
            }), 201
        else:
            return jsonify({'success': False, 'error': result.get('error', 'Failed to duplicate workflow')}), 400

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Utility endpoint to backfill types (admin/dev use)
@app.route('/api/workflows/backfill-types', methods=['POST'])
def backfill_workflow_types():
    """Backfill legacy workflow items to ensure type is 'single_agent' or 'multi_agent'."""
    try:
        result = dynamodb_service.backfill_workflow_types()
        status = 200 if result.get('success') else 500
        return jsonify(result), status
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/workflows/backfill', methods=['POST'])
def backfill_workflows():
    """Backfill workflows to normalize type and populate builder state from configuration."""
    try:
        result = dynamodb_service.backfill_workflows()
        status = 200 if result.get('success') else 500
        return jsonify(result), status
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================================================================
# Error handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    print("=" * 70)
    print("🚀 WeWake Agent Studio Backend API - MVP Edition")
    print("=" * 70)
    print("✅ Authentication: DISABLED (collecting name/email only)")
    print("✅ Mode: Single Agent Only")
    print("✅ User Leads Collection: ENABLED")
    print("=" * 70)
    
    app.run(debug=True, host='0.0.0.0', port=5001) 