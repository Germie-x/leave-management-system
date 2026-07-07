"""
unit tests for the Entities layer
"""

import unittest
from datetime import date
from src.entities.employee import Employee, InsufficientLeaveBalanceError
from src.entities.leave_request import InvalidDateRangerError,LeaveRequest,InvalidStatusTransitionsError, LeaveStatus, LeaveType

class TestEmployee(unittest.TestCase):
    def setUp(self) -> None:
        self.employee = Employee(employee_id = "E1", full_name = "Test Employee",
            email = "test@example.com", annual_leave_balance = 10, sick_leave_balance = 5)
    def test_debit_annual_leave_reduces_balance(self) -> None:
        self.employee.debit_annual_leave(3)
        self.assertEqual(self.employee.annual_leave_balance, 7)
    
    def test_debit_annual_leave_exact_balance_reaches_zero(self) -> None:
        self.employee.debit_annual_leave(10)
        self.assertEqual(self.employee.annual_leave_balance, 0)

    def test_debit_annual_leave_beyond_balance_raises(self) -> None:
        with self.assertRaises(InsufficientLeaveBalanceError):
            self.employee.debit_annual_leave(11)
        # balance must remain untouched after a failed debit 
        self.assertEqual(self.employee.annual_leave_balance, 10)

    def test_debit_annual_leave_with_zero_or_negative_days_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.employee.debit_annual_leave(0)
        with self.assertRaises(ValueError):
            self.employee.debit_annual_leave(-2)
    
    def test_credit_annual_leave_increases_balance(self) -> None:
        self.employee.debit_annual_leave(4)
        self.employee.credit_annual_leave(4)
        self.assertEqual(self.employee.annual_leave_balance, 10)

    def test_credit_annual_leave_with_zero_or_nagative_days_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.employee.credit_annual_leave(0)
        with self.assertRaises(ValueError):
            self.employee.credit_annual_leave(-1)

    def test_debit_sick_leave_reduces_balance(self) -> None:
        self.employee.debit_sick_leave(2)
        self.assertEqual(self.employee.sick_leave_balance, 3)
    
    def test_debit_sick_leave_beyond_balance_raises(self) -> None:
        with self.assertRaises(InsufficientLeaveBalanceError):
            self.employee.debit_sick_leave(6)
            self.assertEqual(self.employee.sick_leave_balance, 5)

    def test_credit_sick_leave_increases_balance(self) -> None:
        self.employee.debit_sick_leave(3)
        self.employee.credit_sick_leave(3)
        self.assertEqual(self.employee.sick_leave_balance, 5 )

class TestLeaveRequestValidation(unittest.TestCase):
    def test_valid_date_range_is_accepted(self) -> None:
        leave_request = LeaveRequest(
            leave_request_id = "L1",
            employee_id = "E1",
            leave_type = LeaveType.ANNUAL,
            start_date = date(2026, 7, 1),
            end_date = date(2026, 7, 3),

            reason = "Rest",
        )
        self.assertEqual(leave_request.status, LeaveStatus.PENDING)
    def test_start_date_after_end_date_raises(self) -> None:
        with self.assertRaises(InvalidDateRangerError):
            LeaveRequest(
                leave_request_id = "L1",
                employee_id = "E1",
                leave_type = LeaveType.ANNUAL,
                start_date = date(2026, 7, 10),
                end_date = date(2026, 7, 5),
                reason = "Rest",  
            )

    def test_single_day_leave_is_valid(self) -> None:
        leave_request = LeaveRequest(
            leave_request_id = "L1",
            employee_id = "E1",
            leave_type = LeaveType.SICK,
            start_date = date(2026, 7, 1),
            end_date = date(2026, 7, 1), # same day: start == end is allowed
            reason = "Flu",  
        )
        self.assertEqual(leave_request.duration_in_day, 1)
        
    def test_duration_in_days_is_inclusive(self) -> None:
        leave_request = LeaveRequest(
            leave_request_id="L1",
            employee_id="E1",
            leave_type=LeaveType.ANNUAL,
            start_date=date(2026, 7, 1),
            end_date=date(2026, 7, 5),
            reason="Rest",
        )
        # July 1st through July 5th inclusive = 5 days, not 4
        self.assertEqual(leave_request.duration_in_days, 5)   

class TestLeaveRequestStateMachine(unittest.TestCase):

    def setUp(self) -> None:
        self.leave_request = LeaveRequest(
            leave_request_id = "L1",
            employee_id = "E1",
            leave_type = LeaveType.ANNUAL,
            start_date = date(2026, 7, 1),
            end_date = date(2026, 7, 2),
            reason = "Rest",
        )
        
    def test_new_request_starts_as_pending(self) -> None:
        self.assertEqual(self.leave_request.status, LeaveStatus.PENDING)
        self.assertIsNone(self.leave_request.decided_by)
        self.assertIsNone(self.leave_request.decided_at)

    def test_approve_from_pending_succeeds(self) -> None:
        self.leave_request.approve(approver_id = "MANAGER 1", comment = "OK")
        self.assertEqual(self.leave_request.status, LeaveStatus.APPROVED)
        self.assertEqual(self.leave_request.decided_by, "MANAGER 1")
        self.assertEqual(self.leave_request.decision_comment, "OK")
        self.assertIsNotNone(self.leave_request.decided_at)

    def test_reject_from_pending_succeeds(self) -> None:
        self.leave_request.reject(approver_id = "MANAGER 1", comment = "No")
        self.assertEqual(self.leave_request.status, LeaveStatus.REJECTED)
        self.assertEqual(self.leave_request.decision_comment, "No")

    def test_cannot_approve_an_already_approved_request(self) ->None:
        self.leave_request.approve(approver_id = "MANAGER 1")
        with self.assertRaises(InvalidStatusTransitionsError):
            self.leave_request.approve(approver_id = "MANAGER 1")
    
    def test_cannot_reject_an_already_approved_request(self) -> None:
        self.leave_request.approve(approver_id = "MANAGER 1")
        with self.assertRaises(InvalidStatusTransitionsError):
            self.leave_request.approve(approver_id = "MANAGER 1")

    def test_cannot_approve_an_already_rejected_request(self) -> None:
        self.leave_request.reject(approver_id = "MANAGER 1")
        with self.assertRaises(InvalidStatusTransitionsError):
            self.leave_request.approve(approver_id = "MANAGER 1")
    
    def test_cancel_from_pending_succeeds(self) -> None:
        self.leave_request.cancel()
        self.assertEqual(self.leave_request.status, LeaveStatus.CANCELLED)

    def test_cancel_from_approved_raises(self) -> None:
        self.leave_request.approve(approver_id = "MANAGER 1")
        with self.assertRaises(InvalidStatusTransitionsError):
            self.leave_request.cancel()

    def test_cancel_from_rejected_raises(self) -> None:
        self. leave_request.reject(approver_id = "MANAGER 1")
        with self.assertRaises(InvalidStatusTransitionsError):
            self.leave_request.cancel()

    def test_cancel_from_already_cancelled_raises(self) -> None:
        self.leave_request.cancel()
        with self.assertRaises(InvalidStatusTransitionsError):
            self.leave_request.cancel()
        
        if __name__ == "__main__":
            unittest.main()
