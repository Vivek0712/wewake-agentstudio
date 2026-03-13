# WeWake Agent Studio Backend

Backend API for the WeWake Agent Studio platform with guest user identification (Name and Email) and DynamoDB workflow storage.

## Features

- **User Identification**: Guest users identified by Name and Email only (no authentication)
- **Workflows**: Full CRUD operations for agentic workflows stored in DynamoDB
- **Agent Management**: Basic agent operations (mock data for now)
- **Cross-Origin Support**: CORS enabled for frontend integration

## Setup

### Prerequisites

- Python 3.8+
- AWS CLI configured with appropriate credentials
- User identification via Name and Email (stored in `user-leads` DynamoDB table)

### Installation

1. **Clone and navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure AWS credentials** (if not already done):
   ```bash
   aws configure
   # Enter your AWS Access Key ID, Secret Access Key, and region (us-east-1)
   ```

### Running the Server

1. **Start the Flask development server**:
   ```bash
   python app.py
   ```

2. **Server will run on**: `http://localhost:5000`

## DynamoDB Setup

The application automatically creates a DynamoDB table named `dev-agentic-workflows` with the following schema:

- **Partition Key**: `user_id` (String) - Unique user identifier (UUID)
- **Sort Key**: `workflow_id` (String) - UUID for each workflow
- **Global Secondary Index**: `status-index` for filtering by workflow status

### Table Structure

```json
{
  "user_id": "user-uuid",
  "workflow_id": "workflow-uuid",
  "name": "My Workflow",
  "description": "Workflow description",
  "status": "draft|published|private",
  "configuration": {},
  "created_at": "2025-01-26T10:30:00Z",
  "updated_at": "2025-01-26T10:30:00Z",
  "version": "1.0.0"
}
```

## API Endpoints

### Authentication Required

All workflow endpoints require a valid JWT token in the Authorization header:
```
Authorization: Bearer <jwt-token>
```

### Workflow Endpoints

- **GET** `/api/workflows/v2` - List all workflows for authenticated user
- **POST** `/api/workflows/v2` - Create a new workflow
- **GET** `/api/workflows/v2/<workflow_id>` - Get specific workflow
- **PUT** `/api/workflows/v2/<workflow_id>` - Update workflow
- **DELETE** `/api/workflows/v2/<workflow_id>` - Delete workflow
- **POST** `/api/workflows/v2/<workflow_id>/duplicate` - Duplicate workflow

### Other Endpoints

- **GET** `/` - Health check
- **POST** `/api/users/collect` - Collect user information (Name and Email)

## Development

### Project Structure

```
backend/
├── src/                    # Source code
│   ├── api/               # API routes
│   ├── services/          # Business logic
│   ├── codegen/           # Code generation engine
│   └── config/            # Configuration
├── scripts/               # Utility scripts
│   ├── database/          # Database management (9 scripts)
│   ├── debugging/         # Debugging tools (14 scripts)
│   ├── testing/           # Test scripts (45 scripts)
│   └── utilities/         # General utilities (22 scripts)
├── app.py                 # Flask application
└── requirements.txt       # Dependencies
```

### Running Scripts

All scripts should be run from the backend directory with the virtual environment activated:

```bash
cd backend
source venv/bin/activate

# Database scripts
python scripts/database/deploy_tables.py create
python scripts/database/clear_all_workflows.py

# Testing scripts
python scripts/testing/test_marketplace.py
python scripts/testing/test_complete_flow.py

# Debugging scripts
python scripts/debugging/debug_agent_generation.py
python scripts/debugging/check_bib1_workflow.py

# Utility scripts
python scripts/utilities/list_all_agents.py
python scripts/utilities/verify_imports.py
```

See `scripts/README.md` for complete documentation of all available scripts.

### Switching Environments

To switch from `dev-agentic-workflows` to `prod-agentic-workflows`:

1. **Update table name in `dynamodb_service.py`**:
   ```python
   def __init__(self, region_name='us-east-1', table_name='prod-agentic-workflows'):
   ```

2. **Restart the server**

### Testing

Test the API endpoints using curl or Postman:

```bash
# Health check
curl http://localhost:5000/

# List workflows (requires user_id)
curl "http://localhost:5000/api/workflows?user_id=<user_id>"
```

## Security

- Users are identified by Name and Email stored in `user-leads` table
- User data is isolated by `user_id`
- CORS is configured for frontend origin only
- DynamoDB uses IAM roles for access control

## Troubleshooting

### Common Issues

1. **DynamoDB Access Denied**:
   - Check AWS credentials: `aws sts get-caller-identity`
   - Ensure user has DynamoDB permissions

2. **User Not Found**:
   - Ensure user has provided Name and Email via UserInfoModal
   - Check `user-leads` table for user record

3. **CORS Issues**:
   - Ensure frontend runs on `http://localhost:3000`
   - Check CORS configuration in `app.py` 