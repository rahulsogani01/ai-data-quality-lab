from quality_rules import (
    find_duplicate_ids,
    find_invalid_statuses,
    find_missing_emails,
    generate_quality_summary,
    load_customers,
)


invalid_customers = load_customers("customers.csv")
valid_customers = load_customers("customers_valid.csv")

print("DATA QUALITY REPORT")
print("-------------------")
print(f"Invalid dataset: {len(invalid_customers)} records")
print(f"Valid dataset: {len(valid_customers)} records")


print("\nDUPLICATE CUSTOMER ID CHECK")
print("---------------------------")

print(f"Invalid dataset: {find_duplicate_ids(invalid_customers)}")
print(f"Valid dataset: {find_duplicate_ids(valid_customers)}")


print("\nMISSING EMAIL CHECK")
print("-------------------")

print(f"Invalid dataset: {find_missing_emails(invalid_customers)}")
print(f"Valid dataset: {find_missing_emails(valid_customers)}")


print("\nINVALID STATUS CHECK")
print("--------------------")

print(f"Invalid dataset: {find_invalid_statuses(invalid_customers)}")
print(f"Valid dataset: {find_invalid_statuses(valid_customers)}")


print("\nOVERALL DATA QUALITY SUMMARY")
print("----------------------------")

for name, customers in [
    ("Invalid dataset", invalid_customers),
    ("Valid dataset", valid_customers),
]:
    status, issues = generate_quality_summary(customers)

    print(f"{name}: {status} | Total issues: {issues}")