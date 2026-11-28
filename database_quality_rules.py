
import duckdb
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data_quality.duckdb"


def get_connection():
    return duckdb.connect(str(DB_PATH))


def get_record_count(con, table_name):
    query = f"SELECT COUNT(*) FROM {table_name}"
    return con.execute(query).fetchone()[0]


def get_total_revenue(con, table_name):
    query = f"SELECT SUM(REVENUE) FROM {table_name}"
    return con.execute(query).fetchone()[0]


def find_revenue_mismatches(con, source_table, target_table):
    query = f"""
        SELECT
            s.BOOKING_ID,
            s.REVENUE AS SOURCE_REVENUE,
            t.REVENUE AS TARGET_REVENUE,
            t.REVENUE - s.REVENUE AS DIFFERENCE
        FROM {source_table} s
        INNER JOIN {target_table} t
            ON s.BOOKING_ID = t.BOOKING_ID
        WHERE s.REVENUE IS DISTINCT FROM t.REVENUE
        ORDER BY s.BOOKING_ID
    """
    return con.execute(query).fetchall()


def find_missing_bookings(con, source_table, target_table):
    query = f"""
        SELECT s.BOOKING_ID
        FROM {source_table} s
        LEFT JOIN {target_table} t
            ON s.BOOKING_ID = t.BOOKING_ID
        WHERE t.BOOKING_ID IS NULL
        ORDER BY s.BOOKING_ID
    """
    return con.execute(query).fetchall()
