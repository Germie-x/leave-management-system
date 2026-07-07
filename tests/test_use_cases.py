"""
unit test for the use_cases
"""

import unittest
from datetime import date
from src.use_cases.interfaces.dto import CancelLeaveInputDTO, DecideLeaveInputDTO, RequestLeaveInputDTO
from src.use_cases.interfaces.approve_leave import ApproveLeaveUseCase
from src.use_cases.interfaces.cancel_leave import CancelLeaveUseCase
from src.use_cases.interfaces.request_leave import RequestLeaveUseCase
from src.use_cases.interfaces.reject_leave import RejectLeaveUseCase
from src.entities.employee import Employee, InsufficientLeaveBalanceError
from src.entities.leave_request import InvalidStatusTransitionsError, InvalidStatusTransitionError, LeaveRequestAccessDeniedError, LeaveStatus, LeaveType
from src.interface_adapters.repositories.in_memory_leave_repository import InMemoryLeaveRequestRepository
from src.interface_adapters.repositories.in_memory_employee_repository import InMemoryEmployeeRepository

class TestRequestLeaveUseCase(unittest.TestCase):
    def setUp(self) -> None:
        self.employee_repository = InMemoryEmployeeRepository()
        self.employee_repository.add(
            Employee(employee_id = "E1", full_name = "Test Employee",
                    email = "test@example.com", annual_leave_balance=5),
        )
        self.leave_repository = InMemoryLeaveRequestRepository()
        self.use_case = RequestLeaveUseCase(
            self.leave_repository, self.employee_repository
        )


    def test_create_pending_requets(self) -> None:
        output = self.use_case.execute(RequestLeaveInputDTO(
            employee_id = "E1",
            leave_type = LeaveType.ANNUAL,
            start_date = date(2026, 7, 1),
            end_date = date(2026, 7, 2),
            reason = "Rest",
        ))
        self.assertEqual(output.status, LeaveStatus.PENDING)
        self.assertEqual(output.duration_in_days, 2)

    def test_rejects_when_balance_is_insufficient(self) -> None:
        with self.assertRaises(InsufficientLeaveBalanceError):
            self.use_case.execute(RequestLeaveInputDTO(
                employee_id = "E1",
                leave_type = LeaveType.ANNUAL,
                start_date = date(2026, 7, 1),
                end_date = date(2026, 7, 10), # 10 days > balance of 5
                reason = "Long trip",
            ))

class TestApproveRejectLeaveUseCase(unittest.TestCase):

    def setUp(self) -> None:
        self.employee_repository = InMemoryEmployeeRepository()
        self.employee_repository.add(
            Employee(employee_id="E1", full_name="Test Employee",
                    email="test@example.com", annual_leave_balance=5)
        )
        self.leave_repository = InMemoryLeaveRequestRepository()
        self.request_use_case = RequestLeaveUseCase(
            self.leave_repository, self.employee_repository
        )
        self.approve_use_case = ApproveLeaveUseCase(
            self.leave_repository, self.employee_repository
        )
        self.reject_use_case = RejectLeaveUseCase(
            self.leave_repository, self.employee_repository
        )

        self.created = self.request_use_case.execute(RequestLeaveInputDTO(
            employee_id="E1",
            leave_type=LeaveType.ANNUAL,
            start_date=date(2026, 7, 1),
            end_date=date(2026, 7, 2),  # 2 days
            reason="Rest",
        ))

    def test_approve_debits_balance(self) -> None:
        output = self.approve_use_case.execute(DecideLeaveInputDTO(
            leave_request_id=self.created.leave_request_id,
            approver_id="MANAGER1",
        ))
        self.assertEqual(output.status, LeaveStatus.APPROVED)
        employee = self.employee_repository.get_by_id("E1")
        self.assertEqual(employee.annual_leave_balance, 3)  # 5 - 2

    def test_reject_does_not_debit_balance(self) -> None:
        output = self.reject_use_case.execute(DecideLeaveInputDTO(
            leave_request_id=self.created.leave_request_id,
            approver_id="MANAGER1",
            comment="Not enough staff",
        ))
        self.assertEqual(output.status, LeaveStatus.REJECTED)
        employee = self.employee_repository.get_by_id("E1")
        self.assertEqual(employee.annual_leave_balance, 5)  # unchanged

    def test_cannot_approve_twice(self) -> None:
        self.approve_use_case.execute(DecideLeaveInputDTO(
            leave_request_id=self.created.leave_request_id,
            approver_id="MANAGER1",
        ))
        with self.assertRaises(InvalidStatusTransitionError):
            self.approve_use_case.execute(DecideLeaveInputDTO(
                leave_request_id=self.created.leave_request_id,
                approver_id="MANAGER1",
            ))


class TestCancelLeaveUseCase(unittest.TestCase):

    def setUp(self) -> None:
        self.employee_repository = InMemoryEmployeeRepository()
        self.employee_repository.add(
            Employee(employee_id="E1", full_name="Test Employee",
                email="test@example.com", annual_leave_balance=5)
        )
        self.leave_repository = InMemoryLeaveRequestRepository()
        self.request_use_case = RequestLeaveUseCase(
            self.leave_repository, self.employee_repository
        )
        self.approve_use_case = ApproveLeaveUseCase(
            self.leave_repository, self.employee_repository
        )
        self.cancel_use_case = CancelLeaveUseCase(
            self.leave_repository, self.employee_repository
        )

        self.created = self.request_use_case.execute(RequestLeaveInputDTO(
            employee_id="E1",
            leave_type=LeaveType.ANNUAL,
            start_date=date(2026, 7, 1),
            end_date=date(2026, 7, 2),  # 2 days
            reason="Rest",
        ))

    def test_cancel_pending_request(self) -> None:
        output = self.cancel_use_case.execute(CancelLeaveInputDTO(
            leave_request_id=self.created.leave_request_id,
            employee_id="E1",
        ))
        self.assertEqual(output.status, LeaveStatus.CANCELLED)
        employee = self.employee_repository.get_by_id("E1")
        self.assertEqual(employee.annual_leave_balance, 5)  # never debited

    def test_cannot_cancel_approved_request(self) -> None:
        self.approve_use_case.execute(DecideLeaveInputDTO(
            leave_request_id=self.created.leave_request_id,
            approver_id="MANAGER1",
        ))
        employee = self.employee_repository.get_by_id("E1")
        self.assertEqual(employee.annual_leave_balance, 3)  # 5 - 2 debited

        with self.assertRaises(InvalidStatusTransitionError):
            self.cancel_use_case.execute(CancelLeaveInputDTO(
                leave_request_id=self.created.leave_request_id,
                employee_id="E1",
            ))
        employee = self.employee_repository.get_by_id("E1")
        self.assertEqual(employee.annual_leave_balance, 3)

    def test_cannot_cancel_someone_elses_leave(self) -> None:
        with self.assertRaises(LeaveRequestAccessDeniedError):
            self.cancel_use_case.execute(CancelLeaveInputDTO(
                leave_request_id=self.created.leave_request_id,
                employee_id="E2",  # not the owner
            ))

    def test_cannot_cancel_already_rejected_leave(self) -> None:
        reject_use_case = RejectLeaveUseCase(
            self.leave_repository, self.employee_repository
        )
        reject_use_case.execute(DecideLeaveInputDTO(
            leave_request_id=self.created.leave_request_id,
            approver_id="MANAGER1",
        ))
        with self.assertRaises(InvalidStatusTransitionError):
            self.cancel_use_case.execute(CancelLeaveInputDTO(
                leave_request_id=self.created.leave_request_id,
                employee_id="E1",
            ))


if __name__ == "__main__":
    unittest.main()
