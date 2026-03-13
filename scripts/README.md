# Scripts Directory

Utility scripts for development, deployment, and testing.

## Directory Structure

```
scripts/
├── deployment/         # Deployment and setup scripts
├── utilities/          # Helper and utility scripts
└── testing/            # Test scripts
```

## Deployment Scripts

Located in `deployment/`:

- **setup_mvp.sh** - Initial setup for MVP environment
- **start_mvp.sh** - Start backend and frontend services
- **restart_mvp.sh** - Restart services
- **deploy.sh** - Deploy to development environment
- **deploy_ec2_production.sh** - Deploy to production EC2
- **check_deployment_status.sh** - Check deployment health
- **configure_domain.sh** - Configure custom domain
- **setup_domain.sh** - Setup domain DNS

### Usage

```bash
# Initial setup
./scripts/deployment/setup_mvp.sh

# Start services
./scripts/deployment/start_mvp.sh

# Deploy to production
./scripts/deployment/deploy_ec2_production.sh
```

## Utility Scripts

Located in `utilities/`:

- **fetch_all_emails.py** - Export user emails from DynamoDB
- **fetch_all_users_data.py** - Export complete user data
- **remove_env_sections.py** - Clean environment files
- **rss_summarizer_agent.py** - Example RSS summarizer agent

### Usage

```bash
# Export user data
python scripts/utilities/fetch_all_users_data.py

# Export emails only
python scripts/utilities/fetch_all_emails.py
```

## Testing Scripts

Located in `testing/`:

- **test_homepage_metrics.py** - Test homepage metrics API
- **test_comprehensive_workflow_creation.py** - Test workflow creation
- **test_workflow_creation_debug.py** - Debug workflow creation
- **test_caching_toggles.js** - Test caching configuration
- **test_reasoning_constraints.js** - Test reasoning constraints

### Usage

```bash
# Run specific test
python scripts/testing/test_homepage_metrics.py

# Run JavaScript tests
node scripts/testing/test_caching_toggles.js
```

## Best Practices

1. **Make scripts executable**: `chmod +x script.sh`
2. **Use absolute paths**: Reference files from workspace root
3. **Add error handling**: Check exit codes and handle failures
4. **Document parameters**: Add help text for script arguments
5. **Test before committing**: Verify scripts work in clean environment

## Adding New Scripts

1. Choose appropriate directory (deployment/utilities/testing)
2. Create script with descriptive name
3. Add shebang line (`#!/bin/bash` or `#!/usr/bin/env python3`)
4. Make executable: `chmod +x script_name.sh`
5. Document in this README
6. Test thoroughly

## Environment Variables

Scripts may require environment variables:

- **AWS_REGION** - AWS region (default: us-east-1)
- **AWS_ACCESS_KEY_ID** - AWS access key
- **AWS_SECRET_ACCESS_KEY** - AWS secret key
- **DATABASE_ENV** - Database environment (development/production)

Set these in `.env` files or export before running scripts.

## Troubleshooting

### Script won't execute
```bash
chmod +x scripts/deployment/script_name.sh
```

### AWS credentials not found
```bash
aws configure
# or
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
```

### Python module not found
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

## Support

For issues with scripts, check:
1. Script has execute permissions
2. Required environment variables are set
3. Dependencies are installed
4. AWS credentials are configured

See main README.md for additional support resources.
