@echo off

echo ======================================
echo Customer Data Pipeline - Test Script
echo ======================================
echo.

echo Testing Flask Mock Server (Port 5000)
echo --------------------------------------

echo 1. Health Check:
curl -s http://localhost:5000/api/health
echo.

echo 2. Get Customers (Page 1, Limit 5):
curl -s "http://localhost:5000/api/customers?page=1&limit=5"
echo.

echo 3. Get Single Customer (C001):
curl -s http://localhost:5000/api/customers/C001
echo.

echo 4. Test 404 (Invalid Customer):
curl -s http://localhost:5000/api/customers/INVALID
echo.
echo.

echo Testing FastAPI Pipeline Service (Port 8000)
echo --------------------------------------

echo 1. Ingest Data from Flask to PostgreSQL:
curl -s -X POST http://localhost:8000/api/ingest
echo.

echo 2. Get Customers from Database (Page 1, Limit 5):
curl -s "http://localhost:8000/api/customers?page=1&limit=5"
echo.

echo 3. Get Single Customer from Database (C001):
curl -s http://localhost:8000/api/customers/C001
echo.

echo 4. Test 404 from Database (Invalid Customer):
curl -s http://localhost:8000/api/customers/INVALID
echo.
echo.

echo ======================================
echo All tests completed!
echo ======================================
echo.
echo Additional Resources:
echo - FastAPI Swagger UI: http://localhost:8000/docs
echo - FastAPI ReDoc: http://localhost:8000/redoc
echo.

pause
