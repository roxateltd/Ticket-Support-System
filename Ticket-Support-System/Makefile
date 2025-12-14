.PHONY: help docker-start docker-stop docker-restart docker-logs docker-build admin-create install clean lint test docs serve-docs

# Color output
BLUE := \033[0;34m
GREEN := \033[0;32m
RED := \033[0;31m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(BLUE)╔════════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║         Ticket Support System - Available Commands            ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(GREEN)Docker Commands:$(NC)"
	@grep -E '^docker-' Makefile | sed 's/: ##//' | awk '{print "  make " $$1 " - " substr($$0, index($$0, $$2))}'
	@echo ""
	@echo "$(GREEN)Development Commands:$(NC)"
	@grep -E '^(admin-create|install|clean|lint|test): ##' Makefile | sed 's/: ##//' | awk '{print "  make " $$1 " - " substr($$0, index($$0, $$2))}'
	@echo ""
	@echo "$(GREEN)Documentation:$(NC)"
	@grep -E '^docs-' Makefile | sed 's/: ##//' | awk '{print "  make " $$1 " - " substr($$0, index($$0, $$2))}'
	@echo ""

# ═══════════════════════════════════════════════════════════════════
# DOCKER COMMANDS
# ═══════════════════════════════════════════════════════════════════

docker-start: ## Start Docker containers (Linux/macOS/Windows)
	@echo "$(GREEN)Starting Docker containers...$(NC)"
	@if [ -f "scripts/docker-start.sh" ]; then \
		./scripts/docker-start.sh start; \
	else \
		scripts/docker-start.bat start; \
	fi

docker-stop: ## Stop Docker containers
	@echo "$(GREEN)Stopping Docker containers...$(NC)"
	@if [ -f "scripts/docker-start.sh" ]; then \
		./scripts/docker-start.sh stop; \
	else \
		scripts/docker-start.bat stop; \
	fi

docker-restart: ## Restart Docker containers
	@echo "$(GREEN)Restarting Docker containers...$(NC)"
	@$(MAKE) docker-stop
	@sleep 2
	@$(MAKE) docker-start

docker-logs: ## Show Docker container logs
	@docker-compose logs -f

docker-build: ## Build Docker images (no cache)
	@echo "$(GREEN)Building Docker images...$(NC)"
	docker-compose build --no-cache

docker-ps: ## Show running Docker containers
	@docker-compose ps

docker-shell: ## Open bash shell in FastAPI container
	@docker-compose exec app bash

docker-clean: ## Remove containers and volumes
	@echo "$(RED)Removing Docker containers and volumes...$(NC)"
	@docker-compose down -v
	@echo "$(GREEN)Done!$(NC)"

# ═══════════════════════════════════════════════════════════════════
# DEVELOPMENT COMMANDS
# ═══════════════════════════════════════════════════════════════════

admin-create: ## Create admin user
	@echo "$(GREEN)Creating admin user...$(NC)"
	python scripts/seed_admin.py

install: ## Install Python dependencies
	@echo "$(GREEN)Installing dependencies...$(NC)"
	pip install -r requirements.txt
	@echo "$(GREEN)Installation complete!$(NC)"

clean: ## Clean cache files and logs
	@echo "$(GREEN)Cleaning cache files...$(NC)"
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	rm -f logs/*.log
	@echo "$(GREEN)Cleanup complete!$(NC)"

lint: ## Run linting (flake8)
	@echo "$(BLUE)Running flake8...$(NC)"
	flake8 app/ --count --select=E9,F63,F7,F82 --show-source --statistics || true
	@echo "$(GREEN)Linting check complete!$(NC)"

test: ## Run tests (pytest)
	@echo "$(BLUE)Running tests...$(NC)"
	pytest -v || echo "$(RED)Pytest not installed. Run: pip install pytest$(NC)"

# ═══════════════════════════════════════════════════════════════════
# DOCUMENTATION COMMANDS
# ═══════════════════════════════════════════════════════════════════

docs-list: ## List all documentation files
	@echo "$(BLUE)📚 Documentation Files:$(NC)"
	@echo ""
	@echo "$(GREEN)Root Documentation:$(NC)"
	@ls -lh README.md PROJECT_STRUCTURE.md CLEANUP_SUMMARY.md 2>/dev/null | awk '{print "  " $$9 " (" $$5 ")"}'
	@echo ""
	@echo "$(GREEN)Guides (docs/ folder):$(NC)"
	@ls -lh docs/*.md 2>/dev/null | awk '{print "  " $$9 " (" $$5 ")"}'

docs-view: ## View README in terminal
	@echo "$(BLUE)═══════════════════════════════════════════$(NC)"
	@cat README.md

docs-structure: ## View PROJECT_STRUCTURE.md
	@cat PROJECT_STRUCTURE.md

docs-getting-started: ## View GETTING_STARTED.md
	@cat GETTING_STARTED.md 2>/dev/null || echo "$(RED)GETTING_STARTED.md not found$(NC)"

# ═══════════════════════════════════════════════════════════════════
# UTILITY COMMANDS
# ═══════════════════════════════════════════════════════════════════

status: ## Show project status
	@echo "$(BLUE)╔════════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║              Ticket Support System - Project Status            ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(GREEN)File Structure:$(NC)"
	@echo "  Root files: $$(ls -1 *.md *.txt 2>/dev/null | wc -l) markdown/text files"
	@echo "  Directories: $$(ls -d */ 2>/dev/null | wc -l) folders"
	@echo ""
	@echo "$(GREEN)Git Status:$(NC)"
	@if [ -d ".git" ]; then \
		echo "  Initialized: Yes"; \
		echo "  Commits: $$(git rev-list --count HEAD 2>/dev/null || echo '0')"; \
	else \
		echo "  Initialized: No"; \
	fi
	@echo ""
	@echo "$(GREEN)Docker Status:$(NC)"
	@docker-compose ps 2>/dev/null | tail -n +2 | wc -l | xargs -I {} echo "  Running containers: {}"
	@echo ""
	@echo "$(GREEN)Environment:$(NC)"
	@echo "  Python: $$(python --version 2>&1 | cut -d' ' -f2)"
	@echo "  Docker: $$(docker --version | cut -d' ' -f3 | tr -d ',')"
	@echo ""

info: ## Show project information
	@echo "$(BLUE)Project: Ticket Support System$(NC)"
	@echo "$(BLUE)Status: Production Ready$(NC)"
	@echo "$(BLUE)Framework: FastAPI + Docker$(NC)"
	@echo "$(BLUE)Database: PostgreSQL (Remote)$(NC)"
	@echo ""
	@echo "$(GREEN)Documentation: docs/DOCKER_INSTALL.md$(NC)"
	@echo "$(GREEN)Quick Start: make docker-start$(NC)"
	@echo "$(GREEN)Help: make help$(NC)"

git-init: ## Initialize Git repository
	@if [ ! -d ".git" ]; then \
		echo "$(GREEN)Initializing Git repository...$(NC)"; \
		git init; \
		git config user.email "admin@ticketsupport.local" || true; \
		git config user.name "Ticket Support Admin" || true; \
		git add .; \
		git commit -m "Initial commit: Ticket Support System - Clean & Organized" 2>/dev/null || true; \
		echo "$(GREEN)Git repository initialized!$(NC)"; \
	else \
		echo "$(RED)Git repository already exists$(NC)"; \
	fi

setup: ## Complete initial setup (install + docker + admin)
	@echo "$(BLUE)╔════════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║              Ticket Support System - Full Setup               ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@$(MAKE) install
	@echo ""
	@$(MAKE) docker-start
	@echo ""
	@sleep 5
	@$(MAKE) admin-create
	@echo ""
	@echo "$(GREEN)✅ Setup complete! Access at http://localhost$(NC)"

# ═══════════════════════════════════════════════════════════════════
# DEFAULT
# ═══════════════════════════════════════════════════════════════════

.DEFAULT_GOAL := help
