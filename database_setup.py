import duckdb
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data_quality.duckdb"

con = duckdb.connect(str(DB_PATH))

con.execute("""
    CREATE TABLE IF NOT EXISTS SOURCE_BOOKING (
        BOOKING_ID INTEGER,
        CUSTOMER_ID INTEGER,
        BOOKING_DATE DATE,
        REVENUE DECIMAL(10,2),
        STATUS VARCHAR
    )
""")

con.execute("""
    CREATE TABLE IF NOT EXISTS TARGET_BOOKING (
        BOOKING_ID INTEGER,
        CUSTOMER_ID INTEGER,
        BOOKING_DATE DATE,
        REVENUE DECIMAL(10,2),
        STATUS VARCHAR
    )
""")

print("Database connection successful")
print("Source and target tables created successfully")

print(con.execute("SHOW TABLES").fetchall())

con.close()
