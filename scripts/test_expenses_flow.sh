#!/bin/bash

# 🧪 Test Script: Expenses CRUD Flow
# Tests creating, reading, updating, and deleting expenses

set -e

BASE_URL="http://localhost:8000/api/v1"
TIMESTAMP=$(date +%s)

echo "================================================"
echo "💰 Testing Expenses CRUD Flow"
echo "================================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check if ACCESS_TOKEN is provided
if [ -z "$ACCESS_TOKEN" ]; then
  echo -e "${YELLOW}⚠️  No ACCESS_TOKEN provided. Running auth flow first...${NC}"
  echo ""
  
  # Quick register and login
  TEST_EMAIL="test_exp_${TIMESTAMP}@example.com"
  REGISTER_RESPONSE=$(curl -s -X POST "${BASE_URL}/auth/register" \
    -H "Content-Type: application/json" \
    -d "{
      \"email\": \"${TEST_EMAIL}\",
      \"name\": \"Expense Test User\",
      \"password\": \"TestPass123!\"
    }")
  
  ACCESS_TOKEN=$(echo "${REGISTER_RESPONSE}" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
  
  if [ -z "$ACCESS_TOKEN" ]; then
    echo -e "${RED}❌ Failed to get access token${NC}"
    exit 1
  fi
  
  echo -e "${GREEN}✅ Authenticated successfully${NC}"
  echo ""
fi

echo "Using token: ${ACCESS_TOKEN:0:20}..."
echo ""

# Test 1: Create a category first
echo "📝 Test 1: Create category"
CATEGORY_RESPONSE=$(curl -s -X POST "${BASE_URL}/categories/" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Test Groceries ${TIMESTAMP}\",
    \"description\": \"Test category for groceries\",
    \"color\": \"#10B981\"
  }")

if echo "${CATEGORY_RESPONSE}" | grep -q "id"; then
  echo -e "${GREEN}✅ Category created successfully${NC}"
  CATEGORY_ID=$(echo "${CATEGORY_RESPONSE}" | grep -o '"id":[0-9]*' | cut -d':' -f2 | head -1)
  echo "Category ID: ${CATEGORY_ID}"
else
  echo -e "${RED}❌ Category creation failed${NC}"
  echo "Response: ${CATEGORY_RESPONSE}"
  exit 1
fi
echo ""

# Test 2: Create an expense
echo "📝 Test 2: Create expense"
TODAY=$(date +%Y-%m-%d)
EXPENSE_RESPONSE=$(curl -s -X POST "${BASE_URL}/expenses/" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{
    \"amount\": 50.00,
    \"category_id\": ${CATEGORY_ID},
    \"description\": \"Weekly grocery shopping\",
    \"expense_date\": \"${TODAY}\",
    \"payment_method\": \"Credit Card\"
  }")

if echo "${EXPENSE_RESPONSE}" | grep -q "id"; then
  echo -e "${GREEN}✅ Expense created successfully${NC}"
  EXPENSE_ID=$(echo "${EXPENSE_RESPONSE}" | grep -o '"id":[0-9]*' | cut -d':' -f2 | head -1)
  echo "Expense ID: ${EXPENSE_ID}"
  echo "Amount: $50.00"
else
  echo -e "${RED}❌ Expense creation failed${NC}"
  echo "Response: ${EXPENSE_RESPONSE}"
  exit 1
fi
echo ""

# Test 3: Get expense by ID
echo "📝 Test 3: Get expense by ID"
GET_EXPENSE_RESPONSE=$(curl -s -X GET "${BASE_URL}/expenses/${EXPENSE_ID}" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${GET_EXPENSE_RESPONSE}" | grep -q "Weekly grocery shopping"; then
  echo -e "${GREEN}✅ Expense retrieved successfully${NC}"
  echo "Description: $(echo "${GET_EXPENSE_RESPONSE}" | grep -o '"description":"[^"]*' | cut -d'"' -f4)"
else
  echo -e "${RED}❌ Expense retrieval failed${NC}"
  echo "Response: ${GET_EXPENSE_RESPONSE}"
  exit 1
fi
echo ""

# Test 4: List expenses
echo "📝 Test 4: List expenses"
LIST_RESPONSE=$(curl -s -X GET "${BASE_URL}/expenses/?limit=10&offset=0" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${LIST_RESPONSE}" | grep -q "expenses"; then
  echo -e "${GREEN}✅ Expenses listed successfully${NC}"
  TOTAL=$(echo "${LIST_RESPONSE}" | grep -o '"total":[0-9]*' | cut -d':' -f2)
  echo "Total expenses: ${TOTAL}"
else
  echo -e "${RED}❌ Expense listing failed${NC}"
  echo "Response: ${LIST_RESPONSE}"
  exit 1
fi
echo ""

# Test 5: Update expense
echo "📝 Test 5: Update expense"
UPDATE_RESPONSE=$(curl -s -X PUT "${BASE_URL}/expenses/${EXPENSE_ID}" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{
    \"amount\": 55.00,
    \"description\": \"Weekly grocery shopping (updated)\"
  }")

if echo "${UPDATE_RESPONSE}" | grep -q "updated"; then
  echo -e "${GREEN}✅ Expense updated successfully${NC}"
  echo "New amount: $55.00"
else
  echo -e "${RED}❌ Expense update failed${NC}"
  echo "Response: ${UPDATE_RESPONSE}"
  exit 1
fi
echo ""

# Test 6: Search expenses
echo "📝 Test 6: Search expenses"
SEARCH_RESPONSE=$(curl -s -X GET "${BASE_URL}/expenses/search/?q=grocery" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${SEARCH_RESPONSE}" | grep -q "grocery"; then
  echo -e "${GREEN}✅ Expense search successful${NC}"
  RESULTS=$(echo "${SEARCH_RESPONSE}" | grep -o '"total":[0-9]*' | cut -d':' -f2)
  echo "Found ${RESULTS} result(s)"
else
  echo -e "${RED}❌ Expense search failed${NC}"
  echo "Response: ${SEARCH_RESPONSE}"
  exit 1
fi
echo ""

# Test 7: Create multiple expenses for stats
echo "📝 Test 7: Create multiple expenses"
for i in {1..5}; do
  curl -s -X POST "${BASE_URL}/expenses/" \
    -H "Authorization: Bearer ${ACCESS_TOKEN}" \
    -H "Content-Type: application/json" \
    -d "{
      \"amount\": $((10 + i * 5)).00,
      \"category_id\": ${CATEGORY_ID},
      \"description\": \"Test expense ${i}\",
      \"expense_date\": \"${TODAY}\",
      \"payment_method\": \"Cash\"
    }" > /dev/null
done
echo -e "${GREEN}✅ Created 5 additional expenses${NC}"
echo ""

# Test 8: Get expense statistics
echo "📝 Test 8: Get expense statistics"
STATS_RESPONSE=$(curl -s -X GET "${BASE_URL}/expenses/stats/summary" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${STATS_RESPONSE}" | grep -q "total_amount"; then
  echo -e "${GREEN}✅ Statistics retrieved successfully${NC}"
  TOTAL_AMOUNT=$(echo "${STATS_RESPONSE}" | grep -o '"total_amount":"[^"]*' | cut -d'"' -f4)
  TOTAL_COUNT=$(echo "${STATS_RESPONSE}" | grep -o '"total_expenses":[0-9]*' | cut -d':' -f2)
  echo "Total Amount: \$${TOTAL_AMOUNT}"
  echo "Total Count: ${TOTAL_COUNT}"
else
  echo -e "${RED}❌ Statistics retrieval failed${NC}"
  echo "Response: ${STATS_RESPONSE}"
  exit 1
fi
echo ""

# Test 9: Delete expense
echo "📝 Test 9: Delete expense (soft delete)"
DELETE_RESPONSE=$(curl -s -X DELETE "${BASE_URL}/expenses/${EXPENSE_ID}" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${DELETE_RESPONSE}" | grep -q "deleted"; then
  echo -e "${GREEN}✅ Expense deleted successfully${NC}"
else
  echo -e "${RED}❌ Expense deletion failed${NC}"
  echo "Response: ${DELETE_RESPONSE}"
  exit 1
fi
echo ""

# Test 10: Verify expense is deleted
echo "📝 Test 10: Verify expense is deleted"
VERIFY_RESPONSE=$(curl -s -X GET "${BASE_URL}/expenses/${EXPENSE_ID}" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${VERIFY_RESPONSE}" | grep -q "detail"; then
  echo -e "${GREEN}✅ Deleted expense is not accessible${NC}"
else
  echo -e "${RED}❌ Deleted expense is still accessible${NC}"
  exit 1
fi
echo ""

echo "================================================"
echo -e "${GREEN}🎉 All expense tests passed!${NC}"
echo "================================================"
echo ""
echo "Summary:"
echo "- Category created: Test Groceries"
echo "- Expense created: \$50.00"
echo "- Expense retrieved by ID"
echo "- Expenses listed with pagination"
echo "- Expense updated: \$55.00"
echo "- Search functionality verified"
echo "- Multiple expenses created"
echo "- Statistics calculated"
echo "- Expense deleted (soft delete)"
echo "- Deletion verified"
echo ""

