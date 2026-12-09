from database_connections import (
    get_sql_server_connection,
    get_duckdb_connection
)

from config_loader import load_config

config = load_config()

source_table = config["source"]["table"]
target_table = config["target"]["table"]
batch_size = config["reconciliation"]["batch_size"]


def transfer_data():

    source_con = get_sql_server_connection()

    try:
        target_con = get_duckdb_connection()

        try:
            cursor = source_con.cursor()

            cursor.execute(f"""
                SELECT BOOKING_ID,
                       CUSTOMER_ID,
                       BOOKING_DATE,
                       REVENUE,
                       STATUS
                FROM {source_table}
            """)

            total_loaded = 0

            target_con.execute("BEGIN TRANSACTION")

            try:
                target_con.execute(
                    f"DELETE FROM {target_table}"
                )

                while True:
                    rows = cursor.fetchmany(batch_size)

                    if not rows:
                        break

                    target_con.executemany(
                        f"INSERT INTO {target_table} VALUES (?, ?, ?, ?, ?)",
                        [tuple(row) for row in rows]
                    )

                    total_loaded += len(rows)

                    print(f"Records loaded: {total_loaded}")

                target_con.execute("COMMIT")

            except Exception:
                target_con.execute("ROLLBACK")
                raise

            return total_loaded

        finally:
            target_con.close()

    finally:
        source_con.close()


if __name__ == "__main__":
    loaded = transfer_data()
    print(f"Total records successfully loaded: {loaded}")