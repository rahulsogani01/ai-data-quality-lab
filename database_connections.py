import pyodbc
import duckdb

from config_loader import (
    BASE_DIR,
    load_config,
    get_sql_server_credentials
)

def get_sql_server_connection():
    config = load_config()
    credentials = get_sql_server_credentials()

    required = ["host", "port", "database", "username", "password"]

    for key in required:
        if not credentials[key]:
            raise ValueError(f"Missing SQL Server configuration: {key}")

    connection_string = (
        f"DRIVER={{{config['source']['driver']}}};"
        f"SERVER={credentials['host']},{credentials['port']};"
        f"DATABASE={credentials['database']};"
        f"UID={credentials['username']};"
        f"PWD={credentials['password']};"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(connection_string, timeout=10)


def get_duckdb_connection():
    config = load_config()

    db_path = BASE_DIR / config["target"]["database"]

    return duckdb.connect(str(db_path))