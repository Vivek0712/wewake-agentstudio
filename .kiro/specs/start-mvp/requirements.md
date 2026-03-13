# 🚀 Quick Start Guide - MVP

## Prerequisites Check

Before starting, ensure you have:
- ✅ Python 3.9+ installed
- ✅ Node.js 16+ installed
- ✅ AWS credentials configured
- ✅ Run `./setup_mvp.sh` at least once

## Starting the Application

### Option 1: Automated Start (Recommended)

Simply run the startup script:

```bash
./start_mvp.sh
```

This will:
1. Start the backend on http://localhost:5001
2. Start the frontend on http://localhost:3000
3. Automatically create missing .env files
4. Handle graceful shutdown with Ctrl+C

### Option 2: Manual Start

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
python app.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend

# Create .env if not exists
echo "REACT_APP_API_URL=http://localhost:5001" > .env

# Ensure MVP version is active
cp src/App.mvp.js src/App.js

npm start
```

## Accessing the Application

Once both servers are running:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5001
- **Health Check**: http://localhost:5001/
- **Metrics**: http://localhost:5001/api/public/metrics

## First Time Usage

1. **Homepage** - See real-time platform metrics
2. **User Info Modal** - Enter your name and email
3. **Studio** - Click "Launch Studio" to create workflows
4. **Create Workflow** - Build your first single-agent workflow
5. **Library** - Publish your workflow to the library
6. **Marketplace** - Share with the community

## Troubleshooting

### CORS Errors

If you see CORS errors in the browser console:

1. **Check Frontend .env**:
   ```bash
   cat frontend/.env
   # Should show: REACT_APP_API_URL=http://localhost:5001
   ```

2. **Restart Frontend**:
   ```bash
   cd frontend
   npm start
   ```

3. **Verify Backend is Running**:
   ```bash
   curl http://localhost:5001/
   # Should return JSON with status: "healthy"
   ```

### Backend Not Starting

1. **Check AWS Credentials**:
   ```bash
   cat backend/.env | grep AWS
   ```

2. **Verify DynamoDB Tables**:
   ```bash
   cd backend
   source venv/bin/activate
   python deploy_tables.py verify
   ```

3. **Check Port Availability**:
   ```bash
   lsof -ti:5001
   # If port is in use, kill the process:
   lsof -ti:5001 | xargs kill -9
   ```

### Frontend Not Starting

1. **Clear Node Modules**:
   ```bash
   cd frontend
   rm -rf node_modules package-lock.json
   npm install
   ```

2. **Check Port Availability**:
   ```bash
   lsof -ti:3000
   # If port is in use, kill the process:
   lsof -ti:3000 | xargs kill -9
   ```

### User Info Modal Not Appearing

1. **Clear Browser Storage**:
   - Open Developer Tools (F12)
   - Go to Application → Local Storage
   - Delete `wewake_user_info`
   - Refresh page

### Workflows Not Loading

1. **Check User ID**:
   - Open Developer Tools (F12)
   - Go to Application → Local Storage
   - Verify `wewake_user_info` has a `user_id` field

2. **Check Network Tab**:
   - Look for failed API calls
   - Verify URL is `http://localhost:5001/api/workflows?user_id=...`

3. **Check Backend Logs**:
   - Look at the terminal running the backend
   - Check for any error messages

## Stopping the Application

### If using start_mvp.sh:
Press `Ctrl+C` in the terminal - both servers will stop automatically

### If running manually:
Press `Ctrl+C` in each terminal window

### Force Stop:
```bash
# Kill backend
lsof -ti:5001 | xargs kill -9

# Kill frontend
lsof -ti:3000 | xargs kill -9
```

## Environment Variables

### Backend (.env)
```bash
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_key_here
AWS_SECRET_ACCESS_KEY=your_secret_here
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=dev-secret-key
DATABASE_ENV=development
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
API_URL=http://localhost:5001
```

### Frontend (.env)
```bash
REACT_APP_API_URL=http://localhost:5001
```

## API Endpoints Reference

### Public Endpoints
- `GET /` - Health check
- `GET /api/public/info` - API information
- `GET /api/public/metrics` - Platform metrics
- `POST /api/users/collect` - Collect user info
- `GET /api/users/<user_id>` - Get user info

### Workflow Endpoints (require user_id)
- `GET /api/workflows?user_id=<uuid>` - List workflows
- `POST /api/workflows` - Create workflow
- `GET /api/workflows/<id>?user_id=<uuid>` - Get workflow
- `PUT /api/workflows/<id>` - Update workflow
- `DELETE /api/workflows/<id>?user_id=<uuid>` - Delete workflow

### Library Endpoints
- `GET /api/library/items` - List library items
- `POST /api/library/publish` - Publish to library

### Marketplace Endpoints
- `GET /api/marketplace/workflows` - List marketplace items
- `POST /api/marketplace/publish` - Publish to marketplace

## Development Tips

1. **Hot Reload**: Frontend has hot reload enabled - changes appear automatically
2. **Backend Changes**: Restart backend server after code changes
3. **Database Changes**: Run `python deploy_tables.py verify` to check tables
4. **Clear Cache**: Use Ctrl+Shift+R (hard refresh) to clear browser cache
5. **Debug Mode**: Check browser console (F12) for detailed error messages

## Next Steps

- See `MVP_IMPLEMENTATION_COMPLETE.md` for full documentation
- See `MVP_DEPLOYMENT_GUIDE.md` for production deployment
- See `ENV_MVP_TEMPLATE.md` for environment configuration

---

**Need Help?** Check the logs in both terminal windows for error messages.

