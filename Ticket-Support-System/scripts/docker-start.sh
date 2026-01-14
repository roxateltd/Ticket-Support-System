#!/bin/bash

# Ticket Support System - Docker Quick Start Script
# Usage: ./docker-start.sh [command]

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_NAME="ticket-support"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_header() {
    echo -e "\n${BLUE}╔════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${NC} $1"
    echo -e "${BLUE}╚════════════════════════════════════════╝${NC}\n"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ️  $1${NC}"
}

# Commands
cmd_start() {
    print_header "Starting Ticket Support System"
    
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_info "Building Docker images..."
    docker-compose build
    
    print_info "Starting services..."
    docker-compose up -d
    
    # Wait for services to be healthy
    print_info "Waiting for services to start..."
    sleep 5
    
    # Check if services are running
    if docker-compose ps | grep -q "Up"; then
        print_success "All services started successfully!"
        
        print_header "Access Your Application"
        echo -e "  🌐 Web Application: ${BLUE}http://localhost:8000${NC}"
        echo -e "  📚 API Docs (Swagger): ${BLUE}http://localhost:8000/docs${NC}"
        echo -e "  🔄 Nginx Reverse Proxy: ${BLUE}http://localhost${NC}"
        echo -e "  🗄️  PostgreSQL: ${BLUE}localhost:5432${NC}"
        
        print_header "Default Credentials"
        echo -e "  👤 Username: ${BLUE}admin${NC}"
        echo -e "  🔐 Password: ${BLUE}admin123${NC}"
        
        print_header "Useful Commands"
        echo -e "  View logs: ${BLUE}docker-compose logs -f${NC}"
        echo -e "  Stop services: ${BLUE}docker-compose stop${NC}"
        echo -e "  Restart services: ${BLUE}docker-compose restart${NC}"
        echo -e "  Access bash: ${BLUE}docker-compose exec app bash${NC}"
        echo -e "  View services: ${BLUE}docker-compose ps${NC}"
    else
        print_error "Services failed to start. Check logs with: docker-compose logs"
        exit 1
    fi
}

cmd_stop() {
    print_header "Stopping Services"
    docker-compose stop
    print_success "Services stopped"
}

cmd_restart() {
    print_header "Restarting Services"
    docker-compose restart
    print_success "Services restarted"
}

cmd_logs() {
    print_header "Viewing Live Logs"
    echo -e "${YELLOW}Press Ctrl+C to stop viewing logs${NC}\n"
    docker-compose logs -f "${@:2}"
}

cmd_status() {
    print_header "Service Status"
    docker-compose ps
}

cmd_clean() {
    print_header "Cleaning Up"
    print_info "This will remove all containers and volumes..."
    read -p "Are you sure? (yes/no): " confirm
    
    if [ "$confirm" = "yes" ]; then
        docker-compose down -v
        print_success "All containers and volumes removed"
    else
        print_info "Cleanup cancelled"
    fi
}

cmd_seed() {
    print_header "Seeding Admin User"
    docker-compose exec app python seed_admin.py
}

cmd_bash() {
    print_header "Accessing App Container"
    docker-compose exec app bash
}

cmd_database() {
    print_header "Accessing PostgreSQL"
    docker-compose exec postgres psql -U husain -d ticket
}

cmd_build() {
    print_header "Building Docker Images"
    docker-compose build
    print_success "Images built successfully"
}

cmd_help() {
    cat << EOF
${BLUE}╔════════════════════════════════════════╗${NC}
${BLUE}║  Ticket Support System - Docker Help    ${NC}
${BLUE}╚════════════════════════════════════════╝${NC}

${YELLOW}Usage:${NC} $0 [command]

${YELLOW}Commands:${NC}
  start      - Build and start all services
  stop       - Stop all services
  restart    - Restart all services
  status     - Show service status
  logs       - View live logs
  clean      - Remove all containers and volumes
  seed       - Create admin user
  bash       - Access app container shell
  db         - Access PostgreSQL CLI
  build      - Build Docker images
  help       - Show this help message

${YELLOW}Examples:${NC}
  $0 start              # Start everything
  $0 logs app           # View app logs
  $0 logs -f postgres   # View database logs
  $0 bash               # Access container shell
  $0 stop               # Stop all services

${YELLOW}For more details, see DOCKER_GUIDE.md${NC}

EOF
}

# Main script
case "${1:-help}" in
    start)
        cmd_start
        ;;
    stop)
        cmd_stop
        ;;
    restart)
        cmd_restart
        ;;
    logs)
        cmd_logs "$@"
        ;;
    status)
        cmd_status
        ;;
    clean)
        cmd_clean
        ;;
    seed)
        cmd_seed
        ;;
    bash)
        cmd_bash
        ;;
    db|database)
        cmd_database
        ;;
    build)
        cmd_build
        ;;
    help|--help|-h)
        cmd_help
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        cmd_help
        exit 1
        ;;
esac
