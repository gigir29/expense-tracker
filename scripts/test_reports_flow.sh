#!/bin/bash

# 🧪 Test Script: Reports and Analytics Flow
# Tests report generation, filtering, and statistics

set -e

BASE_URL="http://localhost:8000/api/v1"
TIMESTAMP=$(date +%s)

echo "================================================"
echo "📊 Testing Reports and Analytics Flow"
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
  
  TEST_EMAIL="test_reports_${TIMESTAMP}@example.com"
  REGISTER_RESPONSE=$(curl -s -X POST "${BASE_URL}/auth/register" \
    -H "Content-Type: application/json" \
    -d "{
      \"email\": \"${TEST_EMAIL}\",
      \"name\": \"Reports Test User\",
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

# Setup: Create categories and expenses
echo "🔧 Setup: Creating test data..."

# Create categories
CATEGORIES=("Groceries:10B981" "Transport:3B82F6" "Entertainment:8B5CF6")
CATEGORY_IDS=()

for cat_data in "${CATEGORIES[@]}"; do
  IFS=':' read -r cat_name cat_color <<< "$cat_data"
  
  CAT_RESPONSE=$(curl -s -X POST "${BASE_URL}/categories/" \
    -H "Authorization: Bearer ${ACCESS_TOKEN}" \
    -H "Content-Type: application/json" \
    -d "{
      \"name\": \"${cat_name} ${TIMESTAMP}\",
      \"color\": \"#${cat_color}\"
    }")
  
  CAT_ID=$(echo "${CAT_RESPONSE}" | grep -o '"id":[0-9]*' | cut -d':' -f2 | head -1)
  CATEGORY_IDS+=("${CAT_ID}")
  echo "  - Created category: ${cat_name} (ID: ${CAT_ID})"
done

# Create expenses across different dates
TODAY=$(date +%Y-%m-%d)
LAST_MONTH=$(date -v-1m +%Y-%m-%d 2>/dev/null || date -d "1 month ago" +%Y-%m-%d)
TWO_MONTHS_AGO=$(date -v-2m +%Y-%m-%d 2>/dev/null || date -d "2 months ago" +%Y-%m-%d)

DATES=("${TODAY}" "${TODAY}" "${LAST_MONTH}" "${LAST_MONTH}" "${TWO_MONTHS_AGO}")
AMOUNTS=(50 75 100 60 45)
PAYMENT_METHODS=("Credit Card" "Cash" "Debit Card" "Credit Card" "Cash")

for i in {0..4}; do
  CAT_INDEX=$((i % 3))
  curl -s -X POST "${BASE_URL}/expenses/" \
    -H "Authorization: Bearer ${ACCESS_TOKEN}" \
    -H "Content-Type: application/json" \
    -d "{
      \"amount\": ${AMOUNTS[i]},
      \"category_id\": ${CATEGORY_IDS[CAT_INDEX]},
      \"description\": \"Test expense ${i}\",
      \"expense_date\": \"${DATES[i]}\",
      \"payment_method\": \"${PAYMENT_METHODS[i]}\"
    }" > /dev/null
done

echo -e "${GREEN}✅ Test data created${NC}"
echo ""

# Test 1: Get summary statistics
echo "📝 Test 1: Get summary statistics"
SUMMARY_RESPONSE=$(curl -s -X GET "${BASE_URL}/reports/summary" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${SUMMARY_RESPONSE}" | grep -q "total_amount"; then
  echo -e "${GREEN}✅ Summary statistics retrieved${NC}"
  TOTAL=$(echo "${SUMMARY_RESPONSE}" | grep -o '"total_amount":"[^"]*' | cut -d'"' -f4)
  COUNT=$(echo "${SUMMARY_RESPONSE}" | grep -o '"total_expenses":[0-9]*' | cut -d':' -f2)
  echo "Total Amount: \$${TOTAL}"
  echo "Total Expenses: ${COUNT}"
else
  echo -e "${RED}❌ Summary retrieval failed${NC}"
  echo "Response: ${SUMMARY_RESPONSE}"
  exit 1
fi
echo ""

# Test 2: Get monthly trend
echo "📝 Test 2: Get monthly trend"
TREND_RESPONSE=$(curl -s -X GET "${BASE_URL}/reports/monthly-trend?months=3" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${TREND_RESPONSE}" | grep -q "month"; then
  echo -e "${GREEN}✅ Monthly trend retrieved${NC}"
  MONTHS_COUNT=$(echo "${TREND_RESPONSE}" | grep -o '"month":"' | wc -l | tr -d ' ')
  echo "Months in report: ${MONTHS_COUNT}"
else
  echo -e "${RED}❌ Monthly trend retrieval failed${NC}"
  echo "Response: ${TREND_RESPONSE}"
  exit 1
fi
echo ""

# Test 3: Get category breakdown
echo "📝 Test 3: Get category breakdown"
BREAKDOWN_RESPONSE=$(curl -s -X GET "${BASE_URL}/reports/category-breakdown" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${BREAKDOWN_RESPONSE}" | grep -q "category"; then
  echo -e "${GREEN}✅ Category breakdown retrieved${NC}"
  CATEGORIES_COUNT=$(echo "${BREAKDOWN_RESPONSE}" | grep -o '"category":"' | wc -l | tr -d ' ')
  echo "Categories in report: ${CATEGORIES_COUNT}"
else
  echo -e "${RED}❌ Category breakdown retrieval failed${NC}"
  echo "Response: ${BREAKDOWN_RESPONSE}"
  exit 1
fi
echo ""

# Test 4: Get payment method breakdown
echo "📝 Test 4: Get payment method breakdown"
PAYMENT_RESPONSE=$(curl -s -X GET "${BASE_URL}/reports/payment-method-breakdown" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${PAYMENT_RESPONSE}" | grep -q "payment_method"; then
  echo -e "${GREEN}✅ Payment method breakdown retrieved${NC}"
  METHODS_COUNT=$(echo "${PAYMENT_RESPONSE}" | grep -o '"payment_method":"' | wc -l | tr -d ' ')
  echo "Payment methods in report: ${METHODS_COUNT}"
else
  echo -e "${RED}❌ Payment method breakdown retrieval failed${NC}"
  echo "Response: ${PAYMENT_RESPONSE}"
  exit 1
fi
echo ""

# Test 5: Get date range statistics
echo "📝 Test 5: Get date range statistics"
START_DATE=$(date -v-3m +%Y-%m-%d 2>/dev/null || date -d "3 months ago" +%Y-%m-%d)
END_DATE=$(date +%Y-%m-%d)

RANGE_RESPONSE=$(curl -s -X GET "${BASE_URL}/reports/date-range?start_date=${START_DATE}&end_date=${END_DATE}" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${RANGE_RESPONSE}" | grep -q "total_amount"; then
  echo -e "${GREEN}✅ Date range statistics retrieved${NC}"
  echo "Date range: ${START_DATE} to ${END_DATE}"
else
  echo -e "${RED}❌ Date range statistics retrieval failed${NC}"
  echo "Response: ${RANGE_RESPONSE}"
  exit 1
fi
echo ""

# Test 6: Get month comparison
echo "📝 Test 6: Get month comparison"
CURRENT_MONTH=$(date +%Y-%m)
LAST_MONTH_STR=$(date -v-1m +%Y-%m 2>/dev/null || date -d "1 month ago" +%Y-%m)

COMPARISON_RESPONSE=$(curl -s -X GET "${BASE_URL}/reports/compare-months?month1=${CURRENT_MONTH}&month2=${LAST_MONTH_STR}" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${COMPARISON_RESPONSE}" | grep -q "month1"; then
  echo -e "${GREEN}✅ Month comparison retrieved${NC}"
  echo "Comparing: ${CURRENT_MONTH} vs ${LAST_MONTH_STR}"
else
  echo -e "${RED}❌ Month comparison retrieval failed${NC}"
  echo "Response: ${COMPARISON_RESPONSE}"
  exit 1
fi
echo ""

# Test 7: Filter by category
echo "📝 Test 7: Filter reports by category"
FIRST_CATEGORY_ID=${CATEGORY_IDS[0]}
CATEGORY_FILTER_RESPONSE=$(curl -s -X GET "${BASE_URL}/reports/summary?category_id=${FIRST_CATEGORY_ID}" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${CATEGORY_FILTER_RESPONSE}" | grep -q "total_amount"; then
  echo -e "${GREEN}✅ Category filter applied successfully${NC}"
  FILTERED_TOTAL=$(echo "${CATEGORY_FILTER_RESPONSE}" | grep -o '"total_amount":"[^"]*' | cut -d'"' -f4)
  echo "Filtered total: \$${FILTERED_TOTAL}"
else
  echo -e "${RED}❌ Category filter failed${NC}"
  echo "Response: ${CATEGORY_FILTER_RESPONSE}"
  exit 1
fi
echo ""

# Test 8: Export CSV
echo "📝 Test 8: Export expenses as CSV"
CSV_RESPONSE=$(curl -s -X GET "${BASE_URL}/expenses/export/csv" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${CSV_RESPONSE}" | grep -q "Date,Amount,Category"; then
  echo -e "${GREEN}✅ CSV export successful${NC}"
  LINE_COUNT=$(echo "${CSV_RESPONSE}" | wc -l | tr -d ' ')
  echo "CSV lines: ${LINE_COUNT}"
else
  echo -e "${RED}❌ CSV export failed${NC}"
  echo "Response: ${CSV_RESPONSE:0:200}"
  exit 1
fi
echo ""

# Test 9: Export PDF
echo "📝 Test 9: Export expenses as PDF"
PDF_RESPONSE=$(curl -s -w "\n%{http_code}" -X GET "${BASE_URL}/expenses/export/pdf" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  -o /tmp/test_expenses.pdf)

HTTP_CODE=$(echo "${PDF_RESPONSE}" | tail -n1)

if [ "${HTTP_CODE}" = "200" ]; then
  echo -e "${GREEN}✅ PDF export successful${NC}"
  FILE_SIZE=$(wc -c < /tmp/test_expenses.pdf | tr -d ' ')
  echo "PDF size: ${FILE_SIZE} bytes"
  rm -f /tmp/test_expenses.pdf
else
  echo -e "${RED}❌ PDF export failed (HTTP ${HTTP_CODE})${NC}"
  exit 1
fi
echo ""

# Test 10: Top categories by spending
echo "📝 Test 10: Get top spending categories"
TOP_CATEGORIES_RESPONSE=$(curl -s -X GET "${BASE_URL}/reports/top-categories?limit=3" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${TOP_CATEGORIES_RESPONSE}" | grep -q "category"; then
  echo -e "${GREEN}✅ Top categories retrieved${NC}"
  TOP_COUNT=$(echo "${TOP_CATEGORIES_RESPONSE}" | grep -o '"category":"' | wc -l | tr -d ' ')
  echo "Top categories count: ${TOP_COUNT}"
else
  echo -e "${RED}❌ Top categories retrieval failed${NC}"
  echo "Response: ${TOP_CATEGORIES_RESPONSE}"
  exit 1
fi
echo ""

echo "================================================"
echo -e "${GREEN}🎉 All report tests passed!${NC}"
echo "================================================"
echo ""
echo "Summary:"
echo "- Summary statistics ✓"
echo "- Monthly trend (3 months) ✓"
echo "- Category breakdown ✓"
echo "- Payment method breakdown ✓"
echo "- Date range statistics ✓"
echo "- Month comparison ✓"
echo "- Category filtering ✓"
echo "- CSV export ✓"
echo "- PDF export ✓"
echo "- Top categories ✓"
echo ""

