
import duckdb
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data_quality.duckdb"

con = duckdb.connect(str(DB_PATH))

con.execute("DELETE FROM SOURCE_BOOKING")

con.execute("""
    INSERT INTO SOURCE_BOOKING VALUES
    (101, 1001, '2026-11-01', 100.00, 'CONFIRMED'),
    (102, 1002, '2026-11-02', 200.00, 'CONFIRMED'),
    (103, 1003, '2026-11-03', 300.00, 'CONFIRMED'),
    (104, 1004, '2026-11-04', 400.00, 'CONFIRMED'),
    (105, 1005, '2026-11-05', 0.00, 'CANCELLED')
""")

print("Source booking data loaded successfully")

print(con.execute("""
    SELECT COUNT(*) AS RECORD_COUNT,
           SUM(REVENUE) AS TOTAL_REVENUE
    FROM SOURCE_BOOKING
""").fetchall())


con.execute("DELETE FROM TARGET_BOOKING")

con.execute("""
    INSERT INTO TARGET_BOOKING VALUES
    (101, 1001, '2026-11-01', 100.00, 'CONFIRMED'),
    (102, 1002, '2026-11-02', 250.00, 'CONFIRMED'),
    (103, 1003, '2026-11-03', 250.00, 'CONFIRMED'),
    (104, 1004, '2026-11-04', 400.00, 'CONFIRMED'),
    (105, 1005, '2026-11-05', 0.00, 'CANCELLED')
""")

print("Target booking data loaded successfully")

print(con.execute("""
    SELECT COUNT(*) AS RECORD_COUNT,
           SUM(REVENUE) AS TOTAL_REVENUE
    FROM TARGET_BOOKING
""").fetchall())

con.close()
