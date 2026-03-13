# Environment Configuration Template for MVP

Create a `.env` file in the `backend` directory with the following content:

```bash
# ============================================================================
# WeWake Agent Studio - MVP Configuration
# ============================================================================

# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here

# Backend Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-change-in-production

# Database Configuration
DATABASE_ENV=development

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:3001

# API Configuration
API_URL=http://localhost:5001
```

For production deployment, update:
- `FLASK_ENV=production`
- `FLASK_DEBUG=False`
- `DATABASE_ENV=production`
- Add your actual domain to `CORS_ORIGINS`
- Use a strong `SECRET_KEY`

## Quick Setup Script

```bash
# Create .env file
cat > backend/.env << 'EOF'
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=dev-secret-key-change-in-production
DATABASE_ENV=development
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
API_URL=http://localhost:5001
EOF

# Update with your AWS credentials
echo "⚠️  Remember to update AWS credentials in backend/.env"
```

