# Contributing to Ticket Support System

Thank you for your interest in contributing! This guide will help you understand how to contribute to this project.

## 📋 Table of Contents
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Code Style](#code-style)
- [Making Changes](#making-changes)
- [Commit Conventions](#commit-conventions)
- [Pull Request Process](#pull-request-process)

---

## Getting Started

### Prerequisites
- Python 3.10+
- Docker & Docker Compose (for containerized development)
- Git
- PostgreSQL client tools (optional, for debugging)

### Quick Setup
```bash
# Clone the repository
git clone <repository-url>
cd Ticket-Support-System

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Start development environment
make docker-start
```

---

## Development Setup

### Local Development (No Docker)
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Run the application
python -m uvicorn app.main:app --reload

# Application will be available at http://localhost:8000
```

### Docker Development
```bash
# Start all containers
make docker-start

# View logs
make docker-logs

# Open container shell
make docker-shell

# Stop containers
make docker-stop
```

### Database Connection
- **Local Development**: Uses local PostgreSQL (configure in `.env`)
- **Docker Development**: Uses PostgreSQL container via `docker-compose.yml`
- **Production**: Uses remote database (configure in `.env`)

---

## Code Style

### Python Style Guide
We follow **PEP 8** with these conventions:

```python
# Good: Clear, descriptive names
def create_api_key_for_user(user_id: int) -> str:
    """Create a new API key for the specified user."""
    pass

# Bad: Unclear naming
def make_key(u):
    pass
```

### Project Structure
```
app/
├── models/        # Database models
├── schemas/       # Pydantic validation schemas
├── services/      # Business logic
├── routes/        # API endpoints
└── utils/         # Helper functions
```

### Naming Conventions
- **Modules**: `lowercase_with_underscores`
- **Classes**: `PascalCase`
- **Functions**: `lowercase_with_underscores`
- **Constants**: `UPPERCASE_WITH_UNDERSCORES`

### Type Hints
Always include type hints:

```python
# Good
from typing import Optional, List
from pydantic import BaseModel

def get_user_tickets(user_id: int) -> List[dict]:
    """Retrieve all tickets for a user."""
    pass

# Bad
def get_user_tickets(user_id):
    pass
```

### Documentation
Use docstrings in Google format:

```python
def create_ticket(user_id: int, title: str, description: str) -> dict:
    """Create a new support ticket.
    
    Args:
        user_id: The ID of the user creating the ticket
        title: The ticket title
        description: Detailed ticket description
        
    Returns:
        A dictionary containing the created ticket details
        
    Raises:
        ValueError: If user_id is invalid
        RuntimeError: If database connection fails
    """
    pass
```

---

## Making Changes

### Branch Naming
Use descriptive branch names:

```bash
# Features
git checkout -b feature/add-ticket-analytics

# Bugfixes
git checkout -b bugfix/fix-login-timeout

# Documentation
git checkout -b docs/update-api-guide

# Hotfixes
git checkout -b hotfix/security-patch
```

### File Organization
When adding new files:

1. **Models**: Add to `app/models/`
2. **Schemas**: Add to `app/schemas/`
3. **Routes**: Add to `app/routes/`
4. **Services**: Add to `app/services/`
5. **Tests**: Add to `tests/` (create if needed)

### Adding Features

1. **Create a feature branch**
   ```bash
   git checkout -b feature/my-feature
   ```

2. **Make your changes**
   - Write code following style guide
   - Add type hints
   - Include docstrings
   - Update related documentation

3. **Test your changes**
   ```bash
   make test
   make lint
   ```

4. **Verify in Docker**
   ```bash
   make docker-restart
   make docker-logs
   ```

### Modifying Database Models
If you modify `app/models/`:

1. **Update the schema** in `app/schemas/`
2. **Test with actual database**
3. **Create migration** (if using Alembic)
4. **Update documentation** in `docs/`

---

## Commit Conventions

### Commit Message Format
```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types
- `feat`: A new feature
- `fix`: A bug fix
- `docs`: Documentation only changes
- `style`: Changes that don't affect code meaning (formatting, etc.)
- `refactor`: Code change that neither fixes a bug nor adds a feature
- `perf`: Code change that improves performance
- `test`: Adding missing tests or correcting existing tests
- `chore`: Changes to build process, dependencies, etc.

### Examples

**Good commit messages:**
```bash
git commit -m "feat(auth): add API key validation for requests"
git commit -m "fix(tickets): resolve null pointer when listing closed tickets"
git commit -m "docs(api): update authentication section with examples"
git commit -m "refactor(services): consolidate duplicate code in auth_service.py"
```

**Bad commit messages:**
```bash
git commit -m "fix stuff"
git commit -m "updated file"
git commit -m "wip"
```

### Commit Best Practices
- One logical change per commit
- Write clear, concise messages
- Reference related issues: `Fixes #123`
- Keep commits focused and reviewable

---

## Pull Request Process

### Before Submitting

1. **Update your branch**
   ```bash
   git fetch origin
   git rebase origin/main
   ```

2. **Run tests and linting**
   ```bash
   make lint
   make test
   make clean
   ```

3. **Verify Docker still works**
   ```bash
   make docker-restart
   ```

4. **Review your own changes first**
   - Check diff: `git diff origin/main`
   - Test in Docker environment
   - Verify no sensitive data is committed

### Submitting PR

1. **Push to your fork**
   ```bash
   git push origin feature/my-feature
   ```

2. **Create Pull Request**
   - Use clear title: `feat(auth): add multi-factor authentication`
   - Reference related issues
   - Explain what changed and why

3. **PR Description Template**
   ```markdown
   ## Description
   Brief description of what this PR does.
   
   ## Motivation
   Why is this change needed? What problem does it solve?
   
   ## Changes
   - Change 1
   - Change 2
   - Change 3
   
   ## Testing
   How was this tested? What scenarios were verified?
   
   ## Screenshots (if applicable)
   Add screenshots for UI changes.
   
   ## Checklist
   - [ ] Code follows style guidelines
   - [ ] Changes are documented
   - [ ] Tests pass locally
   - [ ] Docker builds successfully
   - [ ] No breaking changes
   ```

### Review Process

Your PR will be reviewed for:
- ✅ Code style compliance
- ✅ Type hints present
- ✅ Docstrings included
- ✅ Tests passing
- ✅ No breaking changes
- ✅ Documentation updated

---

## Common Tasks

### Adding a New API Endpoint

1. **Create schema** in `app/schemas/`:
   ```python
   class TicketCreate(BaseModel):
       title: str
       description: str
   ```

2. **Create route** in `app/routes/`:
   ```python
   @router.post("/tickets", response_model=dict)
   async def create_ticket(ticket: TicketCreate):
       """Create a new ticket."""
       return await ticket_service.create(ticket)
   ```

3. **Update documentation** in `docs/API_KEY_GUIDE.md`

4. **Test the endpoint**
   ```bash
   curl -X POST http://localhost/api/tickets \
     -H "Authorization: Bearer <token>" \
     -d '{"title": "Test", "description": "Test"}'
   ```

### Adding a New Database Model

1. **Create model** in `app/models/`:
   ```python
   class Survey(Base):
       __tablename__ = "surveys"
       id = Column(Integer, primary_key=True)
       title = Column(String)
   ```

2. **Create schema** in `app/schemas/`

3. **Update database** (run migration or recreate tables)

4. **Add routes** in `app/routes/`

5. **Test thoroughly** in Docker environment

### Writing Tests

Place tests in `tests/` directory:

```python
import pytest
from app.services.auth_service import verify_password

def test_password_verification():
    """Test that password verification works correctly."""
    hashed = hash_password("mypassword")
    assert verify_password("mypassword", hashed) is True
    assert verify_password("wrongpassword", hashed) is False
```

Run tests:
```bash
make test
```

---

## Troubleshooting

### Docker won't start
```bash
make docker-clean
make docker-build
make docker-start
```

### Python dependencies issue
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Database connection error
- Check `.env` file
- Verify PostgreSQL is running
- Check database credentials

### Port already in use
```bash
# Find and kill process on port 8000
lsof -i :8000
kill -9 <PID>
```

---

## Getting Help

- **Questions?** Check existing documentation in `docs/`
- **Found a bug?** Create an Issue with details
- **Need guidance?** Ask in discussions or reach out
- **Setup problems?** See `docs/DOCKER_INSTALL.md`

---

## Code Review Checklist

Before submitting code for review:

- [ ] Follows PEP 8 style guide
- [ ] All functions have type hints
- [ ] All classes have docstrings
- [ ] No hardcoded credentials or secrets
- [ ] Tests pass locally
- [ ] Docker setup verified
- [ ] Documentation updated
- [ ] No unnecessary dependencies added
- [ ] Commit messages follow conventions
- [ ] Ready for production use

---

## License

By contributing, you agree that your contributions will be licensed under the project's existing license.

---

**Thank you for contributing! 🚀**

*Last Updated: December 14, 2025*
