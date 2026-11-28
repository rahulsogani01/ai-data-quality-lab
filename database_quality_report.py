
from database_quality_rules import (
    get_connection,
    get_record_count,
    get_total_revenue,
    find_revenue_mismatches,
    find_missing_bookings
)

con = get_connection()

source_count = get_record_count(con, "SOURCE_BOOKING")
target_count = get_record_count(con, "TARGET_BOOKING")

source_revenue = get_total_revenue(con, "SOURCE_BOOKING")
target_revenue = get_total_revenue(con, "TARGET_BOOKING")

print(f"Source record count: {source_count}")
print(f"Target record count: {target_count}")

print(f"Source total revenue: {source_revenue}")
print(f"Target total revenue: {target_revenue}")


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


con.close()
