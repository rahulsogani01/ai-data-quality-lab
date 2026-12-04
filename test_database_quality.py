

import pytest
import duckdb
from database_quality_rules import (get_record_count,find_duplicate_bookings)


@pytest.fixture
def db_connection():
    con = duckdb.connect(":memory:")

    con.execute("""
        CREATE TABLE SOURCE_BOOKING (
            BOOKING_ID INTEGER,
            CUSTOMER_ID INTEGER,
            BOOKING_DATE DATE,
            REVENUE DECIMAL(10,2),
            STATUS VARCHAR
        )
    """)

    yield con

    con.close()


def test_empty_booking_table(db_connection):
    record_count = get_record_count(db_connection, "SOURCE_BOOKING")
    assert record_count == 0, f"Expected 0 records in SOURCE_BOOKING, but got {record_count}"

def test_booking_record_count(db_connection):
    db_connection.execute("""
        INSERT INTO SOURCE_BOOKING (BOOKING_ID, CUSTOMER_ID, BOOKING_DATE, REVENUE, STATUS) VALUES
            (101, 1, '2023-01-01', 100.00, 'CONFIRMED'),
            (102, 2, '2023-01-02', 200.00, 'CANCELLED'),
            (103, 3, '2023-01-03', 150.00, 'CONFIRMED'),
            (104, 4, '2023-01-04', 300.00, 'PENDING'),
            (105, 5, '2023-01-05', 250.00, 'CONFIRMED')
    """)
    record_count = get_record_count(db_connection, "SOURCE_BOOKING")
    assert record_count == 5, f"Expected 5 records in SOURCE_BOOKING, but got {record_count}"

# def test_duplicate_bookings(db_connection):
#     db_connection.execute("""
#         INSERT INTO SOURCE_BOOKING (BOOKING_ID, CUSTOMER_ID, BOOKING_DATE, REVENUE, STATUS) VALUES
#             (101, 1, '2023-01-01', 100.00, 'CONFIRMED'),
#             (102, 2, '2023-01-02', 200.00, 'CANCELLED'),
#             (102, 2, '2023-01-02', 200.00, 'CANCELLED'), -- Duplicate
#             (103, 3, '2023-01-03', 150.00, 'CONFIRMED'),
#             (104, 4, '2023-01-04', 300.00, 'PENDING'),
#             (105, 5, '2023-01-05', 250.00, 'CONFIRMED')
#     """)
#     duplicates = find_duplicate_bookings(db_connection, "SOURCE_BOOKING")
#     expected_duplicates = [(102, 2)]
#     assert duplicates == expected_duplicates, f"Expected duplicates: {expected_duplicates}, but got: {duplicates}"
# def test_no_duplicate_bookings(db_connection):
#     db_connection.execute("""
#         INSERT INTO SOURCE_BOOKING (BOOKING_ID, CUSTOMER_ID, BOOKING_DATE, REVENUE, STATUS) VALUES
#             (101, 1, '2023-01-01', 100.00, 'CONFIRMED'),
#             (102, 2, '2023-01-02', 200.00, 'CANCELLED'),
#             (103, 3, '2023-01-03', 150.00, 'CONFIRMED'),
#             (104, 4, '2023-01-04', 300.00, 'PENDING'),
#             (105, 5, '2023-01-05', 250.00, 'CONFIRMED')
#     """)
#     duplicates = find_duplicate_bookings(db_connection, "SOURCE_BOOKING")
#     expected_duplicates = []
#     assert duplicates == expected_duplicates, f"Expected no duplicates, but got: {duplicates}"

@pytest.mark.parametrize(
    "booking_ids, expected_duplicates",
    [
        ([], []),
        ([101, 102, 103], []),
        ([101, 102, 102], [(102, 2)]),
        ([101, 101, 101], [(101, 3)]),
        ([101, 101, 102, 102], [(101, 2), (102, 2)])
    ]
)

def test_duplicate_bookings_parameterised(
    db_connection, booking_ids, expected_duplicates
):
    # Arrange
    for booking_id in booking_ids:
        db_connection.execute(
            "INSERT INTO SOURCE_BOOKING (BOOKING_ID) VALUES (?)",
            [booking_id]
        )

    # Act
    # Write your validation function call here
    duplicates = find_duplicate_bookings(db_connection, "SOURCE_BOOKING")

    # Assert
    # Write your assertion here
    assert sorted(duplicates) == sorted(expected_duplicates), (
        f"Expected duplicates: {expected_duplicates}," f"but got: {duplicates}")