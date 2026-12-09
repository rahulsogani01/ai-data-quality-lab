
from database_quality_rules import (
    get_connection,
    get_record_count,
    get_total_revenue,
    find_revenue_mismatches,
    find_missing_bookings,
    find_duplicate_bookings,
    find_null_values,
    find_invalid_booking_status,
    find_invalid_booking_revenue
)

con = get_connection()

source_count = get_record_count(con, "SOURCE_BOOKING")
target_count = get_record_count(con, "TARGET_BOOKING")

source_revenue = get_total_revenue(con, "SOURCE_BOOKING")
target_revenue = get_total_revenue(con, "TARGET_BOOKING")

source_duplicates = find_duplicate_bookings(con, "SOURCE_BOOKING")
target_duplicates = find_duplicate_bookings(con, "TARGET_BOOKING")

source_null_values = find_null_values(con, "SOURCE_BOOKING", "BOOKING_ID")
target_null_values = find_null_values(con, "TARGET_BOOKING", "BOOKING_ID")

source_invalid_statuses = find_invalid_booking_status(con, "SOURCE_BOOKING")
target_invalid_statuses = find_invalid_booking_status(con, "TARGET_BOOKING")

source_invalid_revenue = find_invalid_booking_revenue(con, "SOURCE_BOOKING")
target_invalid_revenue = find_invalid_booking_revenue(con, "TARGET_BOOKING")

print(f"Source record count: {source_count}")
print(f"Target record count: {target_count}")

print(f"Source total revenue: {source_revenue}")
print(f"Target total revenue: {target_revenue}")

print(f"Source duplicate bookings: {(source_duplicates)}")
print(f"Target duplicate bookings: {(target_duplicates)}")


print("\nRECONCILIATION RESULTS")
print("----------------------")

if source_count == target_count:
    print("Record count reconciliation: PASS")
else:
    print("Record count reconciliation: FAIL")

if source_revenue == target_revenue:
    print("Total revenue reconciliation: PASS")
else:
    print("Total revenue reconciliation: FAIL")


print("\nROW LEVEL RECONCILIATION")
print("------------------------")

mismatches = find_revenue_mismatches(
    con,
    "SOURCE_BOOKING",
    "TARGET_BOOKING"
)

if len(mismatches) == 0:
    print("Revenue reconciliation: PASS")
else:
    print("Revenue reconciliation: FAIL")
    print(f"Total mismatched bookings: {len(mismatches)}")

    for booking in mismatches:
        print(booking)



print("\nBOOKING COMPLETENESS CHECK")
print("--------------------------")

missing_bookings = find_missing_bookings(
    con, "SOURCE_BOOKING", "TARGET_BOOKING"
)

additional_bookings = find_missing_bookings(
    con, "TARGET_BOOKING", "SOURCE_BOOKING"
)

print(f"Missing bookings: {missing_bookings}")
print(f"Additional bookings: {additional_bookings}")

if not missing_bookings and not additional_bookings:
    print("Booking completeness: PASS")
else:
    print("Booking completeness: FAIL")

duplicate_bookings_source = find_duplicate_bookings(con, "SOURCE_BOOKING")
duplicate_bookings_target = find_duplicate_bookings(con, "TARGET_BOOKING")

print(f"Source duplicate bookings: {(duplicate_bookings_source)}")
print(f"Target duplicate bookings: {(duplicate_bookings_target)}")

if not duplicate_bookings_source and not duplicate_bookings_target:
    print("Duplicate booking check: PASS")
else:
    print("Duplicate booking check: FAIL")


source_null_values = find_null_values(con, "SOURCE_BOOKING", "BOOKING_ID")
target_null_values = find_null_values(con, "TARGET_BOOKING", "BOOKING_ID")

print(f"Source null values: {source_null_values}")
print(f"Target null values: {target_null_values}")

if not source_null_values and not target_null_values:
    print("Null value check: PASS")
else:
    print("Null value check: FAIL")


source_invalid_statuses = find_invalid_booking_status(con, "SOURCE_BOOKING")
target_invalid_statuses = find_invalid_booking_status(con, "TARGET_BOOKING")

print(f"Source invalid statuses: {source_invalid_statuses}")
print(f"Target invalid statuses: {target_invalid_statuses}")

if not source_invalid_statuses and not target_invalid_statuses:
    print("Invalid status check: PASS")
else:
    print("Invalid status check: FAIL")


source_invalid_revenue = find_invalid_booking_revenue(con, "SOURCE_BOOKING")
target_invalid_revenue = find_invalid_booking_revenue(con, "TARGET_BOOKING")

print(f"\nSource invalid revenue count: {len(source_invalid_revenue)}")

for record in source_invalid_revenue:
    print(record)

print(f"\nTarget invalid revenue count: {len(target_invalid_revenue)}")

for record in target_invalid_revenue:
    print(record)

if not source_invalid_revenue and not target_invalid_revenue:
    print("Invalid revenue check: PASS")
else:
    print("Invalid revenue check: FAIL")

con.close()
