import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import validate_customers

from quality_rules import (
    ALLOWED_STATUSES,
    find_duplicate_ids,
    find_invalid_statuses,
    find_missing_emails,
    generate_quality_summary,
    load_customers,
)


def test_customer_ids_are_unique():
    """Check that no customer_id appears more than once."""
    customers = load_customers("customers_valid.csv")
    duplicates = find_duplicate_ids(customers)

    assert not duplicates, f"Duplicate customer_id values found: {duplicates}"


def test_emails_are_present_and_not_blank():
    """Check that every customer has a non-blank email."""
    customers = load_customers("customers_valid.csv")
    customers_without_email = find_missing_emails(customers)

    assert not customers_without_email, (
        f"Missing or blank emails for customer IDs: {customers_without_email}"
    )


def test_statuses_are_valid():
    """Check that each status is exactly Active or Inactive."""
    customers = load_customers("customers_valid.csv")
    invalid_statuses = find_invalid_statuses(customers)

    assert not invalid_statuses, (
        f"Invalid customer statuses found: {invalid_statuses}"
    )


def test_allowed_status_values():
    assert ALLOWED_STATUSES == {"Active", "Inactive"}


@pytest.mark.parametrize(
    "filename, expected_count",
    [
        ("customers.csv", 5),
        ("customers_valid.csv", 4),
    ],
)
def test_customer_record_count(filename, expected_count):
    customers = load_customers(filename)
    assert len(customers) == expected_count


@pytest.mark.parametrize(
    "filename, expected_duplicates",
    [
        ("customers.csv", ["103"]),
        ("customers_valid.csv", []),
    ],
)
def test_expected_duplicate_customer_ids(filename, expected_duplicates):
    customers = load_customers(filename)
    assert find_duplicate_ids(customers) == expected_duplicates


@pytest.mark.parametrize(
    "filename, expected_missing_emails",
    [
        ("customers.csv", ["103"]),
        ("customers_valid.csv", []),
    ],
)
def test_expected_missing_emails(filename, expected_missing_emails):
    customers = load_customers(filename)
    assert find_missing_emails(customers) == expected_missing_emails


@pytest.mark.parametrize(
    "filename, expected_invalid_statuses",
    [
        ("customers.csv", ["104: Unknown"]),
        ("customers_valid.csv", []),
    ],
)
def test_expected_invalid_statuses(filename, expected_invalid_statuses):
    customers = load_customers(filename)
    assert find_invalid_statuses(customers) == expected_invalid_statuses


@pytest.mark.parametrize(
    "filename, expected_summary",
    [
        ("customers.csv", ("FAIL", 3)),
        ("customers_valid.csv", ("PASS", 0)),
    ],
)
def test_generate_quality_summary(filename, expected_summary):
    customers = load_customers(filename)
    assert generate_quality_summary(customers) == expected_summary


def test_validate_customers_main_returns_invalid(monkeypatch, capsys):
    """Invalid data should return 1 and print exact findings."""
    customers = [
        {
            "customer_id": "101",
            "name": "John",
            "email": "john@test.com",
            "status": "Active",
        },
        {
            "customer_id": "102",
            "name": "Sarah",
            "email": "sarah@test.com",
            "status": "Active",
        },
        {
            "customer_id": "103",
            "name": "Mike",
            "email": "",
            "status": "Inactive",
        },
        {
            "customer_id": "103",
            "name": "Mike",
            "email": "mike@test.com",
            "status": "Active",
        },
        {
            "customer_id": "104",
            "name": "Emma",
            "email": "emma@test.com",
            "status": "Unknown",
        },
    ]

    monkeypatch.setattr(
        validate_customers,
        "load_customers",
        lambda filename: customers,
    )

    assert validate_customers.main() == 1

    assert capsys.readouterr().out == (
        "Missing email: line 4, customer ID 103\n"
        "Duplicate customer_id: line 5, customer ID 103\n"
        "Invalid status: line 6, customer ID 104\n"
        "\n"
        "Failure counts:\n"
        "duplicate customer_id: 1\n"
        "missing email: 1\n"
        "invalid status: 1\n"
    )


def test_validate_customers_main_returns_valid(monkeypatch, capsys):
    """Valid data should return 0 and print only zero failure counts."""
    customers = [
        {
            "customer_id": "201",
            "name": "John",
            "email": "john@test.com",
            "status": "Active",
        },
        {
            "customer_id": "202",
            "name": "Sarah",
            "email": "sarah@test.com",
            "status": "Active",
        },
        {
            "customer_id": "203",
            "name": "Mike",
            "email": "mike@test.com",
            "status": "Inactive",
        },
        {
            "customer_id": "204",
            "name": "Emma",
            "email": "emma@test.com",
            "status": "Active",
        },
    ]

    monkeypatch.setattr(
        validate_customers,
        "load_customers",
        lambda filename: customers,
    )

    assert validate_customers.main() == 0

    assert capsys.readouterr().out == (
        "\n"
        "Failure counts:\n"
        "duplicate customer_id: 0\n"
        "missing email: 0\n"
        "invalid status: 0\n"
    )


@pytest.mark.parametrize(
    "source_filename, expected_exit_code",
    [
        ("customers.csv", 1),
        ("customers_valid.csv", 0),
    ],
)
def test_validate_customers_cli_exit_codes(
    tmp_path,
    source_filename,
    expected_exit_code,
):
    """Exercise both CLI exit codes without changing workspace CSV files."""
    workspace = Path(__file__).parent

    shutil.copy2(workspace / "validate_customers.py", tmp_path)
    shutil.copy2(workspace / "quality_rules.py", tmp_path)
    shutil.copy2(workspace / source_filename, tmp_path / "customers.csv")

    result = subprocess.run(
        [sys.executable, str(tmp_path / "validate_customers.py")],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == expected_exit_code