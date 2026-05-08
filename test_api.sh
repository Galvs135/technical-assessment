#!/bin/bash

echo "======================================"
echo "Customer Data Pipeline - Test Script"
echo "======================================"
echo ""

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "${YELLOW}Testing Flask Mock Server (Port 5000)${NC}"
echo "--------------------------------------"

echo "1. Health Check:"
curl -s http://localhost:5000/api/health | python -m json.tool
echo ""

echo "2. Get Customers (Page 1, Limit 5):"
curl -s "http://localhost:5000/api/customers?page=1&limit=5" | python -m json.tool
echo ""

echo "3. Get Single Customer (C001):"
curl -s http://localhost:5000/api/customers/C001 | python -m json.tool
echo ""

echo "4. Test 404 (Invalid Customer):"
curl -s http://localhost:5000/api/customers/INVALID | python -m json.tool
echo ""
echo ""

echo "${YELLOW}Testing FastAPI Pipeline Service (Port 8000)${NC}"
echo "--------------------------------------"

echo "1. Ingest Data from Flask to PostgreSQL:"
curl -s -X POST http://localhost:8000/api/ingest | python -m json.tool
echo ""

echo "2. Get Customers from Database (Page 1, Limit 5):"
curl -s "http://localhost:8000/api/customers?page=1&limit=5" | python -m json.tool
echo ""

echo "3. Get Single Customer from Database (C001):"
curl -s http://localhost:8000/api/customers/C001 | python -m json.tool
echo ""

echo "4. Test 404 from Database (Invalid Customer):"
curl -s http://localhost:8000/api/customers/INVALID | python -m json.tool
echo ""
echo ""

echo "${GREEN}======================================"
echo "All tests completed!"
echo "======================================${NC}"
echo ""
echo "Additional Resources:"
echo "- FastAPI Swagger UI: http://localhost:8000/docs"
echo "- FastAPI ReDoc: http://localhost:8000/redoc"
echo ""
