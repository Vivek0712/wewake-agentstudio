#!/bin/bash

# ============================================================================
# WeWake Agent Studio - Domain Configuration Script
# ============================================================================
# This script configures a custom domain for your deployed application
# ============================================================================

set -e

echo "======================================================================"
echo "🌐 WeWake Agent Studio - Custom Domain Configuration"
echo "======================================================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if domain is provided
if [ -z "$1" ]; then
    echo "Usage: $0 <your-domain.com> [email@example.com]"
    echo "Example: $0 myapp.example.com admin@example.com"
    echo ""
    print_info "This script will:"
    echo "  1. Update Nginx configuration with your domain"
    echo "  2. Optionally configure SSL certificate with Let's Encrypt"
    echo "  3. Update CORS settings in backend"
    echo "  4. Rebuild frontend with correct API URL"
    exit 1
fi

DOMAIN=$1
EMAIL=${2:-""}
INSTANCE_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)

print_info "Configuring domain: $DOMAIN"
print_info "Current EC2 IP: $INSTANCE_IP"
echo ""

# ============================================================================
# Step 1: DNS Configuration Instructions
# ============================================================================

echo "======================================================================"
echo "📋 Step 1: DNS Configuration"
echo "======================================================================"
echo ""

print_warning "Before proceeding, make sure you've configured DNS!"
echo ""
print_info "DNS Configuration Steps:"
echo "  1. Go to your domain registrar or DNS provider"
echo "  2. Create an A record with the following details:"
echo ""
echo "     Record Type: A"
echo "     Name: @ (for root domain) or subdomain name"
echo "     Value: $INSTANCE_IP"
echo "     TTL: 300 seconds (or your provider's default)"
echo ""
print_info "DNS propagation can take 5 minutes to 48 hours"
echo ""

# Test if DNS is already configured
print_info "Testing DNS resolution..."
if host $DOMAIN &> /dev/null; then
    RESOLVED_IP=$(host $DOMAIN | grep "has address" | awk '{print $4}' | head -n 1)
    if [ "$RESOLVED_IP" == "$INSTANCE_IP" ]; then
        print_success "DNS is correctly configured! ($DOMAIN → $INSTANCE_IP)"
    else
        print_warning "DNS is resolving but to a different IP: $RESOLVED_IP"
        print_warning "Expected IP: $INSTANCE_IP"
        echo ""
        read -p "Do you want to continue anyway? (y/n) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            print_info "Exiting. Please configure DNS first."
            exit 0
        fi
    fi
else
    print_warning "DNS is not configured yet or hasn't propagated"
    echo ""
    read -p "Do you want to continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_info "Exiting. Please configure DNS first and wait for propagation."
        exit 0
    fi
fi

# ============================================================================
# Step 2: Update Nginx Configuration
# ============================================================================

echo ""
echo "======================================================================"
echo "⚙️  Step 2: Updating Nginx Configuration"
echo "======================================================================"
echo ""

print_info "Backing up current Nginx configuration..."
sudo cp /etc/nginx/conf.d/wewake-agentstudio.conf /etc/nginx/conf.d/wewake-agentstudio.conf.backup

print_info "Updating Nginx with domain: $DOMAIN"

# Update server_name in nginx config
sudo sed -i "s/server_name .*/server_name $DOMAIN $INSTANCE_IP;/" /etc/nginx/conf.d/wewake-agentstudio.conf

# Test nginx configuration
print_info "Testing Nginx configuration..."
if sudo nginx -t; then
    print_success "Nginx configuration is valid"
else
    print_error "Nginx configuration test failed!"
    print_info "Restoring backup..."
    sudo cp /etc/nginx/conf.d/wewake-agentstudio.conf.backup /etc/nginx/conf.d/wewake-agentstudio.conf
    exit 1
fi

# Reload nginx
print_info "Reloading Nginx..."
sudo systemctl reload nginx

print_success "Nginx configuration updated!"

# ============================================================================
# Step 3: SSL Certificate (Optional)
# ============================================================================

echo ""
echo "======================================================================"
echo "🔒 Step 3: SSL Certificate Configuration"
echo "======================================================================"
echo ""

read -p "Would you like to set up SSL certificate with Let's Encrypt? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    # Get email if not provided
    if [ -z "$EMAIL" ]; then
        read -p "Enter your email for SSL certificate notifications: " EMAIL
    fi
    
    print_warning "Important: DNS must be properly configured before SSL setup!"
    print_info "Testing domain accessibility..."
    
    if curl -s -o /dev/null -w "%{http_code}" http://$DOMAIN | grep -q "200\|301\|302"; then
        print_success "Domain is accessible!"
    else
        print_warning "Domain may not be accessible yet"
        read -p "Continue with SSL setup anyway? (y/n) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            print_info "Skipping SSL setup. You can run this script again later."
            exit 0
        fi
    fi
    
    print_info "Obtaining SSL certificate from Let's Encrypt..."
    print_info "This may take a few moments..."
    
    if sudo certbot --nginx -d $DOMAIN --non-interactive --agree-tos --email $EMAIL --redirect; then
        print_success "SSL certificate installed successfully!"
        
        # Set up auto-renewal if not already set
        if ! sudo crontab -l 2>/dev/null | grep -q "certbot renew"; then
            print_info "Setting up automatic SSL renewal..."
            (sudo crontab -l 2>/dev/null; echo "0 12 * * * /usr/bin/certbot renew --quiet --post-hook 'systemctl reload nginx'") | sudo crontab -
            print_success "Automatic renewal configured!"
        fi
        
        PROTOCOL="https"
    else
        print_error "SSL certificate installation failed!"
        print_info "You can try again later with: sudo certbot --nginx -d $DOMAIN"
        PROTOCOL="http"
    fi
else
    print_info "Skipping SSL setup. Your site will use HTTP."
    print_info "You can set up SSL later with: sudo certbot --nginx -d $DOMAIN"
    PROTOCOL="http"
fi

# ============================================================================
# Step 4: Update Backend CORS Settings
# ============================================================================

echo ""
echo "======================================================================"
echo "🔧 Step 4: Updating Backend CORS Settings"
echo "======================================================================"
echo ""

cd ~/wewake-agentstudio/backend

if [ ! -f ".env" ]; then
    print_error ".env file not found in backend directory!"
    exit 1
fi

print_info "Backing up .env file..."
cp .env .env.backup.$(date +%Y%m%d_%H%M%S)

print_info "Updating CORS settings..."

# Update CORS_ORIGINS
if [ "$PROTOCOL" == "https" ]; then
    sed -i "s|CORS_ORIGINS=.*|CORS_ORIGINS=https://$DOMAIN,http://$DOMAIN,http://$INSTANCE_IP,https://$INSTANCE_IP|" .env
else
    sed -i "s|CORS_ORIGINS=.*|CORS_ORIGINS=http://$DOMAIN,http://$INSTANCE_IP|" .env
fi

print_success "CORS settings updated!"

# ============================================================================
# Step 5: Update Frontend Configuration
# ============================================================================

echo ""
echo "======================================================================"
echo "🎨 Step 5: Updating Frontend Configuration"
echo "======================================================================"
echo ""

cd ~/wewake-agentstudio/frontend

print_info "Updating frontend API URL..."

# Update .env.production
echo "REACT_APP_API_URL=$PROTOCOL://$DOMAIN" > .env.production

print_success "Frontend configuration updated!"

# Rebuild frontend
print_info "Rebuilding frontend application..."
if npm run build; then
    print_success "Frontend rebuilt successfully!"
else
    print_error "Frontend build failed!"
    exit 1
fi

# ============================================================================
# Step 6: Restart Backend
# ============================================================================

echo ""
echo "======================================================================"
echo "🔄 Step 6: Restarting Backend"
echo "======================================================================"
echo ""

print_info "Restarting backend application..."
pm2 restart wewake-backend

# Wait for backend to start
sleep 3

# Check backend status
if pm2 status | grep -q "online"; then
    print_success "Backend restarted successfully!"
else
    print_error "Backend may not have started correctly!"
    print_info "Check logs with: pm2 logs wewake-backend"
fi

# ============================================================================
# Step 7: Verification
# ============================================================================

echo ""
echo "======================================================================"
echo "✅ Step 7: Verification"
echo "======================================================================"
echo ""

print_info "Testing application endpoints..."

# Test health endpoint
if curl -s -o /dev/null -w "%{http_code}" $PROTOCOL://$DOMAIN/health | grep -q "200"; then
    print_success "Health endpoint is working!"
else
    print_warning "Health endpoint may not be accessible yet"
fi

# Test main page
if curl -s -o /dev/null -w "%{http_code}" $PROTOCOL://$DOMAIN | grep -q "200"; then
    print_success "Main page is accessible!"
else
    print_warning "Main page may not be accessible yet"
fi

# ============================================================================
# Summary
# ============================================================================

echo ""
echo "======================================================================"
echo "🎉 Domain Configuration Complete!"
echo "======================================================================"
echo ""

print_success "Your application is now configured with domain: $DOMAIN"
echo ""

if [ "$PROTOCOL" == "https" ]; then
    print_info "🔒 Application URL: https://$DOMAIN"
    print_info "📊 Health Check: https://$DOMAIN/health"
    print_success "SSL certificate is active and will auto-renew!"
else
    print_info "🌐 Application URL: http://$DOMAIN"
    print_info "📊 Health Check: http://$DOMAIN/health"
    print_warning "Consider setting up SSL for production use"
fi

echo ""
print_info "Useful Commands:"
echo "  - View application logs: pm2 logs wewake-backend"
echo "  - Check application status: pm2 status"
echo "  - View Nginx logs: sudo tail -f /var/log/nginx/wewake-error.log"
echo "  - Test SSL renewal: sudo certbot renew --dry-run"
echo "  - Reload Nginx: sudo systemctl reload nginx"
echo ""

print_info "Backup files created:"
echo "  - Nginx: /etc/nginx/conf.d/wewake-agentstudio.conf.backup"
echo "  - Backend .env: ~/wewake-agentstudio/backend/.env.backup.*"
echo ""

print_success "Configuration completed successfully!"

