# WeWake Agent Studio - MVP Deployment Guide

## 🎯 Overview

This guide covers deploying the WeWake Agent Studio MVP without authentication. The MVP collects user name/email information and only supports single-agent workflows.

## 📋 Prerequisites

### AWS Account Setup
- AWS Account with programmatic access
- AWS CLI configured with credentials
- Permissions for:
  - DynamoDB (create/manage tables)
  - EC2 (if deploying on EC2)
  - IAM (for service roles)

### Required Software
- Python 3.9+
- Node.js 16+
- npm or yarn
- Git

## 🏗️ Architecture

### MVP Components
1. **Frontend**: React application (no authentication)
2. **Backend**: Flask API (no Cognito)
3. **Database**: DynamoDB tables
4. **User Collection**: Simple name/email capture

### Database Tables
- `user-leads` - Stores user name/email
- `dev-agentic-workflows` - Stores workflows
- `library` - Published library items
- `marketplace` - Marketplace agents
- `user-dashboard-stats` - User statistics
- `agents` - Agent configurations
- `tools` - Tool configurations

## 🚀 Deployment Steps

### Step 1: Clone and Setup Repository

```bash
# Clone the repository
git clone <repository-url>
cd wewake-agentstudio

# Checkout the MVP branch
git checkout mvp-no-auth-deployment
```

### Step 2: Configure AWS Credentials

Create or update `.env` file in the backend directory:

```bash
# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here

# Backend Configuration
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=your-secret-key-here

# Database Configuration
DATABASE_ENV=production

# CORS Configuration (update with your domain)
CORS_ORIGINS=http://localhost:3000,https://your-domain.com

# API Configuration
API_URL=http://localhost:5001
```

### Step 3: Deploy Database Tables

```bash
# Navigate to backend directory
cd backend

# Activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Deploy DynamoDB tables
python deploy_tables.py create

# Verify tables were created
python deploy_tables.py verify
```

### Step 4: Deploy Backend

#### Option A: Local Development

```bash
# From backend directory
python app.py
```

The API will be available at `http://localhost:5001`

#### Option B: EC2 Deployment

```bash
# SSH into EC2 instance
ssh -i your-key.pem ec2-user@your-instance-ip

# Clone repository
git clone <repository-url>
cd wewake-agentstudio/backend
git checkout mvp-no-auth-deployment

# Setup Python environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env with your AWS credentials

# Run with gunicorn (production)
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5001 app:app

# Or setup as systemd service
sudo nano /etc/systemd/system/wewake-backend.service
```

Example systemd service file:

```ini
[Unit]
Description=WeWake Agent Studio Backend
After=network.target

[Service]
User=ec2-user
WorkingDirectory=/home/ec2-user/wewake-agentstudio/backend
Environment="PATH=/home/ec2-user/wewake-agentstudio/backend/venv/bin"
ExecStart=/home/ec2-user/wewake-agentstudio/backend/venv/bin/gunicorn -w 4 -b 0.0.0.0:5001 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl enable wewake-backend
sudo systemctl start wewake-backend
sudo systemctl status wewake-backend
```

### Step 5: Deploy Frontend

#### Option A: Local Development

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Create .env file
cat > .env << EOF
REACT_APP_API_URL=http://localhost:5001
EOF

# Use MVP App.js (swap files)
mv src/App.js src/App.auth.js
cp src/App.mvp.js src/App.js

# Start development server
npm start
```

The frontend will be available at `http://localhost:3000`

#### Option B: Production Build

```bash
# From frontend directory
cd frontend

# Create production .env
cat > .env.production << EOF
REACT_APP_API_URL=https://your-api-domain.com
EOF

# Build for production
npm run build

# The build folder can be served with:
# - Nginx
# - Apache
# - AWS S3 + CloudFront
# - Netlify
# - Vercel
```

Example Nginx configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;
    root /path/to/wewake-agentstudio/frontend/build;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:5001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

## 🔧 Configuration

### Disable Multi-Agent Workflows

The MVP is configured to only allow single-agent workflows. This is enforced in:

1. **Backend** (`app.py`):
   - Workflow creation endpoint validates `type = 'single_agent'`
   - Returns error if multi-agent is attempted

2. **Frontend**:
   - Multi-agent options should be hidden in UI
   - Only "Single Agent" workflow type should be visible

### User Information Collection

The MVP collects user information via modal on first visit:

1. Modal appears on first load
2. Collects name and email
3. Stores in DynamoDB `user-leads` table
4. Stores user_id in localStorage
5. User can proceed without authentication

## 📊 Monitoring and Management

### View User Leads

```bash
# From backend directory
python -c "
from src.services.user_leads_service import UserLeadsService
service = UserLeadsService()
result = service.list_all_users()
print(f'Total users: {result[\"count\"]}')
for user in result['users']:
    print(f'{user[\"name\"]} - {user[\"email\"]}')
"
```

### View Workflows

```bash
# From backend directory
python -c "
from src.services.dynamodb_service import DynamoDBService
service = DynamoDBService()
# List all workflows for a user
result = service.list_workflows('user_id_here')
print(f'Total workflows: {result[\"count\"]}')
"
```

### Export User Leads

Create a script to export user leads for account creation:

```python
# backend/export_user_leads.py
from src.services.user_leads_service import UserLeadsService
import csv

service = UserLeadsService()
result = service.list_all_users(limit=1000)

with open('user_leads.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['user_id', 'name', 'email', 'created_at', 'workflows_created'])
    writer.writeheader()
    for user in result['users']:
        writer.writerow({
            'user_id': user['user_id'],
            'name': user['name'],
            'email': user['email'],
            'created_at': user['created_at'],
            'workflows_created': user.get('workflows_created', 0)
        })

print(f"Exported {len(result['users'])} users to user_leads.csv")
```

## 🔐 Security Considerations

### Current MVP Setup
- No authentication required
- All endpoints are public
- User data collected via honor system
- Single-agent workflows only

### Future Migration to Authentication
When ready to add authentication:

1. Keep `user-leads` table for reference
2. Match email addresses to create Cognito accounts
3. Migrate workflows to authenticated user accounts
4. Enable the original `App.js` (with AuthContext)
5. Enable multi-agent workflows

## 🐛 Troubleshooting

### Backend Issues

**Error: DynamoDB table not found**
```bash
# Recreate tables
cd backend
python deploy_tables.py create
```

**Error: AWS credentials not configured**
```bash
# Configure AWS CLI
aws configure
# Or set environment variables in .env
```

**Error: Port 5001 already in use**
```bash
# Find and kill process
lsof -ti:5001 | xargs kill -9
# Or change port in app.py
```

### Frontend Issues

**Error: Cannot connect to API**
- Check `REACT_APP_API_URL` in `.env`
- Verify backend is running
- Check CORS configuration in backend

**User info modal not showing**
- Clear localStorage: `localStorage.clear()`
- Refresh page

### Database Issues

**Error: Unable to access DynamoDB**
- Verify AWS credentials
- Check IAM permissions
- Verify region configuration

**Data not persisting**
- Check DynamoDB table status
- Verify table names match configuration
- Check CloudWatch logs for errors

## 📝 Post-Deployment Checklist

- [ ] DynamoDB tables created and verified
- [ ] Backend API running and accessible
- [ ] Frontend deployed and accessible
- [ ] User info modal working
- [ ] Workflow creation working (single-agent only)
- [ ] Library and Marketplace accessible
- [ ] CORS configured correctly
- [ ] SSL/HTTPS configured (for production)
- [ ] Monitoring and logging enabled
- [ ] Backup strategy in place

## 🎉 User Flow

1. User visits platform
2. User info modal appears
3. User enters name and email
4. User clicks "Launch Studio"
5. User creates single-agent workflow
6. User completes agent builder
7. User saves workflow
8. User publishes to Library
9. User publishes to Marketplace

## 📞 Support

For issues or questions:
- Check logs: Backend (`app.py` console), Frontend (browser console)
- Review DynamoDB tables for data integrity
- Check AWS CloudWatch for service issues

## 🔄 Rollback Procedure

If issues occur:

```bash
# Revert to previous version
git checkout main  # or previous working branch

# Restore database (if needed)
python deploy_tables.py delete  # WARNING: Deletes all data
python deploy_tables.py create

# Restart services
sudo systemctl restart wewake-backend
```

## 📈 Next Steps

After MVP validation:
1. Add Cognito authentication
2. Migrate user leads to authenticated accounts
3. Enable multi-agent workflows
4. Add advanced features
5. Scale infrastructure

---

**Version**: MVP 1.0  
**Last Updated**: {{ date }}  
**Branch**: mvp-no-auth-deployment

