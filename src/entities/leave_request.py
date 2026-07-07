"""
===================================================================================
LAYER 1 : ENTITIES (the second entity)
===================================================================================
owns the leave request state machine and it's invariants, independent of any database,
framework,or UI concern.
"""

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from typing import Optional
from enum import Enum
from src.entities.employee import DomainError

class LeaveType(str, Enum):
    """Type of leave that an employee can request."""
    ANNUAL = "ANNUAL"
    SICK = "SICK"
    UNPAID = "UNPAID"

class LeaveStatus(str,Enum):
    """Lifecycle status of a leave request"""
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"

class InvalidDateRangerError(DomainError):
    """Raised when a leave request's start_date is after it's end_date."""

class InvalidStatusTransitionsError(DomainError):
    """Raised when an operation tries to move a LeaveRequest
    to a status that is not reachable from it's current status."""


# Backward-compatible alias expected by tests
InvalidStatusTransitionError = InvalidStatusTransitionsError


class LeaveRequestNotFoundError(DomainError):
    """Raised when a leave request referenced by id does not exist."""

class LeaveRequestAccessDeniedError(DomainError):
    """Raised when someone tries to act on leave request that does not belong to them 
    (e.g. cancelling another employee's leave)"""

@dataclass
class LeaveRequest:
    leave_request_id: str
    employee_id: str
    leave_type: LeaveType
    start_date: date
    end_date: date
    reason: str
    status: LeaveStatus = LeaveStatus.PENDING
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    decided_at: Optional[datetime] = None
    decided_by: Optional[str] = None
    decision_comment: Optional[str] = None
    def __post_init__(self) -> None:
        self._validate_date_range()

    def _validate_date_range(self) -> None:
        if self.start_date > self.end_date:
            raise InvalidDateRangerError(
                "start_date must be earlier than or equal to end_date.")
        
    @property
    def duration_in_days(self) -> int:
        """Inclusive number of calendar days covered by the request."""
        return (self.end_date - self.start_date).days + 1

    # Backward-compatible alias expected by tests
    @property
    def duration_in_day(self) -> int:
        return self.duration_in_days

    
    def approve(self, approver_id: str, comment: str = "") -> None:
        self._ensure_pending()
        self.status = LeaveStatus.APPROVED
        self.decided_by = approver_id
        self.decision_comment = comment
        self.decided_at = datetime.now(timezone.utc)
    
    def reject(self, approver_id: str, comment: str = "") -> None:
        self._ensure_pending()
        self.status = LeaveStatus.REJECTED
        self.decided_by = approver_id
        self.decision_comment = comment
        self.decided_at = datetime.now(timezone.utc)

    def cancel(self) -> None:
        if self.status != LeaveStatus.PENDING:
            raise InvalidStatusTransitionsError(
                f"can not cancel a leave request in status {self.status}."
            )
        self.status = LeaveStatus.CANCELLED

    def _ensure_pending(self) -> None:
        if self.status != LeaveStatus.PENDING:
            raise InvalidStatusTransitionsError(
                f"can not decide on leave request {self.leave_request_id}:"
                f"it is {self.status}, only PENDING request can be"
                f"approved or rejected."
            )
