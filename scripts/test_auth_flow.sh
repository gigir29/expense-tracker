#!/bin/bash

# 🧪 Test Script: Authentication Flow
# Tests user registration, login, and profile access

set -e

BASE_URL="http://localhost:8000/api/v1"
TIMESTAMP=$(date +%s)
TEST_EMAIL="test_${TIMESTAMP}@example.com"
TEST_PASSWORD="TestPass123!"
TEST_NAME="Test User ${TIMESTAMP}"

echo "================================================"
echo "🧪 Testing Authentication Flow"
echo "================================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Register new user
echo "📝 Test 1: Register new user"
echo "Email: ${TEST_EMAIL}"
REGISTER_RESPONSE=$(curl -s -X POST "${BASE_URL}/auth/register" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"${TEST_EMAIL}\",
    \"name\": \"${TEST_NAME}\",
    \"password\": \"${TEST_PASSWORD}\"
  }")

if echo "${REGISTER_RESPONSE}" | grep -q "access_token"; then
  echo -e "${GREEN}✅ Registration successful${NC}"
  ACCESS_TOKEN=$(echo "${REGISTER_RESPONSE}" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
  echo "Token: ${ACCESS_TOKEN:0:20}..."
else
  echo -e "${RED}❌ Registration failed${NC}"
  echo "Response: ${REGISTER_RESPONSE}"
  exit 1
fi
echo ""

# Test 2: Login with credentials
echo "📝 Test 2: Login with credentials"
LOGIN_RESPONSE=$(curl -s -X POST "${BASE_URL}/auth/login" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"${TEST_EMAIL}\",
    \"password\": \"${TEST_PASSWORD}\"
  }")

if echo "${LOGIN_RESPONSE}" | grep -q "access_token"; then
  echo -e "${GREEN}✅ Login successful${NC}"
  ACCESS_TOKEN=$(echo "${LOGIN_RESPONSE}" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
else
  echo -e "${RED}❌ Login failed${NC}"
  echo "Response: ${LOGIN_RESPONSE}"
  exit 1
fi
echo ""

# Test 3: Get user profile
echo "📝 Test 3: Get user profile"
PROFILE_RESPONSE=$(curl -s -X GET "${BASE_URL}/auth/me" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

if echo "${PROFILE_RESPONSE}" | grep -q "${TEST_EMAIL}"; then
  echo -e "${GREEN}✅ Profile retrieved successfully${NC}"
  echo "User: $(echo "${PROFILE_RESPONSE}" | grep -o '"name":"[^"]*' | cut -d'"' -f4)"
  USER_ID=$(echo "${PROFILE_RESPONSE}" | grep -o '"id":[0-9]*' | cut -d':' -f2)
  echo "User ID: ${USER_ID}"
else
  echo -e "${RED}❌ Profile retrieval failed${NC}"
  echo "Response: ${PROFILE_RESPONSE}"
  exit 1
fi
echo ""

# Test 4: Login with wrong password
echo "📝 Test 4: Login with wrong password (should fail)"
WRONG_LOGIN_RESPONSE=$(curl -s -X POST "${BASE_URL}/auth/login" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"${TEST_EMAIL}\",
    \"password\": \"WrongPassword123!\"
  }")

if echo "${WRONG_LOGIN_RESPONSE}" | grep -q "detail"; then
  echo -e "${GREEN}✅ Wrong password correctly rejected${NC}"
else
  echo -e "${RED}❌ Wrong password was accepted (security issue!)${NC}"
  exit 1
fi
echo ""

# Test 5: Access protected route without token
echo "📝 Test 5: Access protected route without token (should fail)"
NO_TOKEN_RESPONSE=$(curl -s -X GET "${BASE_URL}/auth/me")

if echo "${NO_TOKEN_RESPONSE}" | grep -q "detail"; then
  echo -e "${GREEN}✅ Protected route correctly requires authentication${NC}"
else
  echo -e "${RED}❌ Protected route accessible without token (security issue!)${NC}"
  exit 1
fi
echo ""

# Test 6: Update profile
echo "📝 Test 6: Update user profile"
UPDATE_RESPONSE=$(curl -s -X PUT "${BASE_URL}/auth/me" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"${TEST_NAME} (Updated)\"
  }")

if echo "${UPDATE_RESPONSE}" | grep -q "Updated"; then
  echo -e "${GREEN}✅ Profile updated successfully${NC}"
else
  echo -e "${RED}❌ Profile update failed${NC}"
  echo "Response: ${UPDATE_RESPONSE}"
  exit 1
fi
echo ""

echo "================================================"
echo -e "${GREEN}🎉 All authentication tests passed!${NC}"
echo "================================================"
echo ""
echo "Summary:"
echo "- User registered: ${TEST_EMAIL}"
echo "- Login successful"
echo "- Profile access verified"
echo "- Security checks passed"
echo "- Profile update successful"
echo ""
echo "Access Token (save for other tests):"
echo "${ACCESS_TOKEN}"
echo ""

