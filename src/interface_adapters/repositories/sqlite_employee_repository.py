
import sqlite3
from contextlib import contextmanager
from typing import Iterator, List, Optional

from src.use_cases.interfaces.employee_repository import EmployeeRepository
from src.entities.employee import Employee


class SQLiteEmployeeRepository(EmployeeRepository):

    def __init__(self, db_path: str) -> None:
        self._db_path = db_path
        self._create_table_if_missing()

    @contextmanager
    def _get_connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self._db_path)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _create_table_if_missing(self) -> None:
        with self._get_connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS Employee (
                    id            TEXT PRIMARY KEY,
                    name          TEXT NOT NULL,
                    department    TEXT NOT NULL,
                    leave_balance INTEGER NOT NULL
                )
                """
            )

    def get_by_id(self, employee_id: str) -> Optional[Employee]:
        with self._get_connection() as connection:
            row = connection.execute(
                "SELECT * FROM Employee WHERE id = ?",
                (employee_id,),
            ).fetchone()
        if row is None:
            return None
        return self._row_to_employee(row)

    def update(self, employee: Employee) -> None:
        with self._get_connection() as connection:
            connection.execute(
                """
                INSERT INTO Employee (
                    id, name, department, leave_balance
                )
                VALUES (?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    department = excluded.department,
                    leave_balance = excluded.leave_balance
                """,
                (
                    employee.employee_id,
                    employee.full_name,
                    employee.department,
                    employee.annual_leave_balance,
                ),
            )

    def add(self, employee: Employee) -> None:
        self.update(employee)

    def list(self) -> List[Employee]:
        with self._get_connection() as connection:
            rows = connection.execute("SELECT * FROM Employee ORDER BY id").fetchall()
        return [self._row_to_employee(row) for row in rows]

    @staticmethod
    def _row_to_employee(row: sqlite3.Row) -> Employee:
        return Employee(
            employee_id=row["id"],
            full_name=row["name"],
            department=row["department"],
            annual_leave_balance=row["leave_balance"],
        )
