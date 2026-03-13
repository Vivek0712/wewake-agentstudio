#!/bin/bash

# ============================================================================
# WeWake Agent Studio - MVP Setup Script
# ============================================================================
# This script sets up the MVP version without authentication
# ============================================================================

set -e  # Exit on error

echo "======================================================================"
echo "🚀 WeWake Agent Studio - MVP Setup"
echo "======================================================================"
echo ""

# Color codes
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

# Check if running from project root
if [ ! -f "MVP_DEPLOYMENT_GUIDE.md" ]; then
    print_error "Please run this script from the project root directory"
    exit 1
fi

print_info "Starting MVP setup..."
echo ""

# ============================================================================
# Step 1: Backend Setup
# ============================================================================

echo "======================================================================"
echo "📦 Step 1: Setting up Backend"
echo "======================================================================"
echo ""

cd backend

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.9+"
    exit 1
fi

print_success "Python 3 found: $(python3 --version)"

# Create virtual environment
if [ ! -d "venv" ]; then
    print_info "Creating Python virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_info "Virtual environment already exists"
fi

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
print_info "Installing Python dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
print_success "Python dependencies installed"

# Check for .env file
if [ ! -f ".env" ]; then
    print_warning ".env file not found"
    print_info "Please create a .env file with your AWS credentials"
    print_info "See ENV_MVP_TEMPLATE.md for reference"
    
    read -p "Would you like to create a template .env file now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        cat > .env << 'EOF'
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
        print_success ".env template created"
        print_warning "⚠️  Please update AWS credentials in backend/.env before proceeding"
        exit 0
    fi
else
    print_success ".env file found"
fi

# Deploy DynamoDB tables
print_info "Deploying DynamoDB tables..."
read -p "Would you like to create DynamoDB tables now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python deploy_tables.py create
    print_success "DynamoDB tables created"
else
    print_warning "Skipped DynamoDB table creation"
fi

cd ..

# ============================================================================
# Step 2: Frontend Setup
# ============================================================================

echo ""
echo "======================================================================"
echo "🎨 Step 2: Setting up Frontend"
echo "======================================================================"
echo ""

cd frontend

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    print_error "Node.js is not installed. Please install Node.js 16+"
    exit 1
fi

print_success "Node.js found: $(node --version)"

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    print_error "npm is not installed. Please install npm"
    exit 1
fi

print_success "npm found: $(npm --version)"

# Install dependencies
print_info "Installing Node.js dependencies (this may take a few minutes)..."
npm install --silent
print_success "Node.js dependencies installed"

# Create .env file for frontend
if [ ! -f ".env" ]; then
    print_info "Creating frontend .env file..."
    cat > .env << 'EOF'
REACT_APP_API_URL=http://localhost:5001
EOF
    print_success "Frontend .env file created"
else
    print_info "Frontend .env file already exists"
fi

# Swap App.js files for MVP
print_info "Configuring frontend for MVP mode..."
if [ -f "src/App.mvp.js" ]; then
    if [ ! -f "src/App.auth.js" ]; then
        cp src/App.js src/App.auth.js
        print_info "Backed up original App.js to App.auth.js"
    fi
    cp src/App.mvp.js src/App.js
    print_success "Frontend configured for MVP mode (no authentication)"
else
    print_warning "App.mvp.js not found, skipping App.js swap"
fi

cd ..

# ============================================================================
# Step 3: Summary
# ============================================================================

echo ""
echo "======================================================================"
echo "✨ MVP Setup Complete!"
echo "======================================================================"
echo ""

print_success "Backend setup completed"
print_success "Frontend setup completed"
echo ""

print_info "Next steps:"
echo ""
echo "  1. Update AWS credentials in backend/.env"
echo "  2. Start the backend:"
echo "     $ cd backend"
echo "     $ source venv/bin/activate"
echo "     $ python app.py"
echo ""
echo "  3. In a new terminal, start the frontend:"
echo "     $ cd frontend"
echo "     $ npm start"
echo ""
echo "  4. Open your browser to http://localhost:3000"
echo ""

print_info "For detailed deployment instructions, see MVP_DEPLOYMENT_GUIDE.md"
echo ""

# ============================================================================
# Optional: Start services
# ============================================================================

read -p "Would you like to start the backend now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_info "Starting backend server..."
    cd backend
    source venv/bin/activate
    python app.py &
    BACKEND_PID=$!
    print_success "Backend started (PID: $BACKEND_PID)"
    cd ..
    
    read -p "Would you like to start the frontend now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Starting frontend server..."
        cd frontend
        npm start &
        FRONTEND_PID=$!
        print_success "Frontend started (PID: $FRONTEND_PID)"
        cd ..
        
        echo ""
        print_success "🎉 Both services are running!"
        echo ""
        print_info "Backend: http://localhost:5001"
        print_info "Frontend: http://localhost:3000"
        echo ""
        print_warning "Press Ctrl+C to stop both services"
        wait
    fi
fi

echo ""
print_success "Setup script completed!"

