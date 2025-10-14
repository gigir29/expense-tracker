# 🧪 Testing Scripts

This directory contains automated testing scripts for the Expense Tracker application.

## 📋 Available Scripts

### 🚀 Quick Start

**`quick_start.sh`** - One-command setup and start
```bash
./scripts/quick_start.sh
```
- Checks prerequisites (Docker, ports)
- Creates `.env` file if needed
- Generates secure `SECRET_KEY`
- Starts all services
- Waits for services to be ready
- Opens browser (optional)

### 🧪 Testing Scripts

**`run_all_tests.sh`** - Master test script (runs all tests)
```bash
./scripts/run_all_tests.sh
```

**`test_docker_setup.sh`** - Verify Docker services
```bash
./scripts/test_docker_setup.sh
```
Tests:
- Docker daemon
- Service status
- Health checks
- Database connectivity
- Redis connectivity
- Volume persistence
- Network configuration

**`test_auth_flow.sh`** - Test authentication
```bash
./scripts/test_auth_flow.sh
```
Tests:
- User registration
- Login/logout
- JWT token generation
- Profile access
- Password validation
- Protected routes

**`test_expenses_flow.sh`** - Test expenses CRUD
```bash
# Optionally provide ACCESS_TOKEN
export ACCESS_TOKEN="your_token_here"
./scripts/test_expenses_flow.sh
```
Tests:
- Create category
- Create expense
- Read expense
- Update expense
- Delete expense
- Search expenses
- List with pagination
- Statistics

**`test_reports_flow.sh`** - Test reports and analytics
```bash
export ACCESS_TOKEN="your_token_here"
./scripts/test_reports_flow.sh
```
Tests:
- Summary statistics
- Monthly trend
- Category breakdown
- Payment method breakdown
- Date range filters
- Month comparison
- CSV export
- PDF export

**`test_production.sh`** - Test production setup
```bash
./scripts/test_production.sh
```
Tests:
- Production build
- Nginx configuration
- Security headers
- Gzip compression
- Multiple Uvicorn workers
- Debug mode disabled
- Production optimizations

### 🛠️ Utility Scripts

**`cleanup.sh`** - Clean up Docker resources
```bash
# Stop services only
./scripts/cleanup.sh

# Stop services and remove volumes (deletes all data)
./scripts/cleanup.sh --all
```

## 📖 Usage Examples

### Complete E2E Testing Workflow

```bash
# 1. Quick start (if not running)
./scripts/quick_start.sh

# 2. Run all tests
./scripts/run_all_tests.sh

# 3. Or run individual tests
./scripts/test_auth_flow.sh
./scripts/test_expenses_flow.sh
./scripts/test_reports_flow.sh

# 4. Test production setup
./scripts/test_production.sh

# 5. Cleanup when done
./scripts/cleanup.sh --all
```

### Testing After Code Changes

```bash
# Restart services with new code
docker-compose restart backend

# Run specific test
./scripts/test_auth_flow.sh

# Or run all tests
./scripts/run_all_tests.sh
```

### Manual API Testing

```bash
# Register a user and save token
RESPONSE=$(curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "manual@test.com",
    "name": "Manual Tester",
    "password": "TestPass123!"
  }')

# Extract token
export ACCESS_TOKEN=$(echo $RESPONSE | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

# Use token in other scripts
./scripts/test_expenses_flow.sh
./scripts/test_reports_flow.sh
```

## 🎯 Test Coverage

### T33.1: Authentication Flow ✅
- [x] User registration
- [x] Email validation
- [x] Password validation
- [x] Login
- [x] Token generation
- [x] Protected routes
- [x] Profile access

### T33.2: Expenses CRUD ✅
- [x] Create category
- [x] Create expense
- [x] Read expense
- [x] Update expense
- [x] Delete expense
- [x] List with pagination
- [x] Search functionality
- [x] Statistics

### T33.3: Reports ✅
- [x] Summary statistics
- [x] Monthly trends
- [x] Category breakdown
- [x] Payment method breakdown
- [x] Date range filters
- [x] Month comparison

### T33.4: Data Export ✅
- [x] CSV export
- [x] PDF export
- [x] Filtered exports

### T33.5: Docker ✅
- [x] Service orchestration
- [x] Health checks
- [x] Data persistence
- [x] Development setup
- [x] Production setup

## 🔍 Debugging

### View logs during tests:
```bash
# Terminal 1: Run tests
./scripts/run_all_tests.sh

# Terminal 2: Watch logs
docker-compose logs -f
```

### Check specific service:
```bash
docker-compose logs backend
docker-compose logs frontend
docker-compose logs db
docker-compose logs redis
```

### Access database during tests:
```bash
docker-compose exec db psql -U postgres -d expense_tracker

# Inside psql:
\dt                              # List tables
SELECT * FROM users;             # View users
SELECT * FROM expenses LIMIT 5;  # View expenses
\q                               # Quit
```

### Access Redis:
```bash
docker-compose exec redis redis-cli -a redis_password

# Inside redis-cli:
KEYS *          # List all keys
INFO            # Server info
quit            # Exit
```

## 📝 Notes

- All scripts use colored output for better readability
- Scripts automatically handle authentication when needed
- Failed tests show detailed error messages
- All scripts are idempotent (safe to run multiple times)
- Test data is created with timestamps to avoid conflicts

## 🐛 Common Issues

### Port already in use:
```bash
# Find process using port
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Docker not responding:
```bash
# Restart Docker Desktop
# Or from command line:
docker-compose down
docker system prune -a
docker-compose up -d --build
```

### Tests failing after code changes:
```bash
# Rebuild images
docker-compose down
docker-compose up -d --build

# Run tests again
./scripts/run_all_tests.sh
```

### Database migrations out of sync:
```bash
# Run migrations manually
docker-compose exec backend alembic upgrade head

# Check current migration
docker-compose exec backend alembic current
```

## 📚 Additional Resources

- Main testing guide: `../TESTING_GUIDE.md`
- API documentation: http://localhost:8000/docs
- Project README: `../README.md`
- Task list: `../tasks/0001-tasks-expense-tracker.md`

## 🤝 Contributing

When adding new features:
1. Update corresponding test script
2. Add test cases to `run_all_tests.sh`
3. Update this README
4. Ensure all tests pass before committing

---

**Happy Testing! 🎉**

