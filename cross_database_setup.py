from database_connections import get_duckdb_connection
from config_loader import load_config

config = load_config()

table_name = config["target"]["table"]

con = get_duckdb_connection()

try:
    con.execute(f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            BOOKING_ID INTEGER,
            CUSTOMER_ID INTEGER,
            BOOKING_DATE DATE,
            REVENUE DECIMAL(10,2),
            STATUS VARCHAR
        )
    """)

    print(f"Target table {table_name} is ready")

finally:
    con.close()