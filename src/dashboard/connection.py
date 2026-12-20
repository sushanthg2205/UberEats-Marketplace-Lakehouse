import os

import pandas as pd

from databricks import sql

SERVER_HOSTNAME = "dbc-abf11a66-71c9.cloud.databricks.com"
HTTP_PATH = "/sql/1.0/warehouses/2fa15fbd75dbdd1a"
CATALOG = "main"
SCHEMA = "uber_eats"


def get_connection():
    os.environ.setdefault("DATABRICKS_CONFIG_PROFILE", "sushanth")

    return sql.connect(
        server_hostname=SERVER_HOSTNAME,
        http_path=HTTP_PATH,
        auth_type="databricks-oauth",
    )


def query_dataframe(query: str) -> pd.DataFrame:
    connection = get_connection()
    cursor = None

    try:
        cursor = connection.cursor()
        cursor.execute(f"USE CATALOG {CATALOG}")
        cursor.execute(f"USE SCHEMA {SCHEMA}")
        cursor.execute(query)

        rows = cursor.fetchall()
        columns = [column[0] for column in cursor.description]

        return pd.DataFrame(rows, columns=columns)

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


def execute_sql(statement: str) -> None:
    connection = get_connection()
    cursor = None

    try:
        cursor = connection.cursor()
        cursor.execute(f"USE CATALOG {CATALOG}")
        cursor.execute(f"USE SCHEMA {SCHEMA}")
        cursor.execute(statement)

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()
