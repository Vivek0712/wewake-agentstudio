#!/bin/bash

# ============================================================================
# WeWake Agent Studio - MVP Restart Script
# ============================================================================
# This script properly restarts both servers with cache clearing
# ============================================================================

set -e

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_success() { echo -e "${GREEN}✅ $1${NC}"; }
print_error() { echo -e "${RED}❌ $1${NC}"; }
print_warning() { echo -e "${YELLOW}⚠️  $1${NC}"; }
print_info() { echo -e "${BLUE}ℹ️  $1${NC}"; }

echo "======================================================================"
echo "🔄 WeWake Agent Studio - MVP Restart"
echo "======================================================================"
echo ""

# ============================================================================
# Step 1: Kill existing processes
# ============================================================================

print_info "Stopping existing servers..."

# Kill backend
if lsof -ti:5001 >/dev/null 2>&1; then
    lsof -ti:5001 | xargs kill -9 2>/dev/null
    print_success "Backend stopped (port 5001)"
else
    print_info "Backend not running"
fi

# Kill frontend
if lsof -ti:3000 >/dev/null 2>&1; then
    lsof -ti:3000 | xargs kill -9 2>/dev/null
    print_success "Frontend stopped (port 3000)"
else
    print_info "Frontend not running"
fi

sleep 2

# ============================================================================
# Step 2: Verify/Fix Frontend .env
# ============================================================================

print_info "Checking frontend .env file..."

if [ ! -f "frontend/.env" ]; then
    print_warning ".env not found, creating..."
    echo "REACT_APP_API_URL=http://localhost:5001" > frontend/.env
    print_success "Created frontend/.env"
else
    # Check if it has the wrong value
    if grep -q "http://localhost:5001/api" frontend/.env; then
        print_warning "Fixing incorrect .env value..."
        echo "REACT_APP_API_URL=http://localhost:5001" > frontend/.env
        print_success "Fixed frontend/.env"
    else
        print_success "Frontend .env is correct"
    fi
fi

# ============================================================================
# Step 3: Start Backend
# ============================================================================

print_info "Starting backend..."

cd backend

if [ ! -d "venv" ]; then
    print_error "Virtual environment not found!"
    exit 1
fi

source venv/bin/activate
python app.py > ../backend.log 2>&1 &
BACKEND_PID=$!

cd ..

sleep 3

# Check if backend started
if curl -s http://localhost:5001/ >/dev/null 2>&1; then
    print_success "Backend running on http://localhost:5001 (PID: $BACKEND_PID)"
else
    print_error "Backend failed to start!"
    print_info "Check backend.log for errors"
    exit 1
fi

# ============================================================================
# Step 4: Start Frontend
# ============================================================================

print_info "Starting frontend..."

cd frontend

# Clear any cached builds
rm -rf .cache 2>/dev/null || true

npm start > ../frontend.log 2>&1 &
FRONTEND_PID=$!

cd ..

print_success "Frontend starting on http://localhost:3000 (PID: $FRONTEND_PID)"

# ============================================================================
# Step 5: Wait and verify
# ============================================================================

print_info "Waiting for frontend to start..."
sleep 10

if curl -s http://localhost:3000/ >/dev/null 2>&1; then
    print_success "Frontend is running!"
else
    print_warning "Frontend may still be starting..."
fi

# ============================================================================
# Summary
# ============================================================================

echo ""
echo "======================================================================"
echo "✨ Servers Restarted!"
echo "======================================================================"
echo ""
print_success "Backend:  http://localhost:5001 (PID: $BACKEND_PID)"
print_success "Frontend: http://localhost:3000 (PID: $FRONTEND_PID)"
echo ""
print_warning "IMPORTANT: Clear your browser cache!"
print_info "Press Ctrl+Shift+R (hard refresh) in your browser"
echo ""
print_info "Logs:"
print_info "  Backend:  tail -f backend.log"
print_info "  Frontend: tail -f frontend.log"
echo ""
print_warning "Press Ctrl+C to stop (or use: lsof -ti:5001 | xargs kill -9)"
echo ""

# Keep script running
echo "Monitoring servers... (Press Ctrl+C to exit)"
while true; do
    sleep 5
    # Check if processes are still running
    if ! kill -0 $BACKEND_PID 2>/dev/null; then
        print_error "Backend stopped unexpectedly!"
        break
    fi
    if ! kill -0 $FRONTEND_PID 2>/dev/null; then
        print_error "Frontend stopped unexpectedly!"
        break
    fi
done

