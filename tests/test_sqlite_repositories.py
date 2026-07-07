import os
import tempfile
import unittest
from datetime import date

from src.entities.employee import Employee
from src.entities.leave_request import LeaveStatus, LeaveType
from src.interface_adapters.repositories.sqlite_employee_repository import (
    SQLiteEmployeeRepository,
)
from src.interface_adapters.repositories.sqlite_leave_repository import (
    SQLiteLeaveRequestRepository,
)
from src.use_cases.interfaces.approve_leave import ApproveLeaveUseCase
from src.use_cases.interfaces.cancel_leave import CancelLeaveUseCase
from src.use_cases.interfaces.dto import (
    CancelLeaveInputDTO,
    DecideLeaveInputDTO,
    RequestLeaveInputDTO,
)
from src.use_cases.interfaces.reject_leave import RejectLeaveUseCase
from src.use_cases.interfaces.request_leave import RequestLeaveUseCase


class TestSQLitePersistence(unittest.TestCase):
    def setUp(self) -> None:
        handle = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        handle.close()
        self.db_path = handle.name
        self.employee_repository = SQLiteEmployeeRepository(self.db_path)
        self.leave_repository = SQLiteLeaveRequestRepository(self.db_path)
        self.employee_repository.add(
            Employee(
                employee_id="E1",
                full_name="Ada Lovelace",
                department="Engineering",
                annual_leave_balance=10,
            )
        )

    def tearDown(self) -> None:
        os.unlink(self.db_path)

    def test_employee_creation_and_persistence(self) -> None:
        reloaded_repository = SQLiteEmployeeRepository(self.db_path)
        employee = reloaded_repository.get_by_id("E1")

        self.assertIsNotNone(employee)
        self.assertEqual(employee.full_name, "Ada Lovelace")
        self.assertEqual(employee.department, "Engineering")
        self.assertEqual(employee.leave_balance, 10)

    def test_request_approval_rejection_and_cancellation_are_persisted(self) -> None:
        request_use_case = RequestLeaveUseCase(
            self.leave_repository, self.employee_repository
        )
        approve_use_case = ApproveLeaveUseCase(
            self.leave_repository, self.employee_repository
        )
        reject_use_case = RejectLeaveUseCase(
            self.leave_repository, self.employee_repository
        )
        cancel_use_case = CancelLeaveUseCase(
            self.leave_repository, self.employee_repository
        )

        approved = request_use_case.execute(
            RequestLeaveInputDTO(
                employee_id="E1",
                leave_type=LeaveType.ANNUAL,
                start_date=date(2026, 8, 1),
                end_date=date(2026, 8, 2),
                reason="Rest",
            )
        )
        approved = approve_use_case.execute(
            DecideLeaveInputDTO(
                leave_request_id=approved.leave_request_id,
                approver_id="M1",
            )
        )
        self.assertEqual(approved.status, LeaveStatus.APPROVED)

        rejected = request_use_case.execute(
            RequestLeaveInputDTO(
                employee_id="E1",
                leave_type=LeaveType.ANNUAL,
                start_date=date(2026, 8, 3),
                end_date=date(2026, 8, 3),
                reason="Rest",
            )
        )
        rejected = reject_use_case.execute(
            DecideLeaveInputDTO(
                leave_request_id=rejected.leave_request_id,
                approver_id="M1",
            )
        )
        self.assertEqual(rejected.status, LeaveStatus.REJECTED)

        cancelled = request_use_case.execute(
            RequestLeaveInputDTO(
                employee_id="E1",
                leave_type=LeaveType.ANNUAL,
                start_date=date(2026, 8, 4),
                end_date=date(2026, 8, 4),
                reason="Rest",
            )
        )
        cancelled = cancel_use_case.execute(
            CancelLeaveInputDTO(
                leave_request_id=cancelled.leave_request_id,
                employee_id="E1",
            )
        )
        self.assertEqual(cancelled.status, LeaveStatus.CANCELLED)

        reloaded_leave_repository = SQLiteLeaveRequestRepository(self.db_path)
        statuses = {
            request.status
            for request in reloaded_leave_repository.list(employee_id="E1")
        }
        self.assertEqual(
            statuses,
            {LeaveStatus.APPROVED, LeaveStatus.REJECTED, LeaveStatus.CANCELLED},
        )

        reloaded_employee_repository = SQLiteEmployeeRepository(self.db_path)
        employee = reloaded_employee_repository.get_by_id("E1")
        self.assertEqual(employee.leave_balance, 8)


if __name__ == "__main__":
    unittest.main()
