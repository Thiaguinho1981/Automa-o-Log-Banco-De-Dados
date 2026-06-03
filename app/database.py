import pyodbc

from app.config import DB_DRIVER, DB_PASSWORD, DB_SERVER, DB_USER


def get_connection(database="master"):
    conn_str = (
        f"DRIVER={{{DB_DRIVER}}};"
        f"SERVER={DB_SERVER};"
        f"DATABASE={database};"
        f"UID={DB_USER};"
        f"PWD={DB_PASSWORD};"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(conn_str, autocommit=True)
