import pytest
import cross_database_reconciliation as recon


@pytest.mark.parametrize(
    "source_count, target_count, expected",
    [(10000, 10000, True),
        (10000, 9999, False),
        (10000, 10001, False),
        (0, 0, True),
        (0, 10000, False),
        (10000, 0, False)
    ]
)

def test_compare_record_counts(monkeypatch, source_count, target_count, expected):

    # Arrange
    monkeypatch.setattr(recon, "get_source_count", lambda: source_count)
    monkeypatch.setattr(recon, "get_target_count", lambda: target_count)

    # Act
    actual = recon.compare_record_counts()

    # Assert
    assert actual == expected


@pytest.mark.parametrize(
    "source_revenue, target_revenue, expected",
    [   (2340000, 2340000, True),
        (2340000, 2340100, False),
        (2340000, 2339900, False),
        (0, 0, True),
        (0, 100, False),
        (100, 0, False),
        (None, None, True),
        (None, 100, False),
        (100, None, False)
    ]
)

def test_compare_revenue_amount(monkeypatch, source_revenue, target_revenue, expected):

    # Arrange
    monkeypatch.setattr(recon, "get_source_revenue", lambda: source_revenue)
    monkeypatch.setattr(recon, "get_target_revenue", lambda: target_revenue)

    # Act
    actual = recon.compare_revenue_amount()

    # Assert
    assert actual == expected


@pytest.mark.parametrize(
    "source_ids, target_ids, expected",
    [
        ({101, 102, 103}, {101, 102, 103}, True),
        ({101, 102, 103}, {101, 102}, False),
        ({101, 102}, {101, 102, 103}, False),
        (set(), set(), True),
        (set(), {101, 102}, False),
        ({101, 102}, set(), False),
        ({101, 102}, {103, 104}, False),
        ({101, 102}, {101, 102, 103, None}, False)
    ]
)
def test_compare_booking_ids(monkeypatch, source_ids, target_ids, expected):
    # Arrange
    monkeypatch.setattr(recon, "get_source_booking_ids", lambda: source_ids)
    monkeypatch.setattr(recon, "get_target_booking_ids", lambda: target_ids)

    # Act
    actual = recon.compare_booking_ids()

    # Assert
    assert actual == expected


@pytest.mark.parametrize(
    "source, target, expected",
    [
        ({101: 100, 102: 200}, {101: 100, 102: 200}, True),
        ({101: 100, 102: 200}, {101: 150, 102: 200}, False),
        ({101: 100, 102: 200}, {101: 150, 102: 150}, False),
        ({}, {}, True),
        ({101: 100, 102: 200}, {101: 100}, True),
        ({101: 100}, {101: 100, 102: 200}, True),
        ({101: 100}, {101: None}, False),
        ({101: None}, {101: None}, True)
    ]
)
def test_compare_booking_revenue(monkeypatch, source, target, expected):

    # Arrange
    monkeypatch.setattr(recon, "get_source_booking_revenue", lambda: source)
    monkeypatch.setattr(recon, "get_target_booking_revenue", lambda: target)

    # Act
    actual = recon.compare_booking_revenue()

    # Assert
    assert actual == expected

@pytest.mark.parametrize(
    "source, target, expected",
    [
        ([], [], True),
        ([(101, 2)], [], False),
        ([], [(101, 2)], False),
        ([(101, 2)], [(101, 2)], False),
        ([(101, 2)], [(102, 3)], False),
        ([], [(101, 2), (102, 3)], False)
    ]
)
def test_compare_duplicate_ids(monkeypatch, source, target, expected):

    # Arrange
    monkeypatch.setattr(recon, "get_source_duplicate_ids", lambda: source)
    monkeypatch.setattr(recon, "get_target_duplicate_ids", lambda: target)

    # Act
    actual = recon.compare_duplicate_ids()

    # Assert
    assert actual == expected

@pytest.mark.parametrize(
    "source, target, expected",
    [
        (0, 0, True),
        (1, 0, False),
        (0, 1, False),
        (1, 1, False),
        (2, 3, False),
        (0, 5, False)
    ]
)
def test_compare_null_ids(monkeypatch, source, target, expected):

    # Arrange
    monkeypatch.setattr(recon, "get_source_null_ids", lambda: source)
    monkeypatch.setattr(recon, "get_target_null_ids", lambda: target)

    # Act
    actual = recon.compare_null_ids()

    # Assert
    assert actual == expected