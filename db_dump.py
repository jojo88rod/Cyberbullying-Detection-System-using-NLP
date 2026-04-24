import sqlite3
import pandas as pd
import os

db_path = 'c:/Users/joelv/CYBERBULLING/instance/cyberguard.db'

def dump_db():
    if not os.path.exists(db_path):
        print(f"Error: Database not found at {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    print("# CyberGuard Database Dump\n")
    
    for (table_name,) in tables:
        if table_name == 'sqlite_sequence': continue
        print(f"## Table: {table_name}")
        try:
            df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
            if df.empty:
                print("*Table is empty.*\n")
            else:
                print(df.to_markdown(index=False))
                print("\n")
        except Exception as e:
            print(f"Error reading table {table_name}: {e}\n")
    
    conn.close()

if __name__ == "__main__":
    dump_db()
