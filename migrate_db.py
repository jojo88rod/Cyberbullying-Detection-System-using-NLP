import sqlite3
import os

db_path = 'instance/cyberguard.db' if os.path.exists('instance/cyberguard.db') else 'cyberguard.db'

print(f"Migrating database at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Add youtube_handle
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN youtube_handle VARCHAR(100)")
        print("Added youtube_handle column.")
    except sqlite3.OperationalError as e:
        print(f"youtube_handle check: {e}")

    # Add instagram_handle
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN instagram_handle VARCHAR(100)")
        print("Added instagram_handle column.")
    except sqlite3.OperationalError as e:
        print(f"instagram_handle check: {e}")

    # Add is_connected
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN is_connected BOOLEAN DEFAULT 0")
        print("Added is_connected column.")
    except sqlite3.OperationalError as e:
        print(f"is_connected check: {e}")

    conn.commit()
    conn.close()
    print("Migration successful.")
except Exception as e:
    print(f"Migration failed: {e}")
