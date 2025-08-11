#!/usr/bin/env python3

from app.database.database import create_tables, get_db
from app.database.models import InventoryItem

def test_database():
    try:
        print("Creating tables...")
        create_tables()
        print("Tables created successfully!")
        
        print("Testing database connection...")
        db = next(get_db())
        print("Database connection successful!")
        
        print("Testing query...")
        items = db.query(InventoryItem).all()
        print(f"Found {len(items)} items in database")
        
        db.close()
        print("Database test completed successfully!")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_database()
