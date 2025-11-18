#!/usr/bin/env python3
"""
Script to normalize dates in the repairs database to ISO format (YYYY-MM-DD).
Scans the repairs table, attempts to parse various date formats, and updates them to ISO format.
Unparseable dates are set to NULL and reported.
Creates a backup of the database before making changes.
"""

import os
import sys
import sqlite3
import shutil
from datetime import datetime
import re

def parse_date(date_string):
    """
    Parse various date formats and return ISO format or None
    """
    if not date_string or not date_string.strip():
        return None
    
    date_string = date_string.strip()
    
    # Try to match ISO format first
    iso_pattern = r'^\d{4}-\d{2}-\d{2}$'
    if re.match(iso_pattern, date_string):
        # Already in ISO format, validate it
        try:
            datetime.strptime(date_string, '%Y-%m-%d')
            return date_string
        except ValueError:
            pass
    
    # List of date formats to try
    formats = [
        '%Y-%m-%d',
        '%d-%m-%Y',
        '%d/%m/%Y',
        '%m/%d/%Y',
        '%Y/%m/%d',
        '%d %b %Y',
        '%d %B %Y',
        '%b %d, %Y',
        '%B %d, %Y',
        '%d-%b-%Y',
        '%d-%B-%Y',
        '%Y%m%d',
        '%d.%m.%Y',
        '%Y.%m.%d'
    ]
    
    for fmt in formats:
        try:
            parsed_date = datetime.strptime(date_string, fmt)
            return parsed_date.strftime('%Y-%m-%d')
        except ValueError:
            continue
    
    # Try to extract date from various patterns
    patterns = [
        (r'(\d{4})-(\d{1,2})-(\d{1,2})', '%Y-%m-%d'),
        (r'(\d{1,2})-(\d{1,2})-(\d{4})', '%d-%m-%Y'),
        (r'(\d{1,2})/(\d{1,2})/(\d{4})', '%d/%m/%Y'),
        (r'(\d{1,2})/(\d{1,2})/(\d{4})', '%m/%d/%Y'),
        (r'(\d{1,2})\s+(\w+)\s+(\d{4})', None),  # DD Mon YYYY
    ]
    
    for pattern, fmt in patterns:
        match = re.match(pattern, date_string)
        if match:
            try:
                if fmt:
                    parsed_date = datetime.strptime(date_string, fmt)
                else:
                    # Handle month names
                    day, month_name, year = match.groups()
                    month_name = month_name.lower()
                    
                    month_map = {
                        'jan': 1, 'january': 1,
                        'feb': 2, 'february': 2,
                        'mar': 3, 'march': 3,
                        'apr': 4, 'april': 4,
                        'may': 5,
                        'jun': 6, 'june': 6,
                        'jul': 7, 'july': 7,
                        'aug': 8, 'august': 8,
                        'sep': 9, 'september': 9,
                        'oct': 10, 'october': 10,
                        'nov': 11, 'november': 11,
                        'dec': 12, 'december': 12
                    }
                    
                    month = month_map.get(month_name)
                    if month:
                        parsed_date = datetime(int(year), month, int(day))
                    else:
                        continue
                
                return parsed_date.strftime('%Y-%m-%d')
            except (ValueError, TypeError):
                continue
    
    return None

def create_backup(db_path):
    """Create a timestamped backup of the database"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = f"{db_path}.bak.{timestamp}"
    
    try:
        shutil.copy2(db_path, backup_path)
        print(f"✓ Backup created: {backup_path}")
        return backup_path
    except Exception as e:
        print(f"✗ Failed to create backup: {e}")
        return None

def fix_dates():
    """Main function to fix dates in the database"""
    
    # Get the database path
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'repairs.db')
    
    if not os.path.exists(db_path):
        print(f"✗ Database not found: {db_path}")
        return False
    
    print("CTDI Repair - Date Normalization Tool")
    print("=" * 50)
    print(f"Database: {db_path}")
    print()
    
    # Create backup
    backup_path = create_backup(db_path)
    if not backup_path:
        print("\n⚠️  Continue without backup? (y/n): ", end='')
        if input().lower() != 'y':
            print("Aborted.")
            return False
    
    try:
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all repairs with dates
        cursor.execute("SELECT id, customer, device, date_received FROM repairs WHERE date_received IS NOT NULL AND date_received != ''")
        repairs = cursor.fetchall()
        
        print(f"\nFound {len(repairs)} repairs with date_received values")
        print()
        
        fixed_count = 0
        null_count = 0
        already_iso_count = 0
        
        updates = []
        
        for repair in repairs:
            repair_id, customer, device, current_date = repair
            
            print(f"Processing repair #{repair_id}: {customer} - {device}")
            print(f"  Current date: '{current_date}'")
            
            # Check if already in ISO format
            if re.match(r'^\d{4}-\d{2}-\d{2}$', current_date):
                try:
                    datetime.strptime(current_date, '%Y-%m-%d')
                    print(f"  ✓ Already in ISO format")
                    already_iso_count += 1
                    continue
                except ValueError:
                    pass
            
            # Try to parse the date
            normalized_date = parse_date(current_date)
            
            if normalized_date:
                if normalized_date != current_date:
                    print(f"  ✓ Normalized to: {normalized_date}")
                    updates.append((normalized_date, repair_id))
                    fixed_count += 1
                else:
                    print(f"  ✓ Already normalized")
                    already_iso_count += 1
            else:
                print(f"  ⚠ Could not parse date, setting to NULL")
                updates.append((None, repair_id))
                null_count += 1
            
            print()
        
        # Apply updates
        if updates:
            print(f"Applying {len(updates)} updates...")
            
            for new_date, repair_id in updates:
                cursor.execute("UPDATE repairs SET date_received = ? WHERE id = ?", (new_date, repair_id))
            
            conn.commit()
            print("✓ All updates applied successfully")
        else:
            print("No updates needed.")
        
        # Summary
        print("\n" + "=" * 50)
        print("SUMMARY:")
        print(f"  Total repairs processed: {len(repairs)}")
        print(f"  Dates already in ISO format: {already_iso_count}")
        print(f"  Dates successfully normalized: {fixed_count}")
        print(f"  Dates set to NULL (unparseable): {null_count}")
        print(f"  Total changes made: {fixed_count + null_count}")
        
        if backup_path:
            print(f"\nBackup saved to: {backup_path}")
            print("You can restore with: cp {} {}".format(backup_path, db_path))
        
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
    success = fix_dates()
    
    if success:
        print("\n🎉 Date normalization completed successfully!")
        print("\nNext steps:")
        print("1. Review the summary above")
        print("2. Check your application to ensure dates are displayed correctly")
        print("3. If any issues, restore from backup and run again")
    else:
        print("\n❌ Date normalization failed")
        sys.exit(1)

if __name__ == '__main__':
    main()