
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from typing import Iterator, List, Optional

from src.use_cases.interfaces.leave_repository import LeaveRequestRepository
from src.entities.leave_request import LeaveRequest,LeaveStatus,LeaveType

class SQLiteLeaveRequestRepository(LeaveRequestRepository):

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
                CREATE TABLE IF NOT EXISTS LeaveRequest (
                    id                TEXT PRIMARY KEY,
                    employee_id       TEXT NOT NULL,
                    start_date        TEXT NOT NULL,
                    end_date          TEXT NOT NULL,
                    reason            TEXT NOT NULL,
                    status            TEXT NOT NULL,
                    leave_type        TEXT NOT NULL DEFAULT 'ANNUAL',
                    created_at        TEXT NOT NULL,
                    decided_at        TEXT,
                    decided_by        TEXT,
                    decision_comment  TEXT,
                    FOREIGN KEY(employee_id) REFERENCES Employee(id)
                )
                """
            )

    def save(self, leave_request: LeaveRequest) -> None:
        self._upsert(leave_request)

    def update(self, leave_request: LeaveRequest) -> None:
        self._upsert(leave_request)

    def _upsert(self, leave_request: LeaveRequest) -> None:
        with self._get_connection() as connection:
            connection.execute(
                """
                INSERT INTO LeaveRequest (
                    id, employee_id, start_date, end_date, reason, status, leave_type,
                    created_at, decided_at, decided_by, decision_comment
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    employee_id = excluded.employee_id,
                    start_date = excluded.start_date,
                    end_date = excluded.end_date,
                    reason = excluded.reason,
                    status = excluded.status,
                    leave_type = excluded.leave_type,
                    decided_at = excluded.decided_at,
                    decided_by = excluded.decided_by,
                    decision_comment = excluded.decision_comment
                """,
                (
                    leave_request.leave_request_id,
                    leave_request.employee_id,
                    leave_request.start_date.isoformat(),
                    leave_request.end_date.isoformat(),
                    leave_request.reason,
                    leave_request.status.value,
                    leave_request.leave_type.value,
                    leave_request.created_at.isoformat(),
                    leave_request.decided_at.isoformat()
                    if leave_request.decided_at else None,
                    leave_request.decided_by,
                    leave_request.decision_comment,
                ),
            )

    def get_by_id(self, leave_request_id: str) -> Optional[LeaveRequest]:
        with self._get_connection() as connection:
            row = connection.execute(
                "SELECT * FROM LeaveRequest WHERE id = ?",
                (leave_request_id,),
            ).fetchone()
        if row is None:
            return None
        return self._row_to_leave_request(row)

    def list(
        self,
        employee_id: Optional[str] = None,
        status: Optional[LeaveStatus] = None,
    ) -> List[LeaveRequest]:
        query = "SELECT * FROM LeaveRequest WHERE 1=1"
        params: list = []
        if employee_id is not None:
            query += " AND employee_id = ?"
            params.append(employee_id)
        if status is not None:
            query += " AND status = ?"
            params.append(status.value)
        query += " ORDER BY created_at, id"

        with self._get_connection() as connection:
            rows = connection.execute(query, params).fetchall()
        return [self._row_to_leave_request(row) for row in rows]

    @staticmethod
    def _row_to_leave_request(row: sqlite3.Row) -> LeaveRequest:
        return LeaveRequest(
            leave_request_id=row["id"],
            employee_id=row["employee_id"],
            leave_type=LeaveType(row["leave_type"]),
            start_date=date.fromisoformat(row["start_date"]),
            end_date=date.fromisoformat(row["end_date"]),
            reason=row["reason"],
            status=LeaveStatus(row["status"]),
            created_at=datetime.fromisoformat(row["created_at"]),
            decided_at=datetime.fromisoformat(row["decided_at"])
            if row["decided_at"] else None,
            decided_by=row["decided_by"],
            decision_comment=row["decision_comment"],
        )
