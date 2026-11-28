"""Reusable customer data quality rules."""

import csv
from pathlib import Path
from typing import Iterable, Mapping, Sequence

ALLOWED_STATUSES = {"Active", "Inactive"}

Customer = Mapping[str, str]


def load_customers(filename: str) -> list[dict[str, str]]:
    """Load customer records from a CSV file located beside this module.

    Args:
        filename: CSV filename, relative to the directory containing this module.

    Returns:
        A list of dictionaries keyed by the CSV column names.
    """
    file_path = Path(__file__).with_name(filename)

    with file_path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def find_duplicate_ids(customers: Iterable[Customer]) -> list[str]:
    """Find customer IDs that occur more than once.

    Each duplicated ID is returned once, sorted lexicographically.

    Args:
        customers: Iterable of customer records.

    Returns:
        Sorted unique customer IDs that occur multiple times.
    """
    customer_list = list(customers)
    customer_ids = [customer["customer_id"] for customer in customer_list]

    return sorted({
        customer_id
        for customer_id in customer_ids
        if customer_ids.count(customer_id) > 1
    })


def find_missing_emails(customers: Iterable[Customer]) -> list[str]:
    """Find customer IDs whose email value is blank or whitespace-only.

    Args:
        customers: Iterable of customer records.

    Returns:
        Customer IDs in record order, including repeated IDs if the affected
        records repeat the same ID.
    """
    missing_emails = []
    
    for customer in customers:
        if not customer["email"].strip():
            missing_emails.append(customer["customer_id"])

    return missing_emails


def find_invalid_statuses(customers: Iterable[Customer]) -> list[str]:
    """Find records with a status outside the allowed status values.

    The only valid statuses are ``Active`` and ``Inactive``.

    Args:
        customers: Iterable of customer records.

    Returns:
        Findings in record order, formatted as ``"customer_id: status"``.
    """
    invalid_statuses = []

    for customer in customers:
        if customer["status"] not in ALLOWED_STATUSES:
            invalid_statuses.append(
                f"{customer['customer_id']}: {customer['status']}"
            )

    return invalid_statuses


def generate_quality_summary(
    customers: Sequence[Customer],
) -> tuple[str, int]:
    """Generate the overall PASS/FAIL status and issue count.

    The issue count is the sum of individual validation findings:

    - One finding per duplicate customer ID
    - One finding per record with a missing email
    - One finding per record with an invalid status

    Args:
        customers: Sequence of customer records.

    Returns:
        A ``("PASS", 0)`` or ``("FAIL", finding_count)`` tuple.
    """
    duplicates = find_duplicate_ids(customers)
    missing_emails = find_missing_emails(customers)
    invalid_statuses = find_invalid_statuses(customers)

    total_issues = (
        len(duplicates)
        + len(missing_emails)
        + len(invalid_statuses)
    )

    overall_status = "PASS" if total_issues == 0 else "FAIL"

    return overall_status, total_issues