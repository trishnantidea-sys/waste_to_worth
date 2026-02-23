import os
import mysql.connector
from lib.config import DB_CONFIG

MIGRATIONS_DIR = os.path.join(os.path.dirname(__file__), "migrations")

def get_migration_files():
    files = []
    for name in os.listdir(MIGRATIONS_DIR):
        if name.endswith(".sql"):
            files.append(name)
    files.sort()
    return files

def ensure_migrations_table(cursor):
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS migrations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL UNIQUE,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

def get_applied_migrations(cursor):
    cursor.execute("SELECT name FROM migrations")
    rows = cursor.fetchall()
    return {row[0] for row in rows}

def apply_migration(cursor, path, name):
    with open(path, "r") as file:
        sql = file.read()
    statements = [statement.strip() for statement in sql.split(";") if statement.strip()]
    for statement in statements:
        cursor.execute(statement)
    cursor.execute("INSERT INTO migrations (name) VALUES (%s)", (name,))

def main():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    ensure_migrations_table(cursor)
    applied = get_applied_migrations(cursor)
    files = get_migration_files()
    for filename in files:
        if filename in applied:
            continue
        full_path = os.path.join(MIGRATIONS_DIR, filename)
        apply_migration(cursor, full_path, filename)
        conn.commit()
        print(f"Migrasi {filename} berhasil dijalankan")
    cursor.close()
    conn.close()

if __name__ == "__main__":
    main()
