import os
import re
import sqlite3

DB_FILE = "food_delivery.db"
QUERY_FILE = "queries.sql"
OUTPUT_FILE = os.path.join("output", "query_results.txt")
MAX_ROWS = 15


def read_queries():
    with open(QUERY_FILE) as f:
        text = f.read()
    parts = re.split(r"^-- (Q\d+\..*)$", text, flags=re.MULTILINE)
    queries = []
    for i in range(1, len(parts), 2):
        queries.append((parts[i].strip(), parts[i + 1].strip()))
    return queries


def format_table(headers, rows):
    cells = [[("" if v is None else str(v)) for v in row] for row in rows]
    widths = [len(h) for h in headers]
    for row in cells:
        for i, value in enumerate(row):
            widths[i] = max(widths[i], len(value))
    line = "-+-".join("-" * w for w in widths)
    out = [" | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)), line]
    for row in cells:
        out.append(" | ".join(v.ljust(widths[i]) for i, v in enumerate(row)))
    return "\n".join(out)


def main():
    conn = sqlite3.connect(DB_FILE)
    report = []
    queries = read_queries()
    for title, sql in queries:
        cursor = conn.execute(sql)
        headers = [d[0] for d in cursor.description]
        rows = cursor.fetchall()
        shown = rows[:MAX_ROWS]
        block = title + "\n" + format_table(headers, shown)
        if len(rows) > MAX_ROWS:
            block += f"\n... showing {MAX_ROWS} of {len(rows)} rows"
        report.append(block)
    text = ("\n\n").join(report)
    print(text)
    os.makedirs("output", exist_ok=True)
    with open(OUTPUT_FILE, "w") as f:
        f.write(text + "\n")
    print(f"\n{len(queries)} queries executed. Results saved to {OUTPUT_FILE}")
    conn.close()


if __name__ == "__main__":
    main()
