#!/bin/bash

# 🧪 Master Test Script: Run All E2E Tests
# Executes all end-to-end test scripts in sequence

set -e

echo "================================================"
echo "🚀 Running All End-to-End Tests"
echo "================================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$( cd "${SCRIPT_DIR}/.." && pwd )"

cd "${PROJECT_DIR}"

# Track results
TESTS_PASSED=0
TESTS_FAILED=0
FAILED_TESTS=()

# Function to run a test script
run_test() {
  local test_name=$1
  local test_script=$2
  
  echo ""
  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
  echo -e "${CYAN}Running: ${test_name}${NC}"
  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
  echo ""
  
  if bash "${test_script}"; then
    echo ""
    echo -e "${GREEN}✅ ${test_name} PASSED${NC}"
    TESTS_PASSED=$((TESTS_PASSED + 1))
  else
    echo ""
    echo -e "${RED}❌ ${test_name} FAILED${NC}"
    TESTS_FAILED=$((TESTS_FAILED + 1))
    FAILED_TESTS+=("${test_name}")
  fi
}

# Start timestamp
START_TIME=$(date +%s)

# Test 1: Docker Setup
run_test "Docker Setup Verification" "${SCRIPT_DIR}/test_docker_setup.sh"

# Wait a bit for services to stabilize
echo ""
echo "⏳ Waiting for services to stabilize..."
sleep 5

# Test 2: Authentication Flow
run_test "Authentication Flow" "${SCRIPT_DIR}/test_auth_flow.sh"

# Test 3: Expenses CRUD Flow
run_test "Expenses CRUD Flow" "${SCRIPT_DIR}/test_expenses_flow.sh"

# Test 4: Reports and Analytics
run_test "Reports and Analytics" "${SCRIPT_DIR}/test_reports_flow.sh"

# End timestamp
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))

# Print final results
echo ""
echo "================================================"
echo "📊 Test Results Summary"
echo "================================================"
echo ""
echo -e "${GREEN}✅ Tests Passed: ${TESTS_PASSED}${NC}"
echo -e "${RED}❌ Tests Failed: ${TESTS_FAILED}${NC}"
echo ""
echo "⏱️  Total Duration: ${DURATION} seconds"
echo ""

if [ ${TESTS_FAILED} -gt 0 ]; then
  echo -e "${RED}Failed Tests:${NC}"
  for test in "${FAILED_TESTS[@]}"; do
    echo "  • ${test}"
  done
  echo ""
  echo "================================================"
  echo -e "${RED}❌ Some tests failed!${NC}"
  echo "================================================"
  exit 1
else
  echo "================================================"
  echo -e "${GREEN}🎉 All tests passed successfully!${NC}"
  echo "================================================"
  echo ""
  echo "✨ Your Expense Tracker application is fully functional!"
  echo ""
  echo "Next steps:"
  echo "  1. Access the app: http://localhost:5173"
  echo "  2. View API docs: http://localhost:8000/docs"
  echo "  3. Check logs: docker-compose logs -f"
  echo ""
fi

