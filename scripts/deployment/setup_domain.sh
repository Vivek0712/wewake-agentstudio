#!/bin/bash

# WeWake Agent Studio Domain Configuration Script
# This script helps configure your application for a custom domain

set -e

echo "🌐 WeWake Agent Studio Domain Configuration"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check if domain is provided
if [ -z "$1" ]; then
    echo "Usage: $0 <your-domain.com>"
    echo "Example: $0 myapp.example.com"
    exit 1
fi

DOMAIN=$1
INSTANCE_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)

print_status "Configuring domain: $DOMAIN"

# Update nginx configuration
print_status "Updating nginx configuration..."
sudo tee /etc/nginx/conf.d/wewake-agentstudio.conf > /dev/null << EOF
server {
    listen 80;
    server_name $DOMAIN $INSTANCE_IP;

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

# Reload nginx
sudo systemctl reload nginx

# Update CORS settings in .env file
print_status "Updating CORS settings..."
cd ~/wewake-agentstudio/backend

# Backup existing .env file
cp .env .env.backup

# Update CORS_ORIGINS in .env file
sed -i "s|CORS_ORIGINS=.*|CORS_ORIGINS=http://$DOMAIN,https://$DOMAIN,http://$INSTANCE_IP|" .env

# Restart the application
print_status "Restarting application..."
pm2 restart wewake-backend

print_status "Domain configuration completed!"
echo ""
echo "📋 Next steps:"
echo "1. Point your domain $DOMAIN to IP: $INSTANCE_IP"
echo "2. Wait for DNS propagation (can take up to 48 hours)"
echo "3. Test your application at: http://$DOMAIN"
echo "4. Consider setting up SSL certificate with:"
echo "   sudo certbot --nginx -d $DOMAIN"
echo ""
echo "🔧 To verify configuration:"
echo "- Check nginx status: sudo systemctl status nginx"
echo "- Test domain: curl -I http://$DOMAIN"
echo "- Check CORS settings: grep CORS_ORIGINS .env"
