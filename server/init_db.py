#!/usr/bin/env python3

import os
import sys

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database.database import create_tables, get_db
from app.database.models import InventoryItem

def init_database():
    try:
        print("Creating database tables...")
        create_tables()
        print("✓ Tables created successfully!")
        
        print("Testing database connection...")
        db = next(get_db())
        print("✓ Database connection successful!")
        
        # Check if we already have data
        existing_items = db.query(InventoryItem).count()
        if existing_items == 0:
            print("Adding sample inventory items...")
            
            # Add some sample items
            sample_items = [
                InventoryItem(
                    name="Laptop",
                    description="High-performance laptop for work and gaming",
                    price=74999.99,
                    quantity=5,
                    category="Electronics",
                    sku="LAP001"
                ),
                InventoryItem(
                    name="Coffee Mug",
                    description="Ceramic coffee mug with company logo",
                    price=999.99,
                    quantity=50,
                    category="Kitchen",
                    sku="MUG001"
                ),
                InventoryItem(
                    name="Wireless Mouse",
                    description="Ergonomic wireless mouse with precision tracking",
                    price=2249.99,
                    quantity=25,
                    category="Electronics",
                    sku="MOU001"
                ),
                InventoryItem(
                    name="Desk Chair",
                    description="Comfortable office chair with adjustable height",
                    price=14999.99,
                    quantity=10,
                    category="Furniture",
                    sku="CHA001"
                )
            ]
            
            for item in sample_items:
                db.add(item)
            
            db.commit()
            print(f"✓ Added {len(sample_items)} sample items!")
        else:
            print(f"✓ Database already contains {existing_items} items")
        
        # Verify the data
        items = db.query(InventoryItem).all()
        print(f"✓ Total items in database: {len(items)}")
        
        db.close()
        print("✓ Database initialization completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = init_database()
    if success:
        print("\n🎉 Database is ready! You can now start the server.")
    else:
        print("\n💥 Database initialization failed!")
        sys.exit(1)
