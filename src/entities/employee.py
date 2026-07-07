"""
============================================================================================
LAYER 1 : ENTITIES (the first entities)
============================================================================================
The rules of leave balance management: an employee can never
be debited more days than they currently hold.
"""

from dataclasses import dataclass


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InsufficientLeaveBalanceError(DomainError):
    """raised when an employee does not have enough leave balance
    to cover the requested number of days."""


class EmployeeNotFoundError(DomainError):
    """Raised when an employee refernced by id does not exist."""


@dataclass
class Employee:
    employee_id: str
    full_name: str
    email: str = ""
    department: str = ""
    annual_leave_balance: int = 18  # business default, in working days
    sick_leave_balance: int = 10

    @property
    def id(self) -> str:
        return self.employee_id

    @property
    def name(self) -> str:
        return self.full_name

    @property
    def leave_balance(self) -> int:
        return self.annual_leave_balance

    @leave_balance.setter
    def leave_balance(self, value: int) -> None:
        if value < 0:
            raise ValueError("Leave balance cannot be negative.")
        self.annual_leave_balance = value

    def debit_annual_leave(self, days: int) -> None:
        """Deduct annual leave days, enforcing the balance invariant."""
        if days <= 0:
            raise ValueError("Number of days to debit must be positive.")
        if days > self.annual_leave_balance:
            raise InsufficientLeaveBalanceError(
                f"Employee {self.employee_id} only has"
                f"{self.annual_leave_balance} annual leave day(s) left,"
                f"cannot debit {days}."
            )
        self.annual_leave_balance -= days

    def credit_annual_leave(self, days: int) -> None:
        """Restore annual leave days, e.g. after a cancellation."""
        if days <= 0:
            raise ValueError("Number of days to credit must be positive.")
        self.annual_leave_balance += days

    def debit_sick_leave(self, days: int) -> None:
        if days <= 0:
            raise ValueError("Number of days to debit must be positive.")
        if days > self.sick_leave_balance:
            raise InsufficientLeaveBalanceError(
                f"Employee {self.employee_id} only has"
                f"{self.sick_leave_balance} sick leave day(s) left,"
                f"cannot debit {days}."
            )
        self.sick_leave_balance -= days
    
    def credit_sick_leave(self, days: int) -> None:
        """Restore sick leave days, e.g. after a cancellation."""
        if days <= 0:
            raise ValueError("Number of days to credit must be positive.")
        self.sick_leave_balance += days

