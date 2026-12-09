import os
import yaml
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


def load_config():
    with open(BASE_DIR / "config.yaml", "r") as file:
        return yaml.safe_load(file)


def get_sql_server_credentials():
    return {
        "host": os.getenv("SQL_SERVER_HOST"),
        "port": os.getenv("SQL_SERVER_PORT"),
        "database": os.getenv("SQL_SERVER_DATABASE"),
        "username": os.getenv("SQL_SERVER_USERNAME"),
        "password": os.getenv("SQL_SERVER_PASSWORD")
    }