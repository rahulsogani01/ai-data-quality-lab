import pytest
import duckdb


from database_quality_rules import (
    get_record_count,
    find_duplicate_bookings,
    find_null_values,
    find_invalid_booking_status,
    find_invalid_booking_revenue,
    find_missing_bookings,
    find_additional_bookings,
    find_revenue_mismatches
)
from decimal import Decimal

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
    """
    )
    con.execute("""

        CREATE TABLE TARGET_BOOKING (
            BOOKING_ID INTEGER,
            CUSTOMER_ID INTEGER,
            BOOKING_DATE DATE,
            REVENUE DECIMAL(10,2),
            STATUS VARCHAR
        )
    """)

    yield con

    con.close()



@pytest.mark.parametrize(
    "booking_status_revenue,expected_result",
    [
        ([("CONFIRMED", 100), ("CANCELLED", -50)],0),
        ([("CONFIRMED", -50), ("CANCELLED", 100)],2),
        ([("CONFIRMED", 0), ("CANCELLED", -50)],0),
        ([("CONFIRMED", 100), ("CANCELLED", 0)],0),
        ([("CONFIRMED", None), ("CANCELLED", -50)],1),
        ([("CONFIRMED", 100), ("CANCELLED", None)],1),
        ([("CONFIRMED", -100), ("CANCELLED", None)],2),
        ([],0),
        ([("CONFIRMED", -100)],1),
        ([("CANCELLED", 50)],1),
        ([("CONFIRMED", -0.01), ("CANCELLED", 0.01)],2)
    ]
)


def test_invalid_booking_revenue_parameterised(
    db_connection, booking_status_revenue, expected_result
):
    # Arrange
    for status, revenue in booking_status_revenue:
        db_connection.execute(
            "INSERT INTO SOURCE_BOOKING (STATUS, REVENUE) VALUES (?, ?)",
            [status, revenue]
        )

    # Act
    invalid_status_revenue = find_invalid_booking_revenue(
        db_connection, "SOURCE_BOOKING"
    )

    # Assert
    assert len(invalid_status_revenue) == expected_result, (
        f"Expected invalid count: {expected_result}, "
        f"but got: {len(invalid_status_revenue)}"
    )



@pytest.mark.parametrize(
    "booking_statuses, expected_invalid_count",
    [
        ([], 0),
        (['CONFIRMED', 'CANCELLED'], 0),
        (['CONFIRMED', 'INVALID', 'CANCELLED'], 1),
        ([" "], 1),
        ([None],1),
        ([" CONFIRMED", "CANCELLED "], 2),
        (["confirmed", "cancelled"], 2),
        (["confirm", "can"], 2),
        (["Test", "Test1"], 2),
        (["1", "0"], 2),
        (["Confirmed", "Cancelled"], 2),
        ([""], 1),
        (["CONFIRMED", None], 1)
    ]
)

def test_invalid_booking_status_parameterised(db_connection, booking_statuses, expected_invalid_count):
    # Arrange
    for status in booking_statuses:
        db_connection.execute(
            "INSERT INTO SOURCE_BOOKING (STATUS) VALUES (?)",
            [status]
        )

    # Act
    invalid_values = find_invalid_booking_status(db_connection, "SOURCE_BOOKING")

    # Assert
    assert len(invalid_values) == expected_invalid_count, (
        f"Expected invalid count: {expected_invalid_count}, but got: {len(invalid_values)}"
    )


@pytest.mark.parametrize(
    "booking_ids, expected_null_count",
    [
        ([], 0),
        ([101, 102, 103], 0),
        ([101, None, None], 2),
        ([101, None, 101], 1),
        ([None, None, None], 3),
        ([101, 0, 102], 0)
    ]
)


def test_null_booking_ids_parameterised(db_connection, booking_ids, expected_null_count):
    # Arrange
    for booking_id in booking_ids:
        db_connection.execute(
            "INSERT INTO SOURCE_BOOKING (BOOKING_ID) VALUES (?)",
            [booking_id]
        )

    # Act
    null_values = find_null_values(db_connection, "SOURCE_BOOKING", "BOOKING_ID")

    # Assert
    assert len(null_values) == expected_null_count, (
        f"Expected null count: {expected_null_count}, but got: {len(null_values)}"
    )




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
    duplicates = find_duplicate_bookings(
        db_connection, "SOURCE_BOOKING"
    )

    # Assert
    assert sorted(duplicates) == sorted(expected_duplicates), (
        f"Expected duplicates: {expected_duplicates}, "
        f"but got: {duplicates}"
    )

@pytest.mark.parametrize(
    "source_booking_ids,target_booking_ids,expected_match",
    [
        ([], [], True),
        ([101, 102,103], [101, 102], False),
        ([101, 102], [101, 102], True),
        ([101, 102], [101, 102 ,103], False),
        ([101, 102], [], False),
        ([101, 102], [103, 104], True),
        ([], [101, 102], False)
    ]
)
def test_source_target_record_count(db_connection, source_booking_ids, target_booking_ids, expected_match):
    # Arrange
    for booking_id in source_booking_ids:
        db_connection.execute(
            "INSERT INTO SOURCE_BOOKING (BOOKING_ID) VALUES (?)",
            [booking_id]
        )
    for booking_id in target_booking_ids:
        db_connection.execute(
            "INSERT INTO TARGET_BOOKING (BOOKING_ID) VALUES (?)",
            [booking_id]
        )

    # Act
    source_count = get_record_count(db_connection, "SOURCE_BOOKING")
    target_count = get_record_count(db_connection, "TARGET_BOOKING")


    
    actual_match = (source_count == target_count)

    # Assert
 # Assert
    assert actual_match == expected_match, (
        f"Expected match: {expected_match}, "
        f"but got: {actual_match}. "
        f"Source count: {source_count}, "
        f"Target count: {target_count}"
    )

@pytest.mark.parametrize(
    "source_bookings,target_bookings,expected_missing_bookings",
    [
        ([], [], []),
        ([101, 102], [101, 102], []),
        ([101, 102, 103], [101, 102], [(103,)]),
        ([101, 102, 103], [101], [(102,), (103,)]),
        ([101, 102], [], [(101,), (102,)]),
        ([], [101, 102], []),
        ([101, 102], [103, 104], [(101,), (102,)]),
        ([101, 102], [101, 102, 103], [])
    ]
)
def test_find_missing_bookings(db_connection, source_bookings, target_bookings, expected_missing_bookings):
    # Arrange
    for booking_id in source_bookings:
        db_connection.execute(
            "INSERT INTO SOURCE_BOOKING (BOOKING_ID) VALUES (?)",
            [booking_id]
        )

    for booking_id in target_bookings:
        db_connection.execute(
            "INSERT INTO TARGET_BOOKING (BOOKING_ID) VALUES (?)",
            [booking_id]
        )

    # Act
    missing_bookings = find_missing_bookings(
        db_connection, "SOURCE_BOOKING", "TARGET_BOOKING"
    )

    # Assert
    assert sorted(missing_bookings) == sorted(expected_missing_bookings), (
        f"Expected missing bookings: {expected_missing_bookings}, "
        f"but got: {missing_bookings}"
    )

@pytest.mark.parametrize(
    "source_bookings,target_bookings,expected_additional_bookings",
    [
        ([], [], []),
        ([101, 102], [101, 102], []),
        ([101, 102, 103], [101, 102], []),
        ([101, 102, 103], [101], []),
        ([101, 102], [], []),
        ([], [101, 102], [(101,), (102,)]),
        ([101, 102], [103, 104], [(103,), (104,)]),
        ([101, 102], [101, 102, 103], [(103,)])
    ]
)
def test_find_additional_bookings(db_connection, source_bookings, target_bookings, expected_additional_bookings):
    # Arrange
    for booking_id in source_bookings:
        db_connection.execute(
            "INSERT INTO SOURCE_BOOKING (BOOKING_ID) VALUES (?)",
            [booking_id]
        )

    for booking_id in target_bookings:
        db_connection.execute(
            "INSERT INTO TARGET_BOOKING (BOOKING_ID) VALUES (?)",
            [booking_id]
        )

    # Act
    additional_bookings = find_additional_bookings(
        db_connection, "SOURCE_BOOKING", "TARGET_BOOKING"
    )

    # Assert
    assert sorted(additional_bookings) == sorted(expected_additional_bookings), (
        f"Expected additional bookings: {expected_additional_bookings}, "
        f"but got: {additional_bookings}"
    )

@pytest.mark.parametrize(
    "source_bookings,target_bookings,expected_mismatches",
    [
        ([(101,100)],[(101,100)],[]),
        ([(101,100)],[(101,150)],[(101, 100, 150, 50)]),
        ([(101,150)],[(101,100)],[(101, 150, 100, -50)]),
        ([(101,None)],[(101,100)],[(101, None, 100, None)]),
        ([(101,100)],[(101,None)],[(101, 100, None, None)]),
        ([(101,None)],[(101,None)],[]),
        ([(101,0)],	[(101,100)],[(101, 0, 100, 100)]),
        ([(101,-100)],	[(101,-50)],	[(101, -100, -50, 50)]),
        ([(101,Decimal("100.50"))],	[(101,Decimal("100.51"))],	[(101, Decimal("100.50"), Decimal("100.51"), Decimal("0.01"))]),
        ([(101, 100), (102, 200)],[(101, 100), (102, None)],[(102, 200, None, None)]),
        ([(101, 100)],[(101, 150), (102, 200)],[(101, 100, 150, 50)]),
        ([(101, 100), (102, 200)],[(101, 150), (102, 150)],[(101, 100, 150, 50), (102, 200, 150, -50)]),
        ([(101, 100), (102, 200)],[(101, 100)],[]),
        ([],[],[])

    ]
)
def test_find_revenue_mismatches(
    db_connection,
    source_bookings,
    target_bookings,
    expected_mismatches
):
    # Arrange
    for booking in source_bookings:
        db_connection.execute(
            "INSERT INTO SOURCE_BOOKING (BOOKING_ID, REVENUE) VALUES (?, ?)",
            booking
        )

    for booking in target_bookings:
        db_connection.execute(
            "INSERT INTO TARGET_BOOKING (BOOKING_ID, REVENUE) VALUES (?, ?)",
            booking
        )

    # Act
    actual_mismatches = find_revenue_mismatches(
        db_connection,
        "SOURCE_BOOKING",
        "TARGET_BOOKING"
    )

    # Assert
    assert actual_mismatches == expected_mismatches