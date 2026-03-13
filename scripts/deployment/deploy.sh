#!/bin/bash

# WeWake Agent Studio EC2 Deployment Script
# This script automates the deployment process on an EC2 instance

set -e  # Exit on any error

echo "🚀 Starting WeWake Agent Studio EC2 Deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root. Please run as ec2-user."
   exit 1
fi

# Update system
print_status "Updating system packages..."
sudo yum update -y

# Install Python 3.9+ and pip
print_status "Installing Python and pip..."
sudo yum install python3 python3-pip -y

# Install Node.js 18+ and npm
print_status "Installing Node.js and npm..."
curl -fsSL https://rpm.nodesource.com/setup_18.x | sudo bash -
sudo yum install nodejs -y

# Install Git
print_status "Installing Git..."
sudo yum install git -y

# Install nginx
print_status "Installing nginx..."
sudo yum install nginx -y

# Install PM2 for process management
print_status "Installing PM2..."
sudo npm install -g pm2

# Install build tools
print_status "Installing build tools..."
sudo yum groupinstall "Development Tools" -y

# Navigate to home directory
cd ~

# Clone repository (you'll need to update this URL)
print_status "Cloning repository..."
if [ -d "wewake-agentstudio" ]; then
    print_warning "Repository already exists. Pulling latest changes..."
    cd wewake-agentstudio
    git pull
else
    git clone https://github.com/yourusername/wewake-agentstudio.git
    cd wewake-agentstudio
fi

# Set up backend
print_status "Setting up Flask backend..."
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create logs directory
mkdir -p logs

# Create environment file template
if [ ! -f ".env" ]; then
    print_status "Creating .env file template..."
    cat > .env << EOF
# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here

# Cognito Configuration (if using)
COGNITO_USER_POOL_ID=your_user_pool_id_here
COGNITO_CLIENT_ID=your_client_id_here
COGNITO_CLIENT_SECRET=your_client_secret_here

# Flask Configuration
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=your_secret_key_here

# CORS Configuration
CORS_ORIGINS=http://$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4),https://$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)
EOF
    print_warning "Please update the .env file with your actual credentials!"
fi

# Deactivate virtual environment
deactivate

# Set up frontend
print_status "Setting up React frontend..."
cd ../frontend

# Install dependencies
npm install

# Build for production
npm run build

# Configure nginx
print_status "Configuring nginx..."
INSTANCE_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)

sudo tee /etc/nginx/conf.d/wewake-agentstudio.conf > /dev/null << EOF
server {
    listen 80;
    server_name $INSTANCE_IP;

    # Serve React frontend
    location / {
        root /home/ec2-user/wewake-agentstudio/frontend/build;
        try_files \$uri \$uri/ /index.html;
        add_header Cache-Control "no-cache, no-store, must-revalidate";
    }

    # Proxy API requests to Flask backend
    location /api/ {
        proxy_pass http://localhost:5001;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    # Health check endpoint
    location /health {
        proxy_pass http://localhost:5001/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

# Test nginx configuration
sudo nginx -t

# Start nginx
sudo systemctl start nginx
sudo systemctl enable nginx

# Set up PM2
print_status "Setting up PM2 process manager..."
cd ~/wewake-agentstudio/backend

# Create PM2 ecosystem file
cat > ecosystem.config.js << EOF
module.exports = {
  apps: [{
    name: 'wewake-backend',
    script: 'app.py',
    interpreter: '/home/ec2-user/wewake-agentstudio/backend/venv/bin/python',
    cwd: '/home/ec2-user/wewake-agentstudio/backend',
    env: {
      NODE_ENV: 'production',
      PORT: 5001
    },
    instances: 1,
    autorestart: True,
    watch: False,
    max_memory_restart: '1G',
    error_file: '/home/ec2-user/wewake-agentstudio/backend/logs/err.log',
    out_file: '/home/ec2-user/wewake-agentstudio/backend/logs/out.log',
    log_file: '/home/ec2-user/wewake-agentstudio/backend/logs/combined.log',
    time: True
  }]
};
EOF

# Start the application with PM2
pm2 start ecosystem.config.js

# Save PM2 configuration
pm2 save

# Set up PM2 to start on boot
pm2 startup

print_status "Deployment completed successfully!"
echo ""
echo "🎉 Your WeWake Agent Studio is now deployed!"
echo ""
echo "📋 Next steps:"
echo "1. Update the .env file with your actual credentials"
echo "2. Access your application at: http://$INSTANCE_IP"
echo "3. Test the health endpoint: http://$INSTANCE_IP/health"
echo ""
echo "🔧 Useful commands:"
echo "- Check application status: pm2 status"
echo "- View logs: pm2 logs wewake-backend"
echo "- Restart application: pm2 restart wewake-backend"
echo "- Check nginx status: sudo systemctl status nginx"
echo ""
echo "⚠️  Important: Don't forget to update your .env file with real credentials!"
