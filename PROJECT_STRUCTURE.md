# WeWake AgentStudio - Project Structure

Complete directory structure and organization guide.

## 📁 Root Directory

```
wewake-agentstudio/
├── .git/                       # Git repository
├── .gitignore                  # Git ignore rules
├── .venv/                      # Python virtual environment
├── .vscode/                    # VS Code settings
├── README.md                   # Main project documentation
├── PROJECT_STRUCTURE.md        # This file
├── env.example                 # Environment template
├── requirements.txt            # Root Python dependencies
│
├── backend/                    # Backend application
├── frontend/                   # Frontend application
├── .kiro/                      # Kiro AI development system
├── scripts/                    # Utility scripts
├── data/                       # Data exports and samples
├── logs/                       # Application logs
└── specs/                      # Original specifications
```

## 🔧 Backend (`backend/`)

Python Flask backend with code generation engine.

```
backend/
├── src/                        # Source code
│   ├── api/                    # API routes
│   │   └── routes/
│   │       ├── agent_routes.py
│   │       ├── dashboard_routes.py
│   │       ├── marketplace_routes.py
│   │       └── library_routes.py
│   │
│   ├── services/               # Business logic
│   │   ├── agent_service.py
│   │   ├── dynamodb_service.py
│   │   ├── marketplace_service.py
│   │   ├── library_service.py
│   │   ├── user_leads_service.py
│   │   └── strands_code_generator_v2.py
│   │
│   ├── codegen/                # Code generation engine
│   │   ├── config/             # Configuration schemas
│   │   ├── generators/         # Code generators
│   │   ├── templates/          # Code templates
│   │   └── utils/              # Helper utilities
│   │
│   └── config/                 # App configuration
│       └── settings.py
│
├── scripts/                    # Backend utility scripts
│   ├── database/               # Database management (9 scripts)
│   ├── debugging/              # Debugging tools (14 scripts)
│   ├── testing/                # Test scripts (45 scripts)
│   ├── utilities/              # General utilities (25 scripts)
│   └── README.md               # Scripts documentation
│
├── data/                       # Backend data files
├── logs/                       # Backend logs
├── test_output/                # Test output files
├── venv/                       # Python virtual environment
├── .env                        # Environment variables (not in git)
├── app.py                      # Flask application entry
├── README.md                   # Backend documentation
├── requirements.txt            # Python dependencies
├── TESTING.md                  # Testing documentation
└── VALIDATION_COMPLETE.md      # Validation status
```

## 🎨 Frontend (`frontend/`)

React frontend with visual agent builder.

```
frontend/
├── public/                     # Static assets
│   ├── index.html
│   └── favicon.ico
│
├── src/                        # React source code
│   ├── components/             # React components
│   │   ├── AgentBuilder/       # Agent builder wizard
│   │   ├── workflows/          # Workflow management
│   │   ├── Marketplace/        # Marketplace browsing
│   │   ├── Library/            # Library management
│   │   ├── ui/                 # Reusable UI components
│   │   └── UserInfoModal.js    # User info collection
│   │
│   ├── services/               # API services
│   │   └── api/
│   │       ├── agentApi.js
│   │       ├── workflowApi.js
│   │       ├── marketplaceApi.js
│   │       └── libraryApi.js
│   │
│   ├── pages/                  # Page components
│   ├── utils/                  # Utility functions
│   ├── App.js                  # Main app component
│   ├── App.css                 # Global styles
│   ├── index.js                # Entry point
│   └── index.css               # Base styles
│
├── scripts/                    # Frontend utility scripts
│   └── testing/                # Test scripts (2 scripts)
│
├── logs/                       # Frontend logs
├── build/                      # Production build (generated)
├── node_modules/               # NPM dependencies (generated)
├── .env                        # Environment variables (not in git)
├── .gitignore                  # Frontend git ignore
├── package.json                # Node dependencies
├── package-lock.json           # Dependency lock file
├── postcss.config.js           # PostCSS configuration
├── tailwind.config.js          # Tailwind CSS config
└── README.md                   # Frontend documentation
```

## 🤖 Kiro AI System (`.kiro/`)

AI-assisted development system with specs, hooks, and guidelines.

```
.kiro/
├── specs/                      # Feature specifications (125+ specs)
│   ├── README.md               # Specs overview
│   ├── SPEC_INDEX.md           # Complete catalog
│   │
│   ├── agent-builder-visual-canvas/
│   │   └── requirements.md     # EARS format requirements
│   │
│   ├── code-generation-engine/
│   │   └── requirements.md
│   │
│   ├── marketplace-discovery/
│   │   └── requirements.md
│   │
│   └── [122+ more specs...]
│
├── hooks/                      # Development automation (6 hooks)
│   ├── on-save-run-tests.json
│   ├── on-save-lint-code.json
│   ├── on-session-start-setup-check.json
│   ├── on-agent-execution-complete-log-metrics.json
│   ├── manual-spell-check-docs.json
│   └── manual-generate-api-docs.json
│
├── steering/                   # Development guidelines (5 files)
│   ├── python-coding-standards.md
│   ├── react-coding-standards.md
│   ├── aws-integration-guide.md
│   ├── strands-sdk-patterns.md
│   └── project-architecture.md
│
├── settings/                   # IDE settings
├── INDEX.md                    # Quick navigation
├── IMPLEMENTATION_GUIDE.md     # Development reference
└── COMPLETE_SUMMARY.md         # Executive summary
```

## 📜 Scripts (`scripts/`)

Deployment scripts for the platform.

```
scripts/
├── deployment/                 # Deployment scripts (8 scripts)
│   ├── setup_mvp.sh
│   ├── start_mvp.sh
│   ├── restart_mvp.sh
│   ├── deploy.sh
│   ├── deploy_ec2_production.sh
│   ├── check_deployment_status.sh
│   ├── configure_domain.sh
│   └── setup_domain.sh
│
├── utilities/                  # Helper scripts (4 scripts)
│   ├── fetch_all_emails.py
│   ├── fetch_all_users_data.py
│   ├── remove_env_sections.py
│   └── rss_summarizer_agent.py
│
├── testing/                    # Test scripts (3 scripts)
│   ├── test_homepage_metrics.py
│   ├── test_comprehensive_workflow_creation.py
│   └── test_workflow_creation_debug.py
│
└── README.md                   # Scripts documentation
```

Note: Backend-specific scripts (93 files) are in `backend/scripts/`

## 📊 Data (`data/`)

Data exports, samples, and test data.

```
data/
├── all_user_data_export.json   # User data export
├── mvp_agents_with_users.json  # MVP agent configs
├── user_pool_output.json       # Cognito config
├── user_pool_client_output.json
├── user_pool_client_output2.json
├── .gitkeep                    # Keep directory in git
└── README.md                   # Data documentation
```

## 📝 Logs (`logs/`)

Application logs for debugging and monitoring.

```
logs/
├── backend.log                 # Backend logs
├── frontend.log                # Frontend logs
├── .gitkeep                    # Keep directory in git
└── README.md                   # Logs documentation
```



## 🔑 Key Files

### Configuration Files

- **`.gitignore`** - Git ignore rules
- **`env.example`** - Environment variable template
- **`requirements.txt`** - Root Python dependencies
- **`backend/requirements.txt`** - Backend dependencies
- **`frontend/package.json`** - Frontend dependencies

### Documentation Files

- **`README.md`** - Main project documentation
- **`PROJECT_STRUCTURE.md`** - This file
- **`.kiro/INDEX.md`** - Quick navigation guide
- **`.kiro/IMPLEMENTATION_GUIDE.md`** - Development reference
- **`.kiro/COMPLETE_SUMMARY.md`** - Executive summary

### Entry Points

- **`backend/app.py`** - Backend Flask application
- **`frontend/src/index.js`** - Frontend React application
- **`scripts/deployment/start_mvp.sh`** - Quick start script

## 📦 Dependencies

### Backend (Python)

- Flask 3.0 - Web framework
- boto3 - AWS SDK
- pytest - Testing framework
- flake8 - Linting

### Frontend (JavaScript)

- React 18 - UI framework
- React Router 6 - Routing
- Tailwind CSS - Styling
- Monaco Editor - Code editor

## 🗄️ Database

### DynamoDB Tables

- **dev-agentic-workflows** - User workflows
- **user-leads** - User information
- **marketplace-items** - Published items
- **user_library** - Private items

## 🚀 Quick Navigation

- **Start here**: `README.md`
- **Development guide**: `.kiro/IMPLEMENTATION_GUIDE.md`
- **All specs**: `.kiro/specs/SPEC_INDEX.md`
- **Coding standards**: `.kiro/steering/`
- **API docs**: `backend/README.md`
- **Scripts**: `scripts/README.md`

## 📊 Statistics

- **Total Specifications**: 125+ (all in `.kiro/specs/`)
- **Backend Source Files**: 4 core files (app.py + src/)
- **Backend Scripts**: 93 utility/test/debug scripts (organized in `backend/scripts/`)
- **Frontend Source Files**: ~80 JavaScript files
- **Root Scripts**: 15 deployment/utility scripts
- **Documentation**: 25+ markdown files
- **Hooks**: 6 development automation hooks
- **Steering Files**: 5 coding standards and guidelines

## 🔄 Updates

This structure is maintained and updated as the project evolves. Last updated: March 13, 2026.

---

For detailed information about any component, see the README.md file in that directory.
