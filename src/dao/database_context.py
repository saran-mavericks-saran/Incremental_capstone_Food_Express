from src.driver.db_driver import SQLServerDriver
from src.util.db_connection import DBConnection


class DatabaseContext:
    """High-level database context wrapping SQLServerDriver."""

    def __init__(self, connection=None):
        self.connection = connection or DBConnection.get_connection()
        self.driver = SQLServerDriver(self.connection)

    def fetch_one(self, sql: str, params: tuple = ()) -> dict | None:
        return self.driver.query_one(sql, params)

    def fetch_all(self, sql: str, params: tuple = ()) -> list[dict]:
        return self.driver.query_all(sql, params)

    def insert(self, sql: str, params: tuple = ()) -> int:
        return self.driver.execute_insert(sql, params)

    def execute(self, sql: str, params: tuple = ()) -> int:
        return self.driver.execute_non_query(sql, params)