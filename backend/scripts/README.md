# Backend Scripts

This directory contains utility, testing, debugging, and database management scripts for the WeWake AgentStudio backend.

## Directory Structure

```
scripts/
├── database/     # Database setup and management scripts
├── debugging/    # Debugging and inspection scripts
├── testing/      # Test scripts for various features
└── utilities/    # General utility and fix scripts
```

## Database Scripts (`database/`)

Scripts for managing DynamoDB tables and data:

- `deploy_tables.py` - Deploy all required DynamoDB tables
- `create_library_table.py` - Create the library table
- `create_marketplace_table.py` - Create the marketplace table
- `clean_database.py` - Clean up database entries
- `clear_*.py` - Various database clearing utilities
- `delete_all_workflows.py` - Delete all workflows from database

**Usage:**
```bash
cd backend
source venv/bin/activate
python scripts/database/deploy_tables.py
```

## Debugging Scripts (`debugging/`)

Scripts for debugging specific workflows and configurations:

- `check_*.py` - Inspect specific workflow configurations
- `debug_*.py` - Debug agent generation and structure issues

**Usage:**
```bash
python scripts/debugging/check_bib1_workflow.py
python scripts/debugging/debug_agent_generation.py
```

## Testing Scripts (`testing/`)

Comprehensive test scripts for all platform features:

- `test_marketplace*.py` - Marketplace functionality tests
- `test_multi_agent*.py` - Multi-agent workflow tests
- `test_workflow*.py` - Workflow creation and management tests
- `test_codegen.py` - Code generation engine tests
- `test_complete_flow.py` - End-to-end flow tests

**Usage:**
```bash
python scripts/testing/test_marketplace.py
python scripts/testing/test_complete_flow.py
```

## Utility Scripts (`utilities/`)

General utilities and fix scripts:

- `fix_*.py` - Various bug fixes and corrections
- `get_*.py` - Data retrieval utilities
- `list_*.py` - Listing and search utilities
- `update_*.py` - Update and migration scripts
- `verify_*.py` - Verification utilities
- `*.json` - Configuration and data files
- `*.patch` - Patch files for fixes

**Usage:**
```bash
python scripts/utilities/list_all_agents.py
python scripts/utilities/verify_imports.py
```

## Running Scripts

All scripts should be run from the backend directory with the virtual environment activated:

```bash
cd backend
source venv/bin/activate
python scripts/<category>/<script_name>.py
```

## Notes

- Most scripts require AWS credentials configured in `.env`
- Database scripts may modify production data - use with caution
- Test scripts are safe to run and won't affect production data
- Debugging scripts are read-only inspection tools
