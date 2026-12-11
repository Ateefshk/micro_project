import os
import sqlite3

DB_FILE = "food_delivery.db"
SQL_FILES = ["schema.sql", "sample_data.sql"]


def main():
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
    conn = sqlite3.connect(DB_FILE)
    for name in SQL_FILES:
        with open(name) as f:
            conn.executescript(f.read())
        print("Loaded", name)
    conn.execute("PRAGMA foreign_keys = ON")
    problems = conn.execute("PRAGMA foreign_key_check").fetchall()
    print("Foreign key problems:", len(problems))
    for (table,) in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"):
        count = conn.execute("SELECT COUNT(*) FROM " + table).fetchone()[0]
        print(f"{table:<22} {count:>6} rows")
    conn.commit()
    conn.close()
    print("\nDatabase created:", DB_FILE)


if __name__ == "__main__":
    main()
