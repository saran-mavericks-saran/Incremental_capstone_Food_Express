import pyodbc
from src.util.property_util import PropertyUtil


class DBConnection:
    connection: pyodbc.Connection | None = None

    @staticmethod
    def get_connection() -> pyodbc.Connection:
        if DBConnection.connection is None:
            conn_str = PropertyUtil.get_property_string()
            DBConnection.connection = pyodbc.connect(conn_str)
        return DBConnection.connection

    @staticmethod
    def close_connection() -> None:
        if DBConnection.connection is not None:
            DBConnection.connection.close()
            DBConnection.connection = None