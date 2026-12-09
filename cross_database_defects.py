from database_connections import get_duckdb_connection
from config_loader import load_config

config = load_config()

target_table = config["target"]["table"]
primary_key = config["reconciliation"]["primary_key"]

def inject_missing_booking():
    con = get_duckdb_connection()
    try:
        query = f"DELETE FROM {target_table} WHERE {primary_key} = ?"
        con.execute(query, [100001])
        print("Deletion executed for booking ID 100001")
    finally:
        con.close()


def inject_additional_booking():
    con = get_duckdb_connection()
    try:
        query = f"INSERT INTO {target_table} VALUES(?,?,?,?,?)"
        con.execute(query, [999999,888888,'2026-01-01',500.00,'CONFIRMED'])
        print("Additional booking ID 999999 inserted")
    finally:
        con.close()

def inject_incorrect_revenue():
    con = get_duckdb_connection()
    try:
            query = f"UPDATE {target_table} SET REVENUE = ? WHERE {primary_key} = ?"
            con.execute(query, [111.00, 100001])
            print("Updated Revenue For  booking ID 100001")
    finally:
            con.close()

def inject_offsetting_revenue():
    con = get_duckdb_connection()
    try:
            query = f"UPDATE {target_table} SET REVENUE = ? WHERE {primary_key} = ?"
            con.executemany(query, [[21.00, 100001],[2.00, 100002]])
            print("Offsetting revenue defects introduced")
    finally:
            con.close()

def inject_duplicate_booking():
    con = get_duckdb_connection()
    try:
        query = f"INSERT INTO {target_table} SELECT * FROM {target_table} WHERE {primary_key} = ?"
        con.execute(query, [100001])
        print("Duplicate booking ID 100001 inserted")
    finally:
        con.close()

def inject_null_booking():
    con = get_duckdb_connection()
    try:
        query = f"INSERT INTO {target_table} VALUES(?,?,?,?,?)"
        con.execute(query, [None,888888,'2026-01-01',500.00,'CONFIRMED'])
        print("Null booking ID inserted")
    finally:
        con.close()

if __name__ == "__main__":
    print("Select a defect injection function explicitly.")
    print("No data has been modified.")