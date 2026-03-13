#!/bin/bash

# ============================================================================
# WeWake Agent Studio - Production EC2 Deployment Script
# ============================================================================
# This script deploys the application to EC2 for production use
# ============================================================================

set -e  # Exit on any error

echo "======================================================================"
echo "🚀 WeWake Agent Studio - Production EC2 Deployment"
echo "======================================================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root. Please run as ec2-user."
   exit 1
fi

# ============================================================================
# Step 1: System Update and Dependencies
# ============================================================================

echo "======================================================================"
echo "📦 Step 1: Updating System and Installing Dependencies"
echo "======================================================================"
echo ""

print_info "Updating system packages..."
sudo yum update -y

print_info "Installing Python 3.11 and pip..."
sudo yum install python3.11 python3.11-pip -y

# Create symbolic link for python3 if needed
if ! command -v python3 &> /dev/null; then
    sudo ln -s /usr/bin/python3.11 /usr/bin/python3
fi

print_info "Installing Node.js 18 LTS..."
curl -fsSL https://rpm.nodesource.com/setup_18.x | sudo bash -
sudo yum install nodejs -y

print_info "Installing Git..."
sudo yum install git -y

print_info "Installing Nginx..."
sudo yum install nginx -y

print_info "Installing PM2 for process management..."
sudo npm install -g pm2

print_info "Installing development tools..."
sudo yum groupinstall "Development Tools" -y

print_info "Installing Certbot for SSL certificates..."
sudo yum install certbot python3-certbot-nginx -y

print_success "All dependencies installed!"

# ============================================================================
# Step 2: Clone or Update Repository
# ============================================================================

echo ""
echo "======================================================================"
echo "📥 Step 2: Setting up Application Code"
echo "======================================================================"
echo ""

cd ~

# Check if repository exists
if [ -d "wewake-agentstudio" ]; then
    print_warning "Repository already exists. Pulling latest changes..."
    cd wewake-agentstudio
    git pull
else
    print_info "Cloning repository..."
    read -p "Enter your GitHub repository URL: " REPO_URL
    git clone $REPO_URL wewake-agentstudio
    cd wewake-agentstudio
fi

print_success "Repository ready!"

# ============================================================================
# Step 3: Backend Setup
# ============================================================================

echo ""
echo "======================================================================"
echo "🐍 Step 3: Setting up Flask Backend"
echo "======================================================================"
echo ""

cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    print_info "Creating Python virtual environment..."
    python3 -m venv venv
else
    print_info "Virtual environment already exists"
fi

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
print_info "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
print_info "Installing Python dependencies..."
pip install -r requirements.txt

# Install additional production dependencies
print_info "Installing production dependencies..."
pip install gunicorn

# Create logs directory
mkdir -p logs

# Create production environment file
if [ ! -f ".env" ]; then
    print_warning ".env file not found. Creating production template..."
    
    # Get EC2 instance public IP
    INSTANCE_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)
    
    cat > .env << EOF
# ============================================================================
# WeWake Agent Studio - Production Configuration
# ============================================================================

# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here

# Backend Configuration
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=$(openssl rand -hex 32)

# Database Configuration
DATABASE_ENV=production

# CORS Configuration
CORS_ORIGINS=http://$INSTANCE_IP,https://$INSTANCE_IP

# API Configuration
API_URL=http://$INSTANCE_IP
EOF
    
    print_success "Production .env template created"
    print_warning "⚠️  IMPORTANT: Update AWS credentials in backend/.env before proceeding!"
    echo ""
    read -p "Press Enter after updating credentials, or Ctrl+C to exit..."
else
    print_success ".env file found"
fi

# Deploy DynamoDB tables
print_info "Checking DynamoDB tables..."
read -p "Would you like to create/update DynamoDB tables now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    if [ -f "deploy_tables.py" ]; then
        python deploy_tables.py create
        print_success "DynamoDB tables created/updated"
    else
        print_warning "deploy_tables.py not found, skipping table creation"
    fi
else
    print_warning "Skipped DynamoDB table creation"
fi

deactivate
cd ..

print_success "Backend setup complete!"

# ============================================================================
# Step 4: Frontend Setup
# ============================================================================

echo ""
echo "======================================================================"
echo "🎨 Step 4: Setting up React Frontend"
echo "======================================================================"
echo ""

cd frontend

# Install dependencies
print_info "Installing Node.js dependencies (this may take a few minutes)..."
npm install

# Create production environment file
INSTANCE_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)

cat > .env.production << EOF
REACT_APP_API_URL=http://$INSTANCE_IP
EOF

print_success "Frontend .env.production created"

# Build for production
print_info "Building React application for production..."
npm run build

print_success "Frontend build complete!"

cd ..

# ============================================================================
# Step 5: Configure Nginx
# ============================================================================

echo ""
echo "======================================================================"
echo "🌐 Step 5: Configuring Nginx"
echo "======================================================================"
echo ""

INSTANCE_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)

print_info "Creating Nginx configuration..."

sudo tee /etc/nginx/conf.d/wewake-agentstudio.conf > /dev/null << EOF
# WeWake Agent Studio - Nginx Configuration

upstream backend {
    server 127.0.0.1:5001;
    keepalive 32;
}

server {
    listen 80;
    server_name $INSTANCE_IP;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/x-javascript application/xml+rss application/json;

    # Serve React frontend
    location / {
        root /home/ec2-user/wewake-agentstudio/frontend/build;
        try_files \$uri \$uri/ /index.html;
        
        # Cache static assets
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
        
        # No cache for HTML
        location ~* \.html$ {
            add_header Cache-Control "no-cache, no-store, must-revalidate";
        }
    }

    # Proxy API requests to Flask backend
    location /api/ {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_cache_bypass \$http_upgrade;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Health check endpoint
    location /health {
        proxy_pass http://backend/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    # Access and error logs
    access_log /var/log/nginx/wewake-access.log;
    error_log /var/log/nginx/wewake-error.log;
}
EOF

# Test nginx configuration
print_info "Testing Nginx configuration..."
sudo nginx -t

# Start and enable nginx
print_info "Starting Nginx..."
sudo systemctl start nginx
sudo systemctl enable nginx

print_success "Nginx configured and started!"

# ============================================================================
# Step 6: Configure PM2
# ============================================================================

echo ""
echo "======================================================================"
echo "⚙️  Step 6: Configuring PM2 Process Manager"
echo "======================================================================"
echo ""

cd ~/wewake-agentstudio/backend

# Create PM2 ecosystem file
print_info "Creating PM2 ecosystem configuration..."

cat > ecosystem.config.js << 'EOF'
module.exports = {
  apps: [{
    name: 'wewake-backend',
    script: 'venv/bin/gunicorn',
    args: '--bind 127.0.0.1:5001 --workers 4 --threads 2 --timeout 120 --access-logfile logs/access.log --error-logfile logs/error.log app:app',
    cwd: '/home/ec2-user/wewake-agentstudio/backend',
    env: {
      FLASK_ENV: 'production',
      PYTHONUNBUFFERED: '1'
    },
    instances: 1,
    autorestart: True,
    watch: False,
    max_memory_restart: '1G',
    error_file: '/home/ec2-user/wewake-agentstudio/backend/logs/pm2-err.log',
    out_file: '/home/ec2-user/wewake-agentstudio/backend/logs/pm2-out.log',
    log_file: '/home/ec2-user/wewake-agentstudio/backend/logs/pm2-combined.log',
    time: True,
    merge_logs: True
  }]
};
EOF

# Stop any existing PM2 processes
pm2 stop all || true
pm2 delete all || true

# Start the application with PM2
print_info "Starting application with PM2..."
pm2 start ecosystem.config.js

# Save PM2 configuration
pm2 save

# Set up PM2 to start on boot
print_info "Configuring PM2 to start on boot..."
sudo env PATH=$PATH:/usr/bin pm2 startup systemd -u ec2-user --hp /home/ec2-user

print_success "PM2 configured and application started!"

cd ..

# ============================================================================
# Step 7: Configure Firewall
# ============================================================================

echo ""
echo "======================================================================"
echo "🔒 Step 7: Security Configuration"
echo "======================================================================"
echo ""

print_info "Firewall configuration notes:"
echo "Make sure your EC2 Security Group allows:"
echo "  - Port 22 (SSH) - Your IP only"
echo "  - Port 80 (HTTP) - 0.0.0.0/0"
echo "  - Port 443 (HTTPS) - 0.0.0.0/0"

# ============================================================================
# Step 8: Summary and Next Steps
# ============================================================================

echo ""
echo "======================================================================"
echo "✨ Deployment Complete!"
echo "======================================================================"
echo ""

INSTANCE_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)

print_success "WeWake Agent Studio is now deployed!"
echo ""
print_info "Application URL: http://$INSTANCE_IP"
print_info "Health Check: http://$INSTANCE_IP/health"
echo ""

print_info "Useful Commands:"
echo "  - Check status: pm2 status"
echo "  - View logs: pm2 logs wewake-backend"
echo "  - Restart app: pm2 restart wewake-backend"
echo "  - Nginx status: sudo systemctl status nginx"
echo "  - Nginx logs: sudo tail -f /var/log/nginx/wewake-error.log"
echo ""

print_warning "Next Steps:"
echo "  1. Test your application at http://$INSTANCE_IP"
echo "  2. Configure custom domain (see instructions below)"
echo "  3. Set up SSL certificate with Let's Encrypt"
echo ""

# Ask if user wants to configure domain now
read -p "Would you like to configure a custom domain now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    read -p "Enter your domain name (e.g., myapp.example.com): " DOMAIN
    
    print_info "Configuring domain: $DOMAIN"
    
    # Update nginx configuration
    sudo sed -i "s/server_name $INSTANCE_IP;/server_name $DOMAIN $INSTANCE_IP;/" /etc/nginx/conf.d/wewake-agentstudio.conf
    
    # Test and reload nginx
    sudo nginx -t && sudo systemctl reload nginx
    
    print_success "Nginx updated with domain: $DOMAIN"
    echo ""
    print_info "DNS Configuration Required:"
    echo "  1. Go to your domain registrar's DNS settings"
    echo "  2. Create an A record:"
    echo "     Name: @ (or your subdomain)"
    echo "     Type: A"
    echo "     Value: $INSTANCE_IP"
    echo "     TTL: 300 (or default)"
    echo ""
    echo "  3. Wait for DNS propagation (can take up to 48 hours)"
    echo "  4. Test with: curl -I http://$DOMAIN"
    echo ""
    
    read -p "Would you like to set up SSL certificate now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_warning "Make sure your domain DNS is already pointing to this server!"
        read -p "Enter your email for SSL certificate notifications: " EMAIL
        
        print_info "Obtaining SSL certificate from Let's Encrypt..."
        sudo certbot --nginx -d $DOMAIN --non-interactive --agree-tos --email $EMAIL
        
        # Set up auto-renewal
        print_info "Setting up automatic SSL renewal..."
        (sudo crontab -l 2>/dev/null; echo "0 12 * * * /usr/bin/certbot renew --quiet") | sudo crontab -
        
        print_success "SSL certificate installed!"
        print_info "Your application is now available at: https://$DOMAIN"
        
        # Update backend .env CORS
        print_info "Updating CORS settings..."
        cd ~/wewake-agentstudio/backend
        sed -i "s|CORS_ORIGINS=.*|CORS_ORIGINS=http://$DOMAIN,https://$DOMAIN,http://$INSTANCE_IP|" .env
        
        # Update frontend .env.production
        cd ~/wewake-agentstudio/frontend
        echo "REACT_APP_API_URL=https://$DOMAIN" > .env.production
        
        # Rebuild frontend
        print_info "Rebuilding frontend with HTTPS URL..."
        npm run build
        
        # Restart backend
        print_info "Restarting backend..."
        pm2 restart wewake-backend
        
        print_success "Application fully configured with SSL!"
    else
        print_info "You can set up SSL later with: sudo certbot --nginx -d $DOMAIN"
    fi
else
    print_info "You can configure a custom domain later using the configure_domain.sh script"
fi

echo ""
print_success "🎉 Deployment script completed successfully!"
echo ""
print_info "For maintenance and troubleshooting, see: EC2_DEPLOYMENT_GUIDE.md"

