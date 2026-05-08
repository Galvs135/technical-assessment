import os
import requests
from datetime import datetime
from decimal import Decimal
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from models.customer import Customer

MOCK_SERVER_URL = os.getenv('MOCK_SERVER_URL', 'http://localhost:5000')

def fetch_all_customers():
    """Fetch all customers from Flask mock server with auto-pagination"""
    customers = []
    page = 1
    
    while True:
        response = requests.get(
            f"{MOCK_SERVER_URL}/api/customers",
            params={'page': page, 'limit': 10},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        
        page_data = data.get('data', [])
        if not page_data:
            break
            
        customers.extend(page_data)
        if len(customers) >= data.get('total', 0):
            break
        page += 1
    
    return customers

def parse_customer(data):
    """Convert string dates to proper types for database insertion"""
    parsed = data.copy()
    
    if 'date_of_birth' in parsed and parsed['date_of_birth']:
        if isinstance(parsed['date_of_birth'], str):
            parsed['date_of_birth'] = datetime.fromisoformat(parsed['date_of_birth']).date()
    
    if 'created_at' in parsed and parsed['created_at']:
        if isinstance(parsed['created_at'], str):
            parsed['created_at'] = datetime.fromisoformat(parsed['created_at'].replace('Z', '+00:00'))
    
    if 'account_balance' in parsed and parsed['account_balance'] is not None:
        parsed['account_balance'] = Decimal(str(parsed['account_balance']))
    
    return parsed

def upsert_customers(db: Session, customers: list):
    """Insert or update customers using PostgreSQL UPSERT"""
    count = 0
    for customer in customers:
        parsed = parse_customer(customer)
        # Use PostgreSQL INSERT ... ON CONFLICT DO UPDATE
        stmt = insert(Customer).values(**parsed)
        stmt = stmt.on_conflict_do_update(
            index_elements=['customer_id'],
            set_={
                'first_name': stmt.excluded.first_name,
                'last_name': stmt.excluded.last_name,
                'email': stmt.excluded.email,
                'phone': stmt.excluded.phone,
                'address': stmt.excluded.address,
                'date_of_birth': stmt.excluded.date_of_birth,
                'account_balance': stmt.excluded.account_balance,
                'created_at': stmt.excluded.created_at
            }
        )
        db.execute(stmt)
        count += 1
    
    db.commit()
    return count

def ingest_customers_from_mock(db: Session):
    """Main ingestion function: fetch from mock and upsert to DB"""
    try:
        customers = fetch_all_customers()
        if not customers:
            return {"status": "success", "records_processed": 0}
        
        count = upsert_customers(db, customers)
        return {"status": "success", "records_processed": count}
    except Exception as e:
        db.rollback()
        return {"status": "error", "message": str(e), "records_processed": 0}
