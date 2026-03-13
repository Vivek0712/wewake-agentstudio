---
inclusion: always
---

# WeWake AgentStudio - Project Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend (React)                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Homepage │  │ Studio   │  │ Library  │  │Marketplace│   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘   │
│       │             │              │             │          │
│       └─────────────┴──────────────┴─────────────┘          │
│                         │                                    │
│                    API Calls                                 │
└─────────────────────────┼────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    Backend (Flask/Python)                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                    API Routes                         │  │
│  │  /api/workflows  /api/marketplace  /api/library      │  │
│  └────────────────────┬─────────────────────────────────┘  │
│                       │                                     │
│  ┌────────────────────┴─────────────────────────────────┐  │
│  │                   Services Layer                      │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │  │
│  │  │ Workflow │  │Marketplace│  │  Code Generator  │  │  │
│  │  │ Service  │  │ Service   │  │                  │  │  │
│  │  └────┬─────┘  └────┬──────┘  └────────┬─────────┘  │  │
│  └───────┼─────────────┼──────────────────┼────────────┘  │
│          │             │                  │                │
│          ▼             ▼                  ▼                │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Storage Services                         │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐          │  │
│  │  │ DynamoDB │  │    S3    │  │   IAM    │          │  │
│  │  └──────────┘  └──────────┘  └──────────┘          │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                      AWS Services                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Bedrock  │  │AgentCore │  │  Lambda  │  │CloudWatch│   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
wewake-agentstudio/
├── backend/                    # Python Flask backend
│   ├── src/
│   │   ├── api/               # API routes
│   │   │   └── routes/
│   │   │       ├── agent_routes.py
│   │   │       ├── workflow_routes.py
│   │   │       ├── marketplace_routes.py
│   │   │       └── library_routes.py
│   │   ├── services/          # Business logic
│   │   │   ├── agent_service.py
│   │   │   ├── dynamodb_service.py
│   │   │   ├── marketplace_service.py
│   │   │   ├── library_service.py
│   │   │   └── strands_code_generator_v2.py
│   │   ├── codegen/           # Code generation engine
│   │   │   ├── config/        # Configuration schemas
│   │   │   ├── generators/    # Code generators
│   │   │   ├── templates/     # Code templates
│   │   │   └── utils/         # Helper utilities
│   │   └── config/            # App configuration
│   ├── app.py                 # Flask application entry
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # Environment variables
│
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── components/        # React components
│   │   │   ├── AgentBuilder/
│   │   │   ├── workflows/
│   │   │   ├── Marketplace/
│   │   │   ├── Library/
│   │   │   └── ui/
│   │   ├── services/          # API services
│   │   │   └── api/
│   │   │       ├── agentApi.js
│   │   │       ├── workflowApi.js
│   │   │       ├── marketplaceApi.js
│   │   │       └── libraryApi.js
│   │   ├── pages/             # Page components
│   │   ├── utils/             # Utility functions
│   │   ├── App.js             # Main app component
│   │   └── index.js           # Entry point
│   ├── package.json           # Node dependencies
│   └── .env                   # Environment variables
│
├── specs/                      # Feature specifications
├── .kiro/                      # Kiro configuration
│   ├── specs/                 # Detailed specs
│   ├── hooks/                 # Development hooks
│   └── steering/              # Development guidelines
│
└── README.md                   # Project documentation
```

## Data Flow

### Agent Creation Flow

```
User Input (Frontend)
    ↓
Agent Builder Component
    ↓
Validation & State Management
    ↓
POST /api/workflows
    ↓
Workflow Service (Backend)
    ↓
Code Generator Service
    ↓
Generate Strands Code
    ↓
Store in DynamoDB
    ↓
Return Configuration + Code
    ↓
Display to User
```

### Marketplace Publishing Flow

```
User Workflow (Frontend)
    ↓
Publish Modal
    ↓
Add Metadata (tags, category, etc.)
    ↓
POST /api/marketplace/publish
    ↓
Marketplace Service (Backend)
    ↓
Sanitize Configuration (remove secrets)
    ↓
Store in DynamoDB (marketplace-items)
    ↓
Return Success
    ↓
Update UI
```

### Code Generation Flow

```
Agent Configuration
    ↓
AgentConfig.from_dict()
    ↓
Validate Configuration
    ↓
AgentCodeGenerator.generate()
    ↓
├─ Generate agent.py (agent_template)
├─ Generate tools.py (tools_template)
├─ Generate main.py (file_generators)
├─ Generate requirements.txt
├─ Generate .env
├─ Generate utils/ files
└─ Generate README.md
    ↓
ProjectStructure (dict of files)
    ↓
Return to API
    ↓
Store in S3 (optional)
    ↓
Return to Frontend
```

## Component Responsibilities

### Frontend Components

**HomePage**
- Display platform metrics
- Quick action buttons
- Navigation to main features

**WorkflowsDashboard**
- List user's workflows
- Create new workflows
- Edit/delete workflows
- Publish to library/marketplace

**AgentBuilder**
- Step-by-step wizard
- Model configuration
- Tool selection
- Memory setup
- Code generation

**Marketplace**
- Browse public items
- Search and filter
- Fork items
- Like system

**Library**
- Private item storage
- Organization
- Publish to marketplace

### Backend Services

**AgentService**
- Agent CRUD operations
- Agent validation
- Agent execution (future)

**WorkflowService**
- Workflow CRUD operations
- Workflow validation
- Multi-agent orchestration

**MarketplaceService**
- Publishing
- Discovery
- Forking
- Statistics

**LibraryService**
- Private storage
- Organization
- Sharing

**CodeGeneratorService**
- Configuration parsing
- Code generation
- Template rendering
- File packaging

**DynamoDBService**
- Database operations
- Query optimization
- Error handling

## API Endpoints

### Workflows

```
GET    /api/workflows              # List user workflows
POST   /api/workflows              # Create workflow
GET    /api/workflows/:id          # Get workflow
PUT    /api/workflows/:id          # Update workflow
DELETE /api/workflows/:id          # Delete workflow
POST   /api/workflows/:id/duplicate # Duplicate workflow
POST   /api/workflows/:id/export   # Export code
```

### Marketplace

```
GET    /api/marketplace/items      # List public items
POST   /api/marketplace/publish    # Publish item
GET    /api/marketplace/items/:id  # Get item details
POST   /api/marketplace/items/:id/fork # Fork item
POST   /api/marketplace/items/:id/like # Like item
GET    /api/marketplace/search     # Search items
GET    /api/marketplace/stats      # Get statistics
```

### Library

```
GET    /api/library/items          # List private items
POST   /api/library/items          # Add to library
GET    /api/library/items/:id      # Get item
PUT    /api/library/items/:id      # Update item
DELETE /api/library/items/:id      # Delete item
POST   /api/library/items/:id/publish # Publish to marketplace
```

### Users

```
POST   /api/users/collect          # Collect user info
GET    /api/users/:id              # Get user info
GET    /api/public/metrics         # Get platform metrics
```

## Database Schema

### DynamoDB Tables

**dev-agentic-workflows**
```
Partition Key: user_id (String)
Sort Key: workflow_id (String)
GSI: status-index (status)

Attributes:
- name, description, type, status
- configuration (Map)
- created_at, updated_at
```

**user-leads**
```
Partition Key: user_id (String)
GSI: email-index (email)

Attributes:
- name, email
- workflows_created, visit_count
- created_at, updated_at
```

**marketplace-items**
```
Partition Key: item_id (String)
GSI: type-index (type)
GSI: category-index (category)

Attributes:
- name, description, type, category
- content (Map), tags (List)
- downloads, likes
- visibility, status
- created_at, updated_at
```

**user_library**
```
Partition Key: user_id (String)
Sort Key: item_id (String)

Attributes:
- name, description, type
- content (Map)
- created_at, updated_at
```

## Security Architecture

### Authentication
- Session-based (MVP)
- JWT tokens (future)
- User identification by email

### Authorization
- User-scoped data access
- Private vs public visibility
- Owner-only modifications

### Data Protection
- Input sanitization
- SQL injection prevention
- XSS protection
- CSRF tokens (future)

### AWS Security
- IAM roles for services
- Secrets Manager for credentials
- VPC for Lambda functions
- Security groups

## Scalability Considerations

### Backend
- Stateless API design
- Connection pooling
- Caching (Redis future)
- Async operations

### Frontend
- Code splitting
- Lazy loading
- Image optimization
- CDN for static assets

### Database
- DynamoDB auto-scaling
- Efficient indexing
- Pagination
- Batch operations

### AWS Services
- Lambda auto-scaling
- API Gateway throttling
- CloudFront CDN
- S3 for static content

## Monitoring and Observability

### Logging
- CloudWatch Logs
- Structured logging
- Error tracking
- Audit trails

### Metrics
- Custom CloudWatch metrics
- API latency
- Error rates
- User activity

### Tracing
- X-Ray (future)
- Request tracking
- Performance profiling

### Alerting
- CloudWatch Alarms
- Error thresholds
- Performance degradation
- Cost anomalies

## Development Workflow

### Local Development
1. Start backend: `cd backend && python app.py`
2. Start frontend: `cd frontend && npm start`
3. Access at: http://localhost:3000

### Testing
1. Backend tests: `cd backend && pytest`
2. Frontend tests: `cd frontend && npm test`
3. Integration tests: Run both servers

### Deployment
1. Backend: Deploy to EC2/Lambda
2. Frontend: Build and deploy to S3+CloudFront
3. Database: DynamoDB tables in AWS
4. Monitoring: CloudWatch dashboards

## Key Design Decisions

### Why Flask?
- Lightweight and flexible
- Easy AWS integration
- Python ecosystem for AI/ML

### Why React?
- Component-based architecture
- Rich ecosystem
- Great developer experience

### Why DynamoDB?
- Serverless and scalable
- Pay-per-use pricing
- Fast key-value access

### Why Strands SDK?
- Purpose-built for agents
- AWS integration
- Multi-agent support

### Why Bedrock?
- Managed LLM service
- Multiple model options
- Enterprise features (guardrails, etc.)
