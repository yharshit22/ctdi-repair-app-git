#!/usr/bin/env python3
"""
Script to create the repairs table if it doesn't exist.
This script is safe to run multiple times as it uses CREATE TABLE IF NOT EXISTS.
"""

import os
import sys
import sqlite3
from datetime import datetime

def create_repairs_table():
    """Create the repairs table if it doesn't exist"""
    
    # Get the database path
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'repairs.db')
    
    print(f"Connecting to database: {db_path}")
    
    try:
        # Connect to SQLite database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create repairs table if it doesn't exist
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS repairs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer TEXT,
                device TEXT,
                issue TEXT,
                status TEXT,
                date_received TEXT
            )
        ''')
        
        # Check if table was created or already existed
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='repairs'")
        result = cursor.fetchone()
        
        if result:
            print("✓ Repairs table exists or was created successfully")
        else:
            print("✗ Failed to create repairs table")
            return False
        
        # Get table info
        cursor.execute("PRAGMA table_info(repairs)")
        columns = cursor.fetchall()
        
        print("\nTable structure:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # Check if table has any data
        cursor.execute("SELECT COUNT(*) FROM repairs")
        count = cursor.fetchone()[0]
        
        print(f"\nCurrent record count: {count}")
        
        if count > 0:
            print("\nFirst few records:")
            cursor.execute("SELECT id, customer, device, status, date_received FROM repairs LIMIT 5")
            rows = cursor.fetchall()
            for row in rows:
                print(f"  - #{row[0]}: {row[1]} - {row[2]} ({row[3]}) - {row[4]}")
        
        # Commit changes and close connection
        conn.commit()
        conn.close()
        
        print("\n✓ Database initialization completed successfully")
        return True
        
    except sqlite3.Error as e:
        print(f"✗ Database error: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False

def main():
    """Main function"""
    print("CTDI Repair - Database Setup")
    print("=" * 40)
    
    success = create_repairs_table()
    
    if success:
        print("\n🎉 Database is ready for use!")
        print("\nNext steps:")
        print("1. Run: python app.py")
        print("2. Open browser to: http://localhost:5000")
        print("3. Login with: admin / ctdi123")
    else:
        print("\n❌ Database setup failed")
        sys.exit(1)

if __name__ == '__main__':
    main()