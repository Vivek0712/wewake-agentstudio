#!/bin/bash

# ============================================================================
# WeWake Agent Studio - MVP Start Script
# ============================================================================
# This script starts both backend and frontend servers
# ============================================================================

set -e  # Exit on error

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

echo "======================================================================"
echo "🚀 WeWake Agent Studio - MVP Startup"
echo "======================================================================"
echo ""

# Check if we're in the project root
if [ ! -f "MVP_IMPLEMENTATION_COMPLETE.md" ]; then
    print_error "Please run this script from the project root directory"
    exit 1
fi

# ============================================================================
# Step 1: Start Backend
# ============================================================================

print_info "Starting Backend Server..."
echo ""

cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    print_error "Virtual environment not found. Please run setup_mvp.sh first"
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    print_error ".env file not found in backend directory"
    print_info "Please create backend/.env with your AWS credentials"
    exit 1
fi

# Activate virtual environment and start backend
print_info "Activating virtual environment..."
source venv/bin/activate

print_info "Starting Flask backend on http://localhost:5001..."
python app.py &
BACKEND_PID=$!
print_success "Backend started (PID: $BACKEND_PID)"

cd ..

# Wait a moment for backend to start
sleep 3

# ============================================================================
# Step 2: Start Frontend
# ============================================================================

print_info "Starting Frontend Server..."
echo ""

cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    print_error "node_modules not found. Please run setup_mvp.sh first"
    kill $BACKEND_PID
    exit 1
fi

# Check if .env exists, create if not
if [ ! -f ".env" ]; then
    print_warning ".env file not found in frontend directory"
    print_info "Creating frontend .env file..."
    echo "REACT_APP_API_URL=http://localhost:5001" > .env
    print_success "Frontend .env file created"
fi

# Check if App.mvp.js is being used
if ! grep -q "UserInfoModal" src/App.js 2>/dev/null; then
    print_warning "App.js doesn't appear to be the MVP version"
    print_info "Copying App.mvp.js to App.js..."
    if [ -f "src/App.mvp.js" ]; then
        cp src/App.mvp.js src/App.js
        print_success "MVP version of App.js activated"
    else
        print_error "App.mvp.js not found"
    fi
fi

print_info "Starting React frontend on http://localhost:3000..."
npm start &
FRONTEND_PID=$!
print_success "Frontend started (PID: $FRONTEND_PID)"

cd ..

# ============================================================================
# Summary
# ============================================================================

echo ""
echo "======================================================================"
echo "✨ Both servers are running!"
echo "======================================================================"
echo ""
print_success "Backend:  http://localhost:5001"
print_success "Frontend: http://localhost:3000"
echo ""
print_info "Backend PID:  $BACKEND_PID"
print_info "Frontend PID: $FRONTEND_PID"
echo ""
print_warning "Press Ctrl+C to stop both servers"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    print_info "Shutting down servers..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    print_success "Servers stopped"
    exit 0
}

# Trap Ctrl+C
trap cleanup INT TERM

# Wait for both processes
wait

