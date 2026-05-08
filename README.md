# Customer Data Pipeline

Docker-based data pipeline: Flask mock server → FastAPI ingestion → PostgreSQL

## Project Structure

```
.
├── docker-compose.yml
├── README.md
├── test_api.sh / test_api.bat
├── mock-server/
│   ├── app.py
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── database.py
    ├── models/
    │   ├── __init__.py
    │   └── customer.py
    ├── services/
    │   ├── __init__.py
    │   └── ingestion.py
    ├── Dockerfile
    └── requirements.txt
```

## Setup

```bash
docker-compose up -d --build
```

Wait ~30 seconds for services to start.

## Testing

### Flask Mock Server (Port 5000)

```bash
curl http://localhost:5000/api/health

curl "http://localhost:5000/api/customers?page=1&limit=5"

curl http://localhost:5000/api/customers/C001
```

### FastAPI Pipeline (Port 8000)

```bash
curl -X POST http://localhost:8000/api/ingest

curl "http://localhost:8000/api/customers?page=1&limit=5"

curl http://localhost:8000/api/customers/C001
```

## API Docs

- Swagger: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Endpoints

### Flask (Port 5000)
- `GET /api/health`
- `GET /api/customers?page=1&limit=10`
- `GET /api/customers/{id}`

### FastAPI (Port 8000)
- `POST /api/ingest`
- `GET /api/customers?page=1&limit=10`
- `GET /api/customers/{id}`
- `GET /health`

## Database

PostgreSQL on port 5432:
- User: postgres
- Password: password
- Database: customer_db

```bash
docker-compose exec postgres psql -U postgres -d customer_db
```

### Schema

Table: `customers`
- customer_id (VARCHAR 50, PK)
- first_name (VARCHAR 100, NOT NULL)
- last_name (VARCHAR 100, NOT NULL)
- email (VARCHAR 255, NOT NULL)
- phone (VARCHAR 20)
- address (TEXT)
- date_of_birth (DATE)
- account_balance (DECIMAL 15,2)
- created_at (TIMESTAMP)

## Troubleshooting

Check logs:
```bash
docker-compose logs mock-server
docker-compose logs pipeline-service
```

Reset:
```bash
docker-compose down -v
docker-compose up -d --build
```
