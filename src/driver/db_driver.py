import pyodbc


class SQLServerDriver:
    """Low-level SQL Server driver wrapper using pyodbc."""

    def __init__(self, connection: pyodbc.Connection):
        self.connection = connection

    @staticmethod
    def _row_to_dict(cursor: pyodbc.Cursor, row) -> dict | None:
        if row is None:
            return None
        columns = [col[0] for col in cursor.description]
        return dict(zip(columns, row))

    def query_one(self, sql: str, params: tuple = ()) -> dict | None:
        cursor = self.connection.cursor()
        try:
            cursor.execute(sql, params)
            return self._row_to_dict(cursor, cursor.fetchone())
        finally:
            cursor.close()

    def query_all(self, sql: str, params: tuple = ()) -> list[dict]:
        cursor = self.connection.cursor()
        try:
            cursor.execute(sql, params)
            columns = [col[0] for col in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            cursor.close()

    def execute_insert(self, sql: str, params: tuple = (), commit: bool = True) -> int:
        """Executes an INSERT with OUTPUT INSERTED.<PK> and returns the new ID."""
        cursor = self.connection.cursor()
        try:
            cursor.execute(sql, params)
            row = cursor.fetchone()
            if commit:
                self.connection.commit()
            return int(row[0]) if row else 0
        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()

    def execute_non_query(self, sql: str, params: tuple = (), commit: bool = True) -> int:
        """Executes UPDATE/DELETE and returns affected row count."""
        cursor = self.connection.cursor()
        try:
            cursor.execute(sql, params)
            affected = cursor.rowcount
            if commit:
                self.connection.commit()
            return affected
        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()