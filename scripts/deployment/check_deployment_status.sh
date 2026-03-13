#!/bin/bash

# ============================================================================
# WeWake Agent Studio - Deployment Status Checker
# ============================================================================
# This script checks the status of your deployed application
# ============================================================================

echo "======================================================================"
echo "🔍 WeWake Agent Studio - Deployment Status Check"
echo "======================================================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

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

# ============================================================================
# Check 1: System Information
# ============================================================================

echo "======================================================================"
echo "📊 System Information"
echo "======================================================================"

# Get instance IP
if INSTANCE_IP=$(curl -s --connect-timeout 3 http://169.254.169.254/latest/meta-data/public-ipv4 2>/dev/null); then
    print_info "Instance IP: $INSTANCE_IP"
else
    print_warning "Not running on EC2 or metadata service unavailable"
    INSTANCE_IP="localhost"
fi

# Operating System
print_info "OS: $(cat /etc/os-release | grep PRETTY_NAME | cut -d'"' -f2)"

# Disk Space
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}')
print_info "Disk Usage: $DISK_USAGE"

# Memory
MEM_TOTAL=$(free -h | awk 'NR==2 {print $2}')
MEM_USED=$(free -h | awk 'NR==2 {print $3}')
print_info "Memory: $MEM_USED / $MEM_TOTAL"

echo ""

# ============================================================================
# Check 2: Required Software
# ============================================================================

echo "======================================================================"
echo "🔧 Software Dependencies"
echo "======================================================================"

# Python
if command -v python3 &> /dev/null; then
    print_success "Python: $(python3 --version)"
else
    print_error "Python 3 not found"
fi

# Node.js
if command -v node &> /dev/null; then
    print_success "Node.js: $(node --version)"
else
    print_error "Node.js not found"
fi

# npm
if command -v npm &> /dev/null; then
    print_success "npm: $(npm --version)"
else
    print_error "npm not found"
fi

# Nginx
if command -v nginx &> /dev/null; then
    print_success "Nginx: $(nginx -v 2>&1 | cut -d'/' -f2)"
else
    print_error "Nginx not found"
fi

# PM2
if command -v pm2 &> /dev/null; then
    print_success "PM2: $(pm2 --version)"
else
    print_error "PM2 not found"
fi

# Git
if command -v git &> /dev/null; then
    print_success "Git: $(git --version | awk '{print $3}')"
else
    print_error "Git not found"
fi

echo ""

# ============================================================================
# Check 3: Application Directory
# ============================================================================

echo "======================================================================"
echo "📁 Application Files"
echo "======================================================================"

if [ -d "$HOME/wewake-agentstudio" ]; then
    print_success "Application directory exists"
    
    # Check backend
    if [ -d "$HOME/wewake-agentstudio/backend" ]; then
        print_success "Backend directory found"
        
        # Check virtual environment
        if [ -d "$HOME/wewake-agentstudio/backend/venv" ]; then
            print_success "Python virtual environment exists"
        else
            print_error "Python virtual environment not found"
        fi
        
        # Check .env file
        if [ -f "$HOME/wewake-agentstudio/backend/.env" ]; then
            print_success "Backend .env file exists"
        else
            print_error "Backend .env file not found"
        fi
    else
        print_error "Backend directory not found"
    fi
    
    # Check frontend
    if [ -d "$HOME/wewake-agentstudio/frontend" ]; then
        print_success "Frontend directory found"
        
        # Check build directory
        if [ -d "$HOME/wewake-agentstudio/frontend/build" ]; then
            print_success "Frontend build directory exists"
        else
            print_error "Frontend build directory not found - run 'npm run build'"
        fi
        
        # Check node_modules
        if [ -d "$HOME/wewake-agentstudio/frontend/node_modules" ]; then
            print_success "Node modules installed"
        else
            print_error "Node modules not found - run 'npm install'"
        fi
    else
        print_error "Frontend directory not found"
    fi
else
    print_error "Application directory not found at $HOME/wewake-agentstudio"
fi

echo ""

# ============================================================================
# Check 4: Services Status
# ============================================================================

echo "======================================================================"
echo "🚀 Services Status"
echo "======================================================================"

# Nginx
if sudo systemctl is-active --quiet nginx; then
    print_success "Nginx is running"
else
    print_error "Nginx is not running"
fi

# PM2
if pm2 list 2>/dev/null | grep -q "wewake-backend"; then
    STATUS=$(pm2 jlist 2>/dev/null | grep -o '"status":"[^"]*"' | head -1 | cut -d'"' -f4)
    if [ "$STATUS" == "online" ]; then
        print_success "Backend (PM2) is running - Status: $STATUS"
    else
        print_error "Backend (PM2) exists but status is: $STATUS"
    fi
else
    print_error "Backend (PM2) process not found"
fi

echo ""

# ============================================================================
# Check 5: Port Availability
# ============================================================================

echo "======================================================================"
echo "🔌 Port Status"
echo "======================================================================"

# Check port 80 (HTTP)
if sudo netstat -tlnp 2>/dev/null | grep -q ":80 "; then
    print_success "Port 80 (HTTP) is listening"
else
    print_error "Port 80 (HTTP) is not listening"
fi

# Check port 443 (HTTPS)
if sudo netstat -tlnp 2>/dev/null | grep -q ":443 "; then
    print_success "Port 443 (HTTPS) is listening"
else
    print_warning "Port 443 (HTTPS) is not listening (SSL not configured)"
fi

# Check port 5001 (Backend)
if netstat -tlnp 2>/dev/null | grep -q ":5001 "; then
    print_success "Port 5001 (Backend) is listening"
else
    print_error "Port 5001 (Backend) is not listening"
fi

echo ""

# ============================================================================
# Check 6: Nginx Configuration
# ============================================================================

echo "======================================================================"
echo "⚙️  Nginx Configuration"
echo "======================================================================"

if [ -f "/etc/nginx/conf.d/wewake-agentstudio.conf" ]; then
    print_success "Nginx configuration file exists"
    
    # Test nginx config
    if sudo nginx -t &> /dev/null; then
        print_success "Nginx configuration is valid"
    else
        print_error "Nginx configuration has errors"
        sudo nginx -t
    fi
    
    # Get server names
    SERVER_NAMES=$(sudo grep "server_name" /etc/nginx/conf.d/wewake-agentstudio.conf | awk '{for(i=2;i<=NF;i++) printf $i" "}')
    print_info "Server names: $SERVER_NAMES"
else
    print_error "Nginx configuration file not found"
fi

echo ""

# ============================================================================
# Check 7: SSL Certificate
# ============================================================================

echo "======================================================================"
echo "🔒 SSL Certificate Status"
echo "======================================================================"

if command -v certbot &> /dev/null; then
    CERT_COUNT=$(sudo certbot certificates 2>/dev/null | grep "Certificate Name:" | wc -l)
    if [ "$CERT_COUNT" -gt 0 ]; then
        print_success "SSL certificate(s) found: $CERT_COUNT"
        sudo certbot certificates 2>/dev/null | grep -E "Certificate Name:|Domains:|Expiry Date:" | sed 's/^/  /'
    else
        print_warning "No SSL certificates found"
    fi
else
    print_warning "Certbot not installed"
fi

echo ""

# ============================================================================
# Check 8: Application Endpoints
# ============================================================================

echo "======================================================================"
echo "🌐 Application Endpoints"
echo "======================================================================"

# Test health endpoint
if curl -s --connect-timeout 5 http://localhost:5001/health > /dev/null 2>&1; then
    print_success "Backend health endpoint responding"
else
    print_error "Backend health endpoint not responding"
fi

# Test frontend
if [ -f "$HOME/wewake-agentstudio/frontend/build/index.html" ]; then
    print_success "Frontend build files exist"
else
    print_error "Frontend build files not found"
fi

# Test via Nginx
if curl -s --connect-timeout 5 http://localhost/ > /dev/null 2>&1; then
    print_success "Frontend accessible via Nginx"
else
    print_error "Frontend not accessible via Nginx"
fi

echo ""

# ============================================================================
# Check 9: Logs
# ============================================================================

echo "======================================================================"
echo "📝 Recent Errors (Last 10 lines)"
echo "======================================================================"

# Backend PM2 errors
if [ -f "$HOME/wewake-agentstudio/backend/logs/pm2-err.log" ]; then
    ERROR_COUNT=$(wc -l < "$HOME/wewake-agentstudio/backend/logs/pm2-err.log" 2>/dev/null || echo "0")
    if [ "$ERROR_COUNT" -gt 0 ]; then
        print_warning "Backend errors found ($ERROR_COUNT lines)"
        echo "Last 5 errors:"
        tail -5 "$HOME/wewake-agentstudio/backend/logs/pm2-err.log" | sed 's/^/  /'
    else
        print_success "No backend errors logged"
    fi
else
    print_info "No backend error log file"
fi

# Nginx errors
if [ -f "/var/log/nginx/wewake-error.log" ]; then
    ERROR_COUNT=$(sudo wc -l < /var/log/nginx/wewake-error.log 2>/dev/null || echo "0")
    if [ "$ERROR_COUNT" -gt 0 ]; then
        print_warning "Nginx errors found ($ERROR_COUNT lines)"
        echo "Last 5 errors:"
        sudo tail -5 /var/log/nginx/wewake-error.log | sed 's/^/  /'
    else
        print_success "No Nginx errors logged"
    fi
else
    print_info "No Nginx error log file"
fi

echo ""

# ============================================================================
# Summary
# ============================================================================

echo "======================================================================"
echo "📊 Deployment Status Summary"
echo "======================================================================"
echo ""

# Count checks
CHECKS_PASSED=0
CHECKS_TOTAL=10

# Increment based on successful checks (simplified)
command -v python3 &> /dev/null && ((CHECKS_PASSED++))
command -v node &> /dev/null && ((CHECKS_PASSED++))
command -v nginx &> /dev/null && ((CHECKS_PASSED++))
[ -d "$HOME/wewake-agentstudio" ] && ((CHECKS_PASSED++))
sudo systemctl is-active --quiet nginx && ((CHECKS_PASSED++))
pm2 list 2>/dev/null | grep -q "wewake-backend" && ((CHECKS_PASSED++))
sudo netstat -tlnp 2>/dev/null | grep -q ":80 " && ((CHECKS_PASSED++))
netstat -tlnp 2>/dev/null | grep -q ":5001 " && ((CHECKS_PASSED++))
[ -f "/etc/nginx/conf.d/wewake-agentstudio.conf" ] && ((CHECKS_PASSED++))
curl -s --connect-timeout 5 http://localhost:5001/health > /dev/null 2>&1 && ((CHECKS_PASSED++))

PERCENTAGE=$((CHECKS_PASSED * 100 / CHECKS_TOTAL))

if [ $PERCENTAGE -ge 80 ]; then
    print_success "Deployment Status: $CHECKS_PASSED/$CHECKS_TOTAL checks passed ($PERCENTAGE%)"
    print_success "Application appears to be healthy!"
elif [ $PERCENTAGE -ge 50 ]; then
    print_warning "Deployment Status: $CHECKS_PASSED/$CHECKS_TOTAL checks passed ($PERCENTAGE%)"
    print_warning "Application is partially working - check warnings above"
else
    print_error "Deployment Status: $CHECKS_PASSED/$CHECKS_TOTAL checks passed ($PERCENTAGE%)"
    print_error "Application has issues - check errors above"
fi

echo ""

# Quick actions
print_info "Quick Actions:"
echo "  - View backend logs: pm2 logs wewake-backend"
echo "  - View Nginx logs: sudo tail -f /var/log/nginx/wewake-error.log"
echo "  - Restart backend: pm2 restart wewake-backend"
echo "  - Restart Nginx: sudo systemctl restart nginx"
echo "  - Run full deployment: ./deploy_ec2_production.sh"
echo ""

# URL info
if [ "$INSTANCE_IP" != "localhost" ]; then
    print_info "Access your application:"
    echo "  - IP: http://$INSTANCE_IP"
    
    # Check if domain is configured
    if [ -f "/etc/nginx/conf.d/wewake-agentstudio.conf" ]; then
        DOMAINS=$(sudo grep "server_name" /etc/nginx/conf.d/wewake-agentstudio.conf | grep -v "#" | awk '{for(i=2;i<=NF;i++) if($i!~"^[0-9]" && $i!=";") print $i}' | head -1)
        if [ ! -z "$DOMAINS" ]; then
            echo "  - Domain: http://$DOMAINS"
            if sudo netstat -tlnp 2>/dev/null | grep -q ":443 "; then
                echo "  - HTTPS: https://$DOMAINS"
            fi
        fi
    fi
fi

echo ""
print_success "Status check complete!"

