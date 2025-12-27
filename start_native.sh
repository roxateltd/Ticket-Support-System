#!/bin/bash

# ============================================================================
# Ticket Support System - Native Startup (No Docker)
# ============================================================================
# This script starts the FastAPI application and configures Nginx
# for the Ticket Support System at tickets.aqlaan.com

set -e

PROJECT_DIR="/home/sami/Desktop/Ticket Support/HR-Support-System/Ticket-Support-System"
VENV_PATH="/home/sami/Desktop/Ticket Support/.venv"
APP_PORT=8000
LOG_DIR="$PROJECT_DIR/logs"
PID_FILE="$LOG_DIR/app.pid"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}================================================${NC}"
echo -e "${BLUE}Ticket Support System - Native Startup${NC}"
echo -e "${BLUE}================================================${NC}"
echo ""

# ============================================================================
# Step 1: Prepare environment
# ============================================================================
echo -e "${BLUE}Step 1: Preparing environment...${NC}"

# Create logs directory
mkdir -p "$LOG_DIR"
echo -e "${GREEN}✓ Logs directory ready: $LOG_DIR${NC}"

# Activate virtual environment
if [ ! -f "$VENV_PATH/bin/activate" ]; then
    echo -e "${RED}✗ Virtual environment not found at $VENV_PATH${NC}"
    echo "  Creating virtual environment..."
    python3 -m venv "$VENV_PATH"
fi

source "$VENV_PATH/bin/activate"
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# ============================================================================
# Step 2: Install dependencies
# ============================================================================
echo ""
echo -e "${BLUE}Step 2: Installing Python dependencies...${NC}"

cd "$PROJECT_DIR"
pip install --upgrade pip setuptools wheel >/dev/null 2>&1
pip install -q -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"

# ============================================================================
# Step 3: Setup database
# ============================================================================
echo ""
echo -e "${BLUE}Step 3: Setting up database...${NC}"

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo -e "${YELLOW}⚠ PostgreSQL is not installed locally${NC}"
    echo -e "${YELLOW}  You need to set up a database. Options:${NC}"
    echo -e "${YELLOW}  1. Install: sudo apt-get install postgresql postgresql-contrib${NC}"
    echo -e "${YELLOW}  2. Or use existing remote database${NC}"
    echo ""
    echo "  For now, using SQLite as fallback..."
    # The app will fall back to SQLite if DATABASE_URL is not set properly
else
    echo -e "${GREEN}✓ PostgreSQL is available${NC}"
fi

# Create or update .env for local development
cat > "$PROJECT_DIR/.env" << 'ENVEOF'
# Database Configuration
DATABASE_URL=sqlite:///./tickets.db

# JWT Configuration  
JWT_SECRET_KEY=your-secret-key-change-in-production-12345
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application Settings
DEBUG=False
LOG_LEVEL=INFO

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:8000,http://localhost,http://localhost:80,https://tickets.aqlaan.com

# Allowed Hosts
ALLOWED_HOSTS=localhost,127.0.0.1,tickets.aqlaan.com

# HTTPS Configuration
FORCE_HTTPS=False
ENVEOF

echo -e "${GREEN}✓ Environment configured (.env created)${NC}"

# ============================================================================
# Step 4: Verify Nginx configuration
# ============================================================================
echo ""
echo -e "${BLUE}Step 4: Checking Nginx configuration...${NC}"

if [ ! -f "/etc/nginx/sites-enabled/tickets.aqlaan.com" ] && [ ! -f "/etc/nginx/sites-available/tickets.aqlaan.com" ]; then
    echo -e "${YELLOW}⚠ Nginx site configuration not found${NC}"
    echo "  You should run:"
    echo "    sudo cp /home/sami/Desktop/Ticket\ Support/tickets.conf /etc/nginx/sites-available/tickets.aqlaan.com"
    echo "    sudo ln -sf /etc/nginx/sites-available/tickets.aqlaan.com /etc/nginx/sites-enabled/"
    echo "    sudo nginx -t"
    echo "    sudo systemctl reload nginx"
else
    echo -e "${GREEN}✓ Nginx site configuration found${NC}"
fi

# ============================================================================
# Step 5: Start FastAPI application
# ============================================================================
echo ""
echo -e "${BLUE}Step 5: Starting FastAPI application...${NC}"

# Kill any existing app process
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if kill -0 "$OLD_PID" 2>/dev/null; then
        echo "  Stopping existing process (PID: $OLD_PID)..."
        kill "$OLD_PID" 2>/dev/null || true
        sleep 2
    fi
fi

# Start the app in the background
cd "$PROJECT_DIR"
nohup python -m uvicorn app.main:app --host 127.0.0.1 --port $APP_PORT --log-level info > "$LOG_DIR/app.log" 2>&1 &
APP_PID=$!
echo $APP_PID > "$PID_FILE"

# Wait for app to start
sleep 3

# Check if app started successfully
if kill -0 $APP_PID 2>/dev/null; then
    echo -e "${GREEN}✓ FastAPI app started (PID: $APP_PID)${NC}"
    echo -e "${GREEN}  Running on: http://localhost:$APP_PORT${NC}"
else
    echo -e "${RED}✗ Failed to start FastAPI app${NC}"
    echo "  Check logs: tail -f $LOG_DIR/app.log"
    exit 1
fi

# ============================================================================
# Summary
# ============================================================================
echo ""
echo -e "${GREEN}================================================${NC}"
echo -e "${GREEN}✓ Ticket Support System is running!${NC}"
echo -e "${GREEN}================================================${NC}"
echo ""
echo "📍 Access the application at:"
echo "   Local:  http://localhost:$APP_PORT"
echo "   Domain: https://tickets.aqlaan.com"
echo ""
echo "📚 API Documentation:"
echo "   http://localhost:$APP_PORT/docs"
echo ""
echo "📋 View logs:"
echo "   tail -f $LOG_DIR/app.log"
echo ""
echo "🛑 To stop the application:"
echo "   kill $APP_PID"
echo ""
