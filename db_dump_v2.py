import sqlite3
import os

db_path = 'c:/Users/joelv/CYBERBULLING/instance/cyberguard.db'

def dump_db():
    if not os.path.exists(db_path):
        print(f"Error: Database not found at {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [t[0] for t in cursor.fetchall() if t[0] != 'sqlite_sequence']

    print("# CyberGuard Database Summary\n")
    
    for table_name in tables:
        print(f"### Table: {table_name}")
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = [c[1] for c in cursor.fetchall()]
        
        cursor.execute(f"SELECT * FROM {table_name} LIMIT 10")
        rows = cursor.fetchall()
        
        if not rows:
            print("*Table is empty.*\n")
            continue
            
        # Header
        print("| " + " | ".join(columns) + " |")
        print("| " + " | ".join(["---"] * len(columns)) + " |")
        
        # Rows
        for row in rows:
            # Clean row values for markdown (handling None and newlines)
            clean_row = [str(v).replace('\n', ' ') if v is not None else "NULL" for v in row]
            print("| " + " | ".join(clean_row) + " |")
        print("\n")
    
    conn.close()

if __name__ == "__main__":
    dump_db()
