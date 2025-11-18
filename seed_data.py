#!/usr/bin/env python3
"""
Script to seed the database with test data for CTDI Repair application.
This script will add sample repair jobs with various statuses and date formats.
"""

import os
import sys
import sqlite3
from datetime import datetime

def seed_database():
    """Seed the database with test data"""
    
    # Get the database path
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'repairs.db')
    
    print("CTDI Repair - Database Seeding Tool")
    print("=" * 40)
    print(f"Database: {db_path}")
    print()
    
    # Check if database exists
    if not os.path.exists(db_path):
        print("✗ Database not found. Please run create_repairs_table.py first.")
        return False
    
    try:
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if repairs table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='repairs'")
        result = cursor.fetchone()
        
        if not result:
            print("✗ Repairs table not found. Please run create_repairs_table.py first.")
            return False
        
        # Sample repair data with various date formats
        sample_repairs = [
            {
                "customer": "Aman Kumar",
                "device": "iPhone 12",
                "issue": "Screen cracked, touch not working properly",
                "status": "Received",
                "date_received": "2025-11-10"
            },
            {
                "customer": "Rohit Sharma",
                "device": "Lenovo ThinkPad",
                "issue": "Battery not charging, power adapter issue",
                "status": "Diagnosing",
                "date_received": "10-11-2025"
            },
            {
                "customer": "Sita Verma",
                "device": "HP Printer",
                "issue": "Paper jam frequently, roller needs replacement",
                "status": "Repairing",
                "date_received": "11/11/2025"
            },
            {
                "customer": "Vikram Patel",
                "device": "Samsung A51",
                "issue": "Camera blurry, autofocus not working",
                "status": "Completed",
                "date_received": "2025/11/08"
            },
            {
                "customer": "Nisha Singh",
                "device": "Dell Inspiron",
                "issue": "Overheating, fan making noise, thermal paste needed",
                "status": "Delivered",
                "date_received": "Nov 07, 2025"
            },
            {
                "customer": "Rajesh Gupta",
                "device": "iPad Pro",
                "issue": "Charging port loose, intermittent charging",
                "status": "Received",
                "date_received": "06-Nov-2025"
            },
            {
                "customer": "Priya Malhotra",
                "device": "MacBook Air",
                "issue": "Keyboard keys stuck, some keys not responding",
                "status": "Diagnosing",
                "date_received": "2025-11-05"
            },
            {
                "customer": "Sunil Mehta",
                "device": "OnePlus 9",
                "issue": "Water damage, phone not turning on",
                "status": "Repairing",
                "date_received": "04/11/2025"
            },
            {
                "customer": "Anita Sharma",
                "device": "Canon Printer",
                "issue": "Ink cartridge error, print quality poor",
                "status": "Completed",
                "date_received": "November 3, 2025"
            },
            {
                "customer": "Deepak Joshi",
                "device": "Asus Laptop",
                "issue": "WiFi connectivity issues, driver problems",
                "status": "Delivered",
                "date_received": "02-11-2025"
            },
            {
                "customer": "Kavita Reddy",
                "device": "iPhone 13",
                "issue": "Face ID not working, front camera issue",
                "status": "Received",
                "date_received": "2025-11-01"
            },
            {
                "customer": "Manoj Kumar",
                "device": "Sony Headphones",
                "issue": "Left earbud not working, audio imbalance",
                "status": "Diagnosing",
                "date_received": "31-10-2025"
            }
        ]
        
        # Check current record count
        cursor.execute("SELECT COUNT(*) FROM repairs")
        current_count = cursor.fetchone()[0]
        
        print(f"Current record count: {current_count}")
        
        if current_count > 0:
            print("Database already contains data.")
            response = input("Do you want to add more sample data? (y/n): ").lower()
            if response != 'y':
                print("Aborted. No data added.")
                return True
        
        # Insert sample data
        print(f"\nAdding {len(sample_repairs)} sample repair records...")
        
        added_count = 0
        for repair in sample_repairs:
            try:
                cursor.execute('''
                    INSERT INTO repairs (customer, device, issue, status, date_received)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    repair['customer'],
                    repair['device'],
                    repair['issue'],
                    repair['status'],
                    repair['date_received']
                ))
                added_count += 1
                print(f"✓ Added: {repair['customer']} - {repair['device']} ({repair['status']})")
            except sqlite3.Error as e:
                print(f"✗ Failed to add {repair['customer']}: {e}")
        
        # Commit changes
        conn.commit()
        
        # Get final count
        cursor.execute("SELECT COUNT(*) FROM repairs")
        final_count = cursor.fetchone()[0]
        
        print(f"\n✓ Successfully added {added_count} records")
        print(f"Total records in database: {final_count}")
        
        # Show summary by status
        print("\nSummary by status:")
        cursor.execute("SELECT status, COUNT(*) FROM repairs GROUP BY status ORDER BY status")
        status_summary = cursor.fetchall()
        
        for status, count in status_summary:
            print(f"  - {status}: {count} records")
        
        # Show date format summary
        print("\nDate format summary:")
        cursor.execute("SELECT date_received FROM repairs WHERE date_received IS NOT NULL")
        dates = cursor.fetchall()
        
        iso_format = 0
        other_formats = 0
        
        for (date_str,) in dates:
            if date_str and re.match(r'^\d{4}-\d{2}-\d{2}$', date_str):
                iso_format += 1
            else:
                other_formats += 1
        
        print(f"  - Already in ISO format: {iso_format}")
        print(f"  - Need normalization: {other_formats}")
        
        conn.close()
        
        return True
        
    except sqlite3.Error as e:
        print(f"✗ Database error: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False

def main():
    """Main function"""
    success = seed_database()
    
    if success:
        print("\n🎉 Database seeding completed successfully!")
        print("\nNext steps:")
        print("1. Run: python fix_dates.py (to normalize date formats)")
        print("2. Run: python app.py")
        print("3. Open browser to: http://localhost:5000")
        print("4. Login with: admin / ctdi123")
        print("\n📊 You should see the sample repair data in the application!")
    else:
        print("\n❌ Database seeding failed")
        sys.exit(1)

if __name__ == '__main__':
    main()