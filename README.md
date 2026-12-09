# AI Data Quality Lab

## 1. Project Overview

A hands-on learning project demonstrating AI-assisted data quality
engineering, automated testing, continuous integration and quality
governance using Python, Pytest and GitHub Actions.

The objective is to detect data defects early, provide automated
test evidence and support risk-based quality decisions.

## 2. Technology Stack

- Python
- Pytest
- GitHub Copilot
- Git and GitHub
- GitHub Actions
- VS Code
- Ubuntu / WSL
- YAML
- CSV
- HTML and JUnit XML reporting

## 3. Framework Architecture

```mermaid
flowchart TD
    A[Customer CSV Data] --> B[Reusable Data Quality Rules]
    B --> C[Data Validation]
    B --> D[Data Quality Summary]
    B --> E[Pytest Automation]
    F[Git Push / Pull Request] --> G[GitHub Actions]
    G --> E
    E --> H[HTML and XML Reports]
    E --> I{Test Outcome}
    I -->|Pass| J[Successful CI Check]
    I -->|Fail| K[Failed CI Check]
```

## 4. Project Structure

| File | Purpose |
|---|---|
| customers.csv | Dataset containing intentional defects |
| customers_valid.csv | Valid customer dataset |
| quality_rules.py | Reusable data quality rules |
| validate_customers.py | Data validation and CLI exit codes |
| data_quality_report.py | Data quality summary reporting |
| test_customers.py | Automated Pytest test suite |
| requirements.txt | Pinned Python dependencies |
| .github/workflows/data-quality-ci.yml | CI pipeline configuration |
| .gitignore | Excludes local and generated files |
| README.md | Project documentation |

## 5. Data Quality Rules

| Rule | Quality Dimension |
|---|---|
| Duplicate customer ID detection | Uniqueness |
| Missing or blank email detection | Completeness |
| Allowed customer status validation | Validity |
| Expected record count validation | Completeness |

Allowed customer statuses:

- Active
- Inactive

## 6. Automated Test Coverage

The CSV validation framework contains 18 automated tests:

- Positive data validation
- Negative data validation
- Duplicate customer ID detection
- Missing email detection
- Invalid customer status detection
- Parameterised test scenarios
- Record count validation
- Data quality summary validation
- Main function validation
- CLI exit code validation
- Subprocess integration testing

## 7. AI-Assisted Development

GitHub Copilot was used to support:

- Initial data quality analysis
- Test scenario generation
- Python code generation
- Code review and refactoring
- Automated test development

Human review was applied to validate generated code,
test expectations and business rules.

AI-generated outputs were not accepted without validation.

## 8. Continuous Integration

GitHub Actions automatically executes the test suite when:

- Changes are pushed to the main branch
- A pull request targets the main branch
- The workflow is triggered manually

The CI pipeline performs the following activities:

1. Checkout repository
2. Set up Python
3. Install dependencies
4. Execute automated tests
5. Generate HTML and JUnit XML reports
6. Upload test artifacts, including when tests fail

## 9. Failure and Recovery Demonstration

A controlled data defect was introduced on a separate
feature branch to validate automated defect detection.

| Scenario | Passed | Failed | CI Status |
|---|---:|---:|---|
| Initial baseline | 18 | 0 | PASS |
| Duplicate customer ID introduced | 14 | 4 | FAIL |
| Duplicate customer ID corrected | 18 | 0 | PASS |

The demonstration confirmed that:

- Data defects are detected automatically.
- Failed tests produce diagnostic evidence.
- CI execution fails when test assertions fail.
- Test reports remain available after failure.
- Correcting the defect restores successful CI execution.

The demonstration pull request was closed without merging
because there were no outstanding file changes.

## 10. Quality Governance

A Main Branch Quality Gate ruleset was configured to demonstrate:

- Pull request-based change management
- Mandatory successful CI status checks
- Up-to-date branch validation
- Conversation resolution before merging
- Branch deletion protection
- Force push protection

Note: Ruleset enforcement is disabled due to the current
GitHub plan limitation for this private repository.
Automatic merge blocking has not been implemented or verified.

## 11. Running the Project Locally

### Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Run data validation

```bash
python validate_customers.py
```

The default dataset contains intentional defects and is
expected to return exit code 1.

### Generate data quality summary

```bash
python data_quality_report.py
```

### Run automated tests

```bash
python -m pytest test_customers.py -v
```

### Generate test reports

```bash
python -m pytest test_customers.py -v \
  --junitxml=test_results.xml \
  --html=test_report.html \
  --self-contained-html
```

## 12. Current Project Status

- Reusable data quality framework: Completed
- Automated test suite: Completed
- AI-assisted development: Demonstrated
- Continuous integration: Completed
- Automated test reporting: Completed
- CI failure and recovery: Demonstrated
- Branch protection: Configured but not enforced

## 13. Future Enhancements

- Snowflake integration
- dbt data quality testing
- Pandas-based data processing
- Schema validation
- Configurable data quality thresholds
- Risk-based test categorisation
- Docker containerisation
- AI-assisted test failure analysis
- Data quality monitoring dashboards

## 14. Project Scope

This is an independent learning and portfolio project
using sample customer data. It demonstrates foundational
quality engineering practices and is not a production-ready
data quality platform.


## Cross-Database Reconciliation Framework

### Overview

A configuration-driven Python framework for validating data migration
between SQL Server and DuckDB.

### Key Features

- YAML-driven database and reconciliation configuration.
- Environment-based credential management.
- Transactional data transfer in batches of 1,000 records.
- Source-to-target reconciliation of 10,000 booking records.
- Six independent data quality validations.
- Controlled defect injection and detection.
- 43 parameterised pytest cases using monkeypatch.
- CLI exit codes for pipeline integration.

### Reconciliation Coverage

| Validation | Automated Tests |
|---|---:|
| Record count | 6 |
| Aggregate revenue | 9 |
| Booking ID completeness | 8 |
| Row-level revenue | 8 |
| Duplicate booking IDs | 6 |
| NULL booking IDs | 6 |
| Total | 43 |

### Architecture

```mermaid
flowchart TD
    A[SQL Server Source] --> B[Python Batch Transfer]
    B --> C[DuckDB Target]
    A --> D[Reconciliation Engine]
    C --> D
    E[YAML Configuration] --> B
    E --> D
    D --> F[Validation Results]
    F --> G[CLI Exit Code]
    H[Pytest and Monkeypatch] --> D
```

### Execution

```bash
python cross_database_setup.py
python cross_database_load.py
python cross_database_reconciliation.py
```

### Automated Testing

```bash
python -m pytest test_cross_database_reconciliation.py -v
```

The automated tests validate reconciliation logic using simulated
database responses without requiring live database connections.

### Verified Results

- Source records: 10,000
- Target records: 10,000
- Reconciled revenue: 2,340,000.00
- Automated tests: 43 passed
- Controlled defect scenarios: 6 verified
- Successful reconciliation exit code: 0
- Failed reconciliation exit code: 1

### Limitations

This is a local proof of concept using full-refresh data transfer.
Production-scale processing, incremental loading and additional
database adapters are outside the current scope.

Defect injection must only be performed against test databases.
Live execution requires a configured SQL Server source and local
database credentials.