import sys
from quality_rules import (
    find_invalid_statuses,
    find_missing_emails,
    load_customers,
)


def main():
    customers = load_customers("customers.csv")
    failure_counts = {
        "duplicate customer_id": 0,
        "missing email": 0,
        "invalid status": 0,
    }
    seen_customer_ids = set()

    for line_number, customer in enumerate(customers, start=2):
        customer_id = customer.get("customer_id", "")
        email = customer.get("email", "")
        status = customer.get("status", "")

        normalized_customer = {
            "customer_id": customer_id,
            "email": email,
            "status": status,
        }

        if customer_id in seen_customer_ids:
            failure_counts["duplicate customer_id"] += 1
            print(
                f"Duplicate customer_id: line {line_number}, "
                f"customer ID {customer_id}"
            )
        seen_customer_ids.add(customer_id)

        if find_missing_emails([normalized_customer]):
            failure_counts["missing email"] += 1
            print(
                f"Missing email: line {line_number}, "
                f"customer ID {customer_id}"
            )

        if find_invalid_statuses([normalized_customer]):
            failure_counts["invalid status"] += 1
            print(
                f"Invalid status: line {line_number}, "
                f"customer ID {customer_id}"
            )

    print("\nFailure counts:")
    for rule, count in failure_counts.items():
        print(f"{rule}: {count}")

    return 1 if any(failure_counts.values()) else 0


if __name__ == "__main__":
    sys.exit(main())