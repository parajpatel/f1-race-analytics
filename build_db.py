"""Load the CSVs in data/ into a SQLite database (f1.db)."""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TABLES = ["drivers", "constructors", "circuits", "races", "results", "qualifying"]


def build(path=ROOT / "f1.db"):
    Path(path).unlink(missing_ok=True)
    con = sqlite3.connect(path)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript((ROOT / "sql" / "schema.sql").read_text())
    for table in TABLES:
        with open(ROOT / "data" / f"{table}.csv", newline="", encoding="utf-8") as f:
            header, *rows = csv.reader(f)
        rows = [[v if v != "" else None for v in row] for row in rows]
        marks = ",".join("?" * len(header))
        con.executemany(f"INSERT INTO {table} ({','.join(header)}) VALUES ({marks})", rows)
        print(f"{table}: {len(rows)} rows")
    con.commit()
    con.close()


if __name__ == "__main__":
    build()
