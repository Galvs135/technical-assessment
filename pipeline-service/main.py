from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session
import time

from database import get_db, init_db
from models.customer import Customer
from services.ingestion import ingest_customers_from_mock

app = FastAPI(title="Customer Pipeline API", version="1.0.0")

@app.on_event("startup")
def startup_event():
    """Initialize database with retry logic"""
    max_retries = 30
    for i in range(max_retries):
        try:
            init_db()
            print("DB ready")
            break
        except Exception as e:
            if i < max_retries - 1:
                time.sleep(2)
            else:
                raise

@app.get("/")
def root():
    return {"message": "Customer Pipeline API"}

@app.post("/api/ingest")
def ingest_data(db: Session = Depends(get_db)):
    """Fetch data from Flask and insert into PostgreSQL"""
    result = ingest_customers_from_mock(db)
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result.get("message"))
    return result

@app.get("/api/customers")
def get_customers(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Query customers from database with pagination"""
    offset = (page - 1) * limit
    total = db.query(Customer).count()
    customers = db.query(Customer).offset(offset).limit(limit).all()
    
    return {
        "data": [c.to_dict() for c in customers],
        "total": total,
        "page": page,
        "limit": limit
    }

@app.get("/api/customers/{customer_id}")
def get_customer_by_id(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer {customer_id} not found")
    return customer.to_dict()

@app.get("/health")
def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
