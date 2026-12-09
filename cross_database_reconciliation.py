import sys
from database_connections import (
    get_sql_server_connection,
    get_duckdb_connection
)

from config_loader import load_config

config = load_config()

source_table = config["source"]["table"]
target_table = config["target"]["table"]
revenue_column = config["reconciliation"]["revenue_column"]
primary_key = config["reconciliation"]["primary_key"]



def get_source_count():
  con = get_sql_server_connection()
  try:
   cursor = con.cursor()
   query = f"SELECT COUNT(*) FROM {source_table}"
   cursor.execute(query)
   result = cursor.fetchone()[0]
   return (result)
  finally:
   con.close()

def get_target_count():
    con = get_duckdb_connection()
    try:
       query = f"SELECT COUNT(*) FROM {target_table}"
       result=con.execute(query).fetchone()[0]
       return(result)
    finally:
      con.close()

def compare_record_counts():
  source_record_count=get_source_count()
  target_record_count=get_target_count()

  print(f"Source count: {source_record_count}")
  print(f"Target count: {target_record_count}")
  if (source_record_count==target_record_count):
   print("Record count reconciliation: PASS")
   return True
  else:
    print("Record count reconciliation: FAIL")
    return False


def get_source_revenue():
  con = get_sql_server_connection()
  try:
   cursor = con.cursor()
   query = f"SELECT SUM({revenue_column}) FROM {source_table}"
   cursor.execute(query)
   result = cursor.fetchone()[0]
   return (result)
  finally:
   con.close()

def get_target_revenue():
    con = get_duckdb_connection()
    try:
       query = f"SELECT SUM({revenue_column}) FROM {target_table}"
       result=con.execute(query).fetchone()[0]
       return(result)
    finally:
      con.close()

def compare_revenue_amount():
  source_reveue_count=get_source_revenue()
  target_reveue_count=get_target_revenue()

  print(f"Source revenue: {source_reveue_count}")
  print(f"Target revenue: {target_reveue_count}")
  if (source_reveue_count==target_reveue_count):
   print("Total revenue reconciliation: PASS")
   return True
  else:
    print("Total revenue reconciliation: FAIL")
    return False

def get_source_booking_ids():
   con = get_sql_server_connection()
   try:
     cursor = con.cursor()
     query = f"SELECT {primary_key} FROM {source_table}"
     cursor.execute(query)
     result = cursor.fetchall()
     booking_ids = {row[0] for row in result}
     return booking_ids
   finally:
     con.close()

def get_target_booking_ids():
    con = get_duckdb_connection()
    try:
       query = f"SELECT {primary_key} FROM {target_table}"
       result=con.execute(query).fetchall()
       booking_ids = {row[0] for row in result}
       return booking_ids
    finally:
      con.close()

def compare_booking_ids():
    source_ids = get_source_booking_ids()
    target_ids = get_target_booking_ids()

    missing = source_ids - target_ids
    additional = target_ids - source_ids

    print(f"Source unique booking IDs: {len(source_ids)}")
    print(f"Target unique booking IDs: {len(target_ids)}")
    print(f"Missing bookings in target: {len(missing)}")
    print(f"Additional bookings in target: {len(additional)}")

    if len(missing) == 0 and len(additional) == 0:
        print("Booking ID reconciliation: PASS")
        return True
    else:
        print("Booking ID reconciliation: FAIL")
        print(f"Missing booking IDs: {sorted(missing, key=str)}")
        print(f"Additional booking IDs: {sorted(additional, key=str)}")
        return False


def get_source_booking_revenue():
    con = get_sql_server_connection()
    try:
         cursor = con.cursor()
         query = f"SELECT {primary_key},{revenue_column} FROM {source_table}"
         cursor.execute(query)
         result = cursor.fetchall()
         booking_revenue = {row[0]: row[1] for row in result}
         return booking_revenue
    finally:
         con.close()

def get_target_booking_revenue():
    con = get_duckdb_connection()
    try:
       query = f"SELECT {primary_key},{revenue_column} FROM {target_table}"
       result=con.execute(query).fetchall()
       booking_revenue = {row[0]: row[1] for row in result}
       return booking_revenue
    finally:
      con.close()

def compare_booking_revenue():
    source = get_source_booking_revenue()
    target = get_target_booking_revenue()

    matched_ids = source.keys() & target.keys()
    mismatches = []

    for booking_id in matched_ids:
        if source[booking_id] != target[booking_id]:
            mismatches.append(
                (booking_id, source[booking_id], target[booking_id])
            )
    print(f"Matched booking IDs: {len(matched_ids)}")
    print(f"Revenue mismatches: {len(mismatches)}")

    if len(mismatches) > 0:
      print("Row-level revenue reconciliation: FAIL")
      print(f"Mismatch details: {mismatches}")
      return False
    else:
      print("Row-level revenue reconciliation: PASS")
      return True

def get_source_duplicate_ids():
    con = get_sql_server_connection()
    try:
         cursor = con.cursor()
         query = f"SELECT {primary_key},count(1) as Duplicate FROM {source_table} Group By {primary_key} Having Count(1)>1 "
         cursor.execute(query)
         result = cursor.fetchall()
         return [tuple(row) for row in result]
    finally:
         con.close()

def get_target_duplicate_ids():
    con = get_duckdb_connection()
    try:
       query = f"SELECT {primary_key},count(1) as Duplicate FROM {target_table} Group By {primary_key} Having Count(1)>1"
       result=con.execute(query).fetchall()
       return [tuple(row) for row in result]
    finally:
      con.close()


def compare_duplicate_ids():
    source = get_source_duplicate_ids()
    target = get_target_duplicate_ids()

    print(f"Source duplicate booking IDs: {len(source)}")
    print(f"Target duplicate booking IDs: {len(target)}")

    if len(source) > 0 or len(target) > 0:
        print("Duplicate booking validation: FAIL")
        print(f"Source duplicates: {source}")
        print(f"Target duplicates: {target}")
        return False
    else:
        print("Duplicate booking validation: PASS")
        return True



def get_source_null_ids():
    con = get_sql_server_connection()
    try:
         cursor = con.cursor()
         query = f"SELECT count(*) Null_Booking_Count FROM {source_table} where {primary_key} is null"
         cursor.execute(query)
         result = cursor.fetchone()[0]
         return result
    finally:
         con.close()


def get_target_null_ids():
    con = get_duckdb_connection()
    try:
       query = f"SELECT count(*) Null_Booking_Count FROM {target_table} where {primary_key} is null"
       result=con.execute(query).fetchone()[0]
       return result
    finally:
      con.close()

def compare_null_ids():
    source = get_source_null_ids()
    target = get_target_null_ids()

    print(f"Source null booking IDs: {source}")
    print(f"Target null booking IDs: {target}")
    if source > 0 or target > 0:
      print("Null Recncilaltion : FAIL")
      return False
    else:
      print("Null Recncilaltion: PASS")
      return True



if __name__ == "__main__":
    results = [
        compare_record_counts(),
        compare_revenue_amount(),
        compare_booking_ids(),
        compare_booking_revenue(),
        compare_duplicate_ids(),
        compare_null_ids()
    ]

    if all(results):
        print("\nOverall reconciliation: PASS")
        sys.exit(0)
    else:
        print("\nOverall reconciliation: FAIL")
        sys.exit(1)
