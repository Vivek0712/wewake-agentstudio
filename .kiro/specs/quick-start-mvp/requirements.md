# WeWake Agent Studio - MVP Quick Start

## 🚀 5-Minute Setup

### Prerequisites
- AWS Account with credentials
- Python 3.9+
- Node.js 16+

### Setup Commands

```bash
# 1. Checkout MVP branch
git checkout mvp-no-auth-deployment

# 2. Run automated setup
./setup_mvp.sh

# Follow the prompts and update AWS credentials when asked
```

### Manual Setup (if automated script doesn't work)

```bash
# Backend Setup
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create .env file
cat > .env << 'EOF'
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=dev-secret-key
DATABASE_ENV=development
CORS_ORIGINS=http://localhost:3000
API_URL=http://localhost:5001
EOF

# Deploy database tables
python deploy_tables.py create

# Start backend
python app.py
```

```bash
# Frontend Setup (in new terminal)
cd frontend
npm install

# Create .env file
echo "REACT_APP_API_URL=http://localhost:5001" > .env

# Activate MVP mode
cp src/App.js src/App.auth.js
cp src/App.mvp.js src/App.js

# Start frontend
npm start
```

## 🎯 What's Different in MVP?

| Feature | Original | MVP |
|---------|----------|-----|
| Authentication | Cognito | None (Name/Email only) |
| Workflow Types | Single + Multi-Agent | Single Agent Only |
| User Management | Full auth flow | Simple info collection |
| Access Control | Protected routes | All public |

## 🔑 Key Files

- **Backend**
  - `backend/app.py` - Main API (no auth)
  - `backend/src/services/user_leads_service.py` - User collection
  - `backend/deploy_tables.py` - Database setup

- **Frontend**
  - `frontend/src/App.mvp.js` - Main app (no auth)
  - `frontend/src/components/UserInfoModal.js` - User info popup

- **Docs**
  - `MVP_DEPLOYMENT_GUIDE.md` - Full deployment guide
  - `MVP_IMPLEMENTATION_SUMMARY.md` - Technical details
  - `ENV_MVP_TEMPLATE.md` - Environment configuration

## ✅ Verify Installation

### Backend Health Check
```bash
curl http://localhost:5001/
```

Expected response:
```json
{
  "status": "healthy",
  "service": "WeWake Agent Studio Backend API - MVP",
  "mode": "no_auth",
  "timestamp": "..."
}
```

### Frontend Check
1. Open http://localhost:3000
2. Should see user info modal
3. Enter name and email
4. Should redirect to platform

### Database Check
```bash
cd backend
python deploy_tables.py verify
```

## 🎨 User Flow

1. **Visit Platform** → User info modal appears
2. **Enter Name/Email** → Stored in DynamoDB
3. **Access Studio** → No login required
4. **Create Agent** → Single agent only
5. **Build & Test** → Complete agent configuration
6. **Save** → Store in database
7. **Publish** → Library and/or Marketplace

## 🐛 Quick Troubleshooting

### Modal doesn't appear
```bash
# Clear browser localStorage
localStorage.clear()
# Refresh page
```

### Backend won't start
```bash
# Check Python version
python3 --version  # Should be 3.9+

# Check if port is in use
lsof -ti:5001 | xargs kill -9

# Check AWS credentials
aws sts get-caller-identity
```

### Frontend won't start
```bash
# Clear node modules
rm -rf node_modules package-lock.json
npm install

# Check Node version
node --version  # Should be 16+
```

### Database errors
```bash
# Recreate tables
cd backend
python deploy_tables.py delete  # Warning: deletes all data
python deploy_tables.py create
```

## 📊 View Collected Users

```bash
cd backend
python -c "
from src.services.user_leads_service import UserLeadsService
service = UserLeadsService()
result = service.list_all_users()
print(f'Total users: {result[\"count\"]}')
for user in result['users']:
    print(f'{user[\"name\"]} ({user[\"email\"]})')
"
```

## 🔄 Rollback to Auth Version

```bash
# Restore authentication
cd frontend/src
cp App.auth.js App.js

# Backend: restore from .auth_backup files
cd backend/src/api/routes
for f in *.auth_backup; do cp "$f" "${f%.auth_backup}"; done

# Or checkout main branch
git checkout main
```

## 📞 Need Help?

- **Deployment Issues**: See `MVP_DEPLOYMENT_GUIDE.md`
- **Technical Details**: See `MVP_IMPLEMENTATION_SUMMARY.md`
- **Configuration**: See `ENV_MVP_TEMPLATE.md`

## 🎉 You're Ready!

Once both services are running:
- Backend: http://localhost:5001
- Frontend: http://localhost:3000

Start building AI agents! 🤖

